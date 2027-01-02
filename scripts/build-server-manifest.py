#!/usr/bin/env python3
"""Generate server/server-manifest.json for standalone Vyx-Craft dedicated server installs.

Resolves direct CDN URLs + SHA-1 hashes for ALL server-side mods (both Modrinth
and CurseForge) and SHA-256 hashes for all server-side config/defaultconfigs/kubejs
overrides so setup-server.ps1 and setup-server.sh work with zero CurseForge failures.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import socket
import time
import tomllib
import urllib.parse
import urllib.request

from pack_history import retired_files

_ORIG_GETADDRINFO = socket.getaddrinfo


def _ipv4_first_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    if family == 0:
        try:
            res = _ORIG_GETADDRINFO(host, port, socket.AF_INET, type, proto, flags)
            if res:
                return res
        except OSError:
            pass
    return _ORIG_GETADDRINFO(host, port, family, type, proto, flags)


socket.getaddrinfo = _ipv4_first_getaddrinfo

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_BASE = "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main"

# Client-only override prefixes/files that dedicated servers do not need
CLIENT_ONLY_PREFIXES = (
    "shaderpacks/",
    "resourcepacks/",
    "kubejs/assets/",
    "config/fancymenu/",
    "config/paxi/resourcepacks/",
    "config/defaultoptions/",
    "config/sound_physics_remastered/",
    "config/simplytooltips/",
    "config/subtle_effects/",
)
CLIENT_ONLY_FILES = {
    "vyx-auto-update.ps1",
    "vyx-auto-update.sh",
    "config/iris.properties",
    "config/sodium-options.json",
    "config/entityculling.json",
    "config/moreculling.toml",
    "config/neat-client.toml",
    "config/create-client.toml",
    "config/cumulus_menus-client.toml",
    "config/iceandfire/iaf-client.json",
    "config/ftbchunks-client.snbt",
    "config/legendarytooltips.toml",
    "config/equipmentcompare.toml",
    "config/defaultoptions-common.toml",
    "config/sodiumdynamiclights-client.toml",
    "config/travelerstitles-neoforge-1_21.toml",
}


def hashes_of(path: Path) -> dict:
    """All digests a packwiz metafile may declare, plus size, in one pass."""
    hs = {"sha1": hashlib.sha1(), "sha256": hashlib.sha256(), "sha512": hashlib.sha512(), "md5": hashlib.md5()}
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            size += len(chunk)
            for h in hs.values():
                h.update(chunk)
    return {**{k: h.hexdigest() for k, h in hs.items()}, "size": size}


def verify_declared(path: Path, expected: str, hfmt: str) -> bool:
    """True when path matches the metafile's declared hash. No declared hash counts as unverified-ok."""
    if not expected or not hfmt:
        return True
    if hfmt not in ("sha1", "sha256", "sha512", "md5"):
        raise RuntimeError(f"Unknown hash-format {hfmt!r} for {path}")
    return hashes_of(path)[hfmt] == expected.lower()


def download_to(url: str, tmp: Path, timeout: int = 180) -> None:
    """Download with retries so one rate-limit or dropped connection cannot abort the build."""
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ServerManifest/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp, tmp.open("wb") as out:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            return
        except Exception as e:
            last_err = e
            tmp.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(1 + attempt * 2)
    raise RuntimeError(f"Download failed after 3 attempts: {url} ({last_err})")


def is_client_only_override(rel: str) -> bool:
    if rel in CLIENT_ONLY_FILES or rel.startswith(CLIENT_ONLY_PREFIXES):
        return True
    base = rel.rsplit("/", 1)[-1]
    return "-client." in base or "_client." in base


def sha_file(path: Path) -> tuple[str, str, int]:
    h1 = hashlib.sha1()
    h256 = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h1.update(chunk)
            h256.update(chunk)
            size += len(chunk)
    return h1.hexdigest(), h256.hexdigest(), size


def cf_cdn_url(file_id: int, filename: str) -> str:
    fid = str(file_id)
    return f"https://mediafilez.forgecdn.net/files/{fid[:-3]}/{int(fid[-3:])}/{urllib.parse.quote(filename)}"


def fetch_modrinth_versions(version_ids: list[str]) -> dict:
    out = {}
    for i in range(0, len(version_ids), 100):
        chunk = version_ids[i : i + 100]
        qs = urllib.parse.urlencode({"ids": json.dumps(chunk)})
        req = urllib.request.Request(
            f"https://api.modrinth.com/v2/versions?{qs}",
            headers={"User-Agent": "Vyx-Craft-ServerManifest/1.0"},
        )
        last_err = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    for v in json.loads(resp.read()):
                        out[v["id"]] = v
                break
            except Exception as e:
                last_err = e
                if attempt < 2:
                    time.sleep(1 + attempt * 2)
        else:
            raise RuntimeError(f"Modrinth versions lookup failed after 3 attempts: {last_err}")
    return out


