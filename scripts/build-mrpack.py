#!/usr/bin/env python3
"""Fast, SHA-verified .mrpack exporter for packwiz repos.

- Resolves all Modrinth mods in bulk via /v2/versions (no redundant jar downloads).
- Downloads & SHA1-verifies CurseForge mods in parallel (cached in ~/.cache/vyx-cf-cache)
  and places them in overrides/mods/ so the .mrpack works in both Modrinth App and Prism Launcher.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import sys
import tomllib
import urllib.parse
import urllib.request
import zipfile


def env_from_side(side: str) -> dict:
    if side == "client":
        return {"client": "required", "server": "unsupported"}
    if side == "server":
        return {"client": "unsupported", "server": "required"}
    return {"client": "required", "server": "required"}


def fetch_modrinth_versions(version_ids: list[str]) -> dict:
    out = {}
    for i in range(0, len(version_ids), 100):
        chunk = version_ids[i : i + 100]
        qs = urllib.parse.urlencode({"ids": json.dumps(chunk)})
        req = urllib.request.Request(
            f"https://api.modrinth.com/v2/versions?{qs}",
            headers={"User-Agent": "Vyx-Craft-Exporter/1.0"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            for v in json.loads(resp.read()):
                out[v["id"]] = v
    return out


def cf_cdn_url(file_id: int, filename: str) -> str:
    fid = str(file_id)
    p1, p2 = fid[:-3], str(int(fid[-3:]))
    return f"https://mediafilez.forgecdn.net/files/{p1}/{p2}/{urllib.parse.quote(filename)}"


def sha1_file(path: str) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_cf_mod(rel: str, meta: dict, cache_dir: str) -> tuple[str, str]:
    fid = meta["update"]["curseforge"]["file-id"]
    fn = meta["filename"]
    expected_hash = meta["download"]["hash"].lower()
    hash_fmt = meta["download"]["hash-format"].lower()

    cached = os.path.join(cache_dir, f"{fid}-{fn}")
    if os.path.exists(cached):
        if hash_fmt != "sha1" or sha1_file(cached) == expected_hash:
            return rel, cached

    url = cf_cdn_url(fid, fn)
    tmp = f"{cached}.part"
    req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-Exporter/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)

    if hash_fmt == "sha1":
        got = sha1_file(tmp)
        if got != expected_hash:
            os.remove(tmp)
            raise RuntimeError(f"SHA1 mismatch for {fn}: expected {expected_hash}, got {got}")

    os.replace(tmp, cached)
    return rel, cached


def main():
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    out_path = os.path.abspath(sys.argv[1])
    os.chdir(repo_root)

    with open("pack.toml", "rb") as f:
        pack = tomllib.load(f)
    with open("index.toml", "rb") as f:
        index = tomllib.load(f)

    mr_mods = []
    cf_mods = []
    override_files = []

    for entry in index.get("files", []):
        rel = entry["file"]
        if entry.get("metafile"):
            with open(rel, "rb") as mf:
                meta = tomllib.load(mf)
            upd = meta.get("update", {})
            if "modrinth" in upd:
                mr_mods.append((rel, meta))
            elif "curseforge" in upd:
                cf_mods.append((rel, meta))
            else:
                raise RuntimeError(f"Unsupported metafile source: {rel}")
        else:
            override_files.append(rel)

    print(f"==> Resolving {len(mr_mods)} Modrinth mods via batch API...")
    ver_map = fetch_modrinth_versions([m["update"]["modrinth"]["version"] for _, m in mr_mods])

    manifest_files = []
    for rel, meta in mr_mods:
        vid = meta["update"]["modrinth"]["version"]
        vdata = ver_map[vid]
        target_fn = meta["filename"]
        file_obj = next((f for f in vdata["files"] if f["filename"] == target_fn), None)
        if file_obj is None:
            file_obj = next((f for f in vdata["files"] if f.get("primary")), vdata["files"][0])
        folder = os.path.dirname(rel)
        dest_path = f"{folder}/{target_fn}" if folder else target_fn
        manifest_files.append(
            {
                "path": dest_path,
                "hashes": {
                    "sha1": file_obj["hashes"]["sha1"],
                    "sha512": file_obj["hashes"]["sha512"],
                },
                "env": env_from_side(meta.get("side", "both")),
                "downloads": [file_obj["url"]],
                "fileSize": file_obj["size"],
            }
        )

    cache_dir = os.path.expanduser("~/.cache/vyx-cf-cache")
    os.makedirs(cache_dir, exist_ok=True)
    cf_bundled = []
    if cf_mods:
        print(f"==> Fetching & verifying {len(cf_mods)} CurseForge mods in parallel...")
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {ex.submit(download_cf_mod, rel, meta, cache_dir): (rel, meta) for rel, meta in cf_mods}
            for fut in as_completed(futs):
                rel, meta = futs[fut]
                _, cached_path = fut.result()
                folder = os.path.dirname(rel)
                dest_path = f"overrides/{folder}/{meta['filename']}" if folder else f"overrides/{meta['filename']}"
                cf_bundled.append((dest_path, cached_path))
                print(f"    OK {meta['filename']}")

    manifest_files.sort(key=lambda x: x["path"])
    cf_bundled.sort(key=lambda x: x[0])

    deps = {"minecraft": pack["versions"]["minecraft"]}
    if "neoforge" in pack["versions"]:
        deps["neoforge"] = pack["versions"]["neoforge"]
    elif "fabric" in pack["versions"]:
        deps["fabric-loader"] = pack["versions"]["fabric"]
    elif "forge" in pack["versions"]:
        deps["forge"] = pack["versions"]["forge"]

    modrinth_index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": pack["version"],
        "name": pack["name"],
        "dependencies": deps,
        "files": manifest_files,
    }

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as out_zip:
        out_zip.writestr("modrinth.index.json", json.dumps(modrinth_index, indent=2))
        for rel in override_files:
            out_zip.write(rel, f"overrides/{rel}")
        for dest_path, cached_path in cf_bundled:
            out_zip.write(cached_path, dest_path)

    print(
        f"==> Built {out_path} ({len(manifest_files)} manifest mods, "
        f"{len(cf_bundled)} bundled CF jars, {len(override_files)} config overrides)"
    )


if __name__ == "__main__":
    main()
