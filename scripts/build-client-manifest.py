#!/usr/bin/env python3
"""Generate prism/client-manifest.json and prism/client-manifest.sha256 for Prism auto-updates.

Resolves direct CDN URLs + SHA-1 hashes for ALL client-side metafiles (Modrinth mods,
CurseForge mods, shaderpacks, and GitHub-Release hosted resourcepacks/shaderpacks)
and SHA-256 hashes for all client override files so vyx-auto-update.ps1/.sh can
incrementally update any Prism instance in seconds with zero CurseForge prompts.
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

from pack_history import is_seed_once, retired_files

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
            headers={"User-Agent": "Vyx-Craft-ClientManifest/1.0"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            for v in json.loads(resp.read()):
                out[v["id"]] = v
    return out


def resolve_cf(rel: str, meta: dict, cache_dir: Path) -> dict:
    fid = meta["update"]["curseforge"]["file-id"]
    fn = meta["filename"]
    folder = os.path.dirname(rel)
    dest_rel = f"{folder}/{fn}" if folder else fn
    expected = meta["download"]["hash"].lower()
    hfmt = meta["download"]["hash-format"].lower()
    url = cf_cdn_url(fid, fn)

    cached = cache_dir / f"{fid}-{fn}"
    if cached.exists():
        s1, _, size = sha_file(cached)
        if hfmt != "sha1" or s1 == expected:
            return {"path": dest_rel, "url": url, "sha1": s1, "size": size}

    tmp = cached.with_name(cached.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ClientManifest/1.0"})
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
    return {"path": dest_rel, "url": url, "sha1": s1, "size": size}


def main() -> None:
    os.chdir(REPO_ROOT)
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    index = tomllib.loads((REPO_ROOT / "index.toml").read_text(encoding="utf-8"))
    cache_dir = Path.home() / ".cache" / "vyx-cf-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    mr_items = []
    cf_items = []
    url_items = []
    overrides = []

    for entry in index.get("files", []):
        rel = entry["file"]
        if entry.get("metafile"):
            meta = tomllib.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
            if meta.get("side", "both") == "server":
                continue
            upd = meta.get("update", {})
            if "modrinth" in upd:
                mr_items.append((rel, meta))
            elif "curseforge" in upd:
                cf_items.append((rel, meta))
            elif meta.get("download", {}).get("url"):
                url_items.append((rel, meta))
        else:
            _, s256, size = sha_file(REPO_ROOT / rel)
            overrides.append(
                {
                    "path": rel,
                    "url": f"{RAW_BASE}/{urllib.parse.quote(rel)}",
                    "sha256": s256,
                    "size": size,
                    **({"once": True} if is_seed_once(rel) else {}),
                }
            )

    ver_map = fetch_modrinth_versions([m["update"]["modrinth"]["version"] for _, m in mr_items])
    files_out = []

    for rel, meta in mr_items:
        vdata = ver_map[meta["update"]["modrinth"]["version"]]
        fn = meta["filename"]
        folder = os.path.dirname(rel)
        dest_rel = f"{folder}/{fn}" if folder else fn
        fobj = next((f for f in vdata["files"] if f["filename"] == fn), None)
        if fobj is None:
            fobj = next((f for f in vdata["files"] if f.get("primary")), vdata["files"][0])
        files_out.append(
            {
                "path": dest_rel,
                "url": fobj["url"],
                "sha1": fobj["hashes"]["sha1"],
                "size": fobj["size"],
            }
        )

    if cf_items:
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = [ex.submit(resolve_cf, rel, meta, cache_dir) for rel, meta in cf_items]
            for fut in as_completed(futs):
                files_out.append(fut.result())

    for rel, meta in url_items:
        fn = meta["filename"]
        folder = os.path.dirname(rel)
        dest_rel = f"{folder}/{fn}" if folder else fn
        url = meta["download"]["url"]
        local_candidates = [REPO_ROOT / dest_rel, REPO_ROOT / "archive" / fn, cache_dir / fn]
        src = next((p for p in local_candidates if p.exists()), None)
        if src is None:
            cached = cache_dir / fn
            tmp = cached.with_name(cached.name + ".part")
            req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ClientManifest/1.0"})
            with urllib.request.urlopen(req, timeout=300) as r, tmp.open("wb") as out:
                while True:
                    c = r.read(256 * 1024)
                    if not c:
                        break
                    out.write(c)
            tmp.replace(cached)
            src = cached
        s1, _, size = sha_file(src)
        files_out.append({"path": dest_rel, "url": url, "sha1": s1, "size": size})

    files_out.sort(key=lambda x: x["path"])
    overrides.sort(key=lambda x: x["path"])

    body = {
        "name": pack["name"],
        "version": pack["version"],
        "minecraft": pack["versions"]["minecraft"],
        "neoforge": pack["versions"]["neoforge"],
        "rawBase": RAW_BASE,
        "files": files_out,
        "overrides": overrides,
        "retired": retired_files(),
    }
    raw_bytes = (json.dumps(body, indent=2) + "\n").encode("utf-8")
    digest = hashlib.sha256(raw_bytes).hexdigest()

    out_dir = REPO_ROOT / "prism"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "client-manifest.json").write_bytes(raw_bytes)
    (out_dir / "client-manifest.sha256").write_text(digest + "\n", encoding="utf-8")
    print(f"==> Wrote prism/client-manifest.json ({len(files_out)} client downloads, {len(overrides)} overrides, sha256={digest[:12]})")


if __name__ == "__main__":
    main()