def resolve_cf(rel: str, meta: dict, cache_dir: Path) -> dict:
    fid = meta["update"]["curseforge"]["file-id"]
    fn = meta["filename"]
    dest_rel = f"{os.path.dirname(rel)}/{fn}"
    expected = meta["download"]["hash"].lower()
    hfmt = meta["download"]["hash-format"].lower()
    url = cf_cdn_url(fid, fn)

    cached = cache_dir / f"{fid}-{fn}"
    if cached.exists() and verify_declared(cached, expected, hfmt):
        hs = hashes_of(cached)
        return {"path": dest_rel, "url": url, "sha1": hs["sha1"], "size": hs["size"]}

    tmp = cached.with_name(cached.name + ".part")
    download_to(url, tmp)
    if not verify_declared(tmp, expected, hfmt):
        got = hashes_of(tmp)[hfmt]
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"{hfmt.upper()} mismatch for {fn}: expected {expected}, got {got}")
    tmp.replace(cached)
    hs = hashes_of(cached)
    return {"path": dest_rel, "url": url, "sha1": hs["sha1"], "size": hs["size"]}


def main() -> None:
    os.chdir(REPO_ROOT)
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    index = tomllib.loads((REPO_ROOT / "index.toml").read_text(encoding="utf-8"))
    cache_dir = Path.home() / ".cache" / "vyx-cf-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    mr_mods = []
    cf_mods = []
    url_mods = []
    overrides = []

    for entry in index.get("files", []):
        rel = entry["file"]
        if entry.get("metafile"):
            meta = tomllib.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
            if meta.get("side", "both") == "client":
                continue
            if not rel.startswith("mods/"):
                continue
            upd = meta.get("update", {})
            if "modrinth" in upd:
                mr_mods.append((rel, meta))
            elif "curseforge" in upd:
                cf_mods.append((rel, meta))
            elif meta.get("download", {}).get("url"):
                url_mods.append((rel, meta))
            else:
                raise RuntimeError(f"Unsupported metafile source: {rel}")
        else:
            if is_client_only_override(rel):
                continue
            _, s256, size = sha_file(REPO_ROOT / rel)
            overrides.append(
                {
                    "path": rel,
                    "url": f"{RAW_BASE}/{urllib.parse.quote(rel)}",
                    "sha256": s256,
                    "size": size,
                }
            )

    ver_map = fetch_modrinth_versions([m["update"]["modrinth"]["version"] for _, m in mr_mods])
    mods_out = []
    for rel, meta in mr_mods:
        vdata = ver_map[meta["update"]["modrinth"]["version"]]
        fn = meta["filename"]
        fobj = next((f for f in vdata["files"] if f["filename"] == fn), None)
        if fobj is None:
            # Shipping a different file under this name would install the wrong jar on every server.
            raise RuntimeError(f"Modrinth version {meta['update']['modrinth']['version']} has no file named {fn}")
        mods_out.append(
            {
                "path": f"{os.path.dirname(rel)}/{fn}",
                "url": fobj["url"],
                "sha1": fobj["hashes"]["sha1"],
                "size": fobj["size"],
            }
        )

    if cf_mods:
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = [ex.submit(resolve_cf, rel, meta, cache_dir) for rel, meta in cf_mods]
            for fut in as_completed(futs):
                mods_out.append(fut.result())

    for rel, meta in url_mods:
        fn = meta["filename"]
        url = meta["download"]["url"]
        expected = meta["download"].get("hash", "").lower()
        hfmt = meta["download"].get("hash-format", "").lower()
        companion_dists = sorted((REPO_ROOT / "scripts").glob(f"vyx-*/dist/{fn}"))
        local_candidates = [
            REPO_ROOT / os.path.dirname(rel) / fn,
            REPO_ROOT / "dist" / fn,
            *companion_dists,
            REPO_ROOT / "archive" / fn,
            cache_dir / fn,
        ]
        src = next((p for p in local_candidates if p.exists() and verify_declared(p, expected, hfmt)), None)
        if src is None:
            cached = cache_dir / fn
            tmp = cached.with_name(cached.name + ".part")
            download_to(url, tmp, timeout=300)
            if not verify_declared(tmp, expected, hfmt):
                got = hashes_of(tmp)[hfmt]
                tmp.unlink(missing_ok=True)
                raise RuntimeError(f"{hfmt.upper()} mismatch for {fn}: expected {expected}, got {got}")
            tmp.replace(cached)
            src = cached
        hs = hashes_of(src)
        mods_out.append({"path": f"{os.path.dirname(rel)}/{fn}", "url": url, "sha1": hs["sha1"], "size": hs["size"]})

    mods_out.sort(key=lambda x: x["path"])
    overrides.sort(key=lambda x: x["path"])

    manifest = {
        "name": pack["name"],
        "version": pack["version"],
        "minecraft": pack["versions"]["minecraft"],
        "neoforge": pack["versions"]["neoforge"],
        "rawBase": RAW_BASE,
        "mods": mods_out,
        "overrides": overrides,
        "retired": retired_files(),
    }
    out_path = REPO_ROOT / "server" / "server-manifest.json"
    out_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"==> Wrote {out_path} ({len(mods_out)} server mods, {len(overrides)} server overrides)")


if __name__ == "__main__":
    main()
