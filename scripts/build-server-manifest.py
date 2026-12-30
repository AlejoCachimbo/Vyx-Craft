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
}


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
        with urllib.request.urlopen(req, timeout=30) as resp:
            for v in json.loads(resp.read()):
                out[v["id"]] = v
    return out


def resolve_cf(rel: str, meta: dict, cache_dir: Path) -> dict:
    fid = meta["update"]["curseforge"]["file-id"]
    fn = meta["filename"]
    expected = meta["download"]["hash"].lower()
    hfmt = meta["download"]["hash-format"].lower()
    url = cf_cdn_url(fid, fn)

    cached = cache_dir / f"{fid}-{fn}"
    if cached.exists():
        s1, _, size = sha_file(cached)
        if hfmt != "sha1" or s1 == expected:
            return {"path": f"mods/{fn}", "url": url, "sha1": s1, "size": size}

    tmp = cached.with_name(cached.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ServerManifest/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)
    s1, _, size = sha_file(tmp)
    if hfmt == "sha1" and s1 != expected:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"SHA1 mismatch for {fn}: expected {expected}, got {s1}")
    tmp.replace(cached)
    return {"path": f"mods/{fn}", "url": url, "sha1": s1, "size": size}


def main() -> None:
    os.chdir(REPO_ROOT)
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    index = tomllib.loads((REPO_ROOT / "index.toml").read_text(encoding="utf-8"))
    cache_dir = Path.home() / ".cache" / "vyx-cf-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    mr_mods = []
    cf_mods = []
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
        else:
            if rel in CLIENT_ONLY_FILES or rel.startswith(CLIENT_ONLY_PREFIXES):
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
    for _, meta in mr_mods:
        vdata = ver_map[meta["update"]["modrinth"]["version"]]
        fn = meta["filename"]
        fobj = next((f for f in vdata["files"] if f["filename"] == fn), None)
        if fobj is None:
            fobj = next((f for f in vdata["files"] if f.get("primary")), vdata["files"][0])
        mods_out.append(
            {
                "path": f"mods/{fn}",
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
