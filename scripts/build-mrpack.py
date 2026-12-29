#!/usr/bin/env python3
"""Fast, SHA-verified .mrpack exporter for packwiz repos (Prism Launcher friendly).

- Resolves all Modrinth mods in bulk via /v2/versions.
- Computes SHA1/SHA512/size for CurseForge mods (cached in ~/.cache/vyx-cf-cache)
  and links their official mediafilez.forgecdn.net URLs directly in modrinth.index.json
  by default (tiny .mrpack, no untrusted-override warning in Prism Launcher).
- Pass --bundle-cf to bundle CurseForge jars into overrides/mods/ for Modrinth App.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import argparse
import hashlib
import json
import os
import socket
import tomllib
import urllib.parse
import urllib.request
import zipfile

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


def hash_file(path: str) -> tuple[str, str, int]:
    h1 = hashlib.sha1()
    h512 = hashlib.sha512()
    size = 0
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h1.update(chunk)
            h512.update(chunk)
            size += len(chunk)
    return h1.hexdigest(), h512.hexdigest(), size


def resolve_cf_mod(rel: str, meta: dict, cache_dir: str) -> tuple[str, str, str, str, int, str]:
    fid = meta["update"]["curseforge"]["file-id"]
    fn = meta["filename"]
    expected_hash = meta["download"]["hash"].lower()
    hash_fmt = meta["download"]["hash-format"].lower()
    url = cf_cdn_url(fid, fn)

    cached = os.path.join(cache_dir, f"{fid}-{fn}")
    if os.path.exists(cached):
        s1, s512, size = hash_file(cached)
        if hash_fmt != "sha1" or s1 == expected_hash:
            return rel, cached, url, s1, size, s512

    tmp = f"{cached}.part"
    req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-Exporter/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
        while True:
            chunk = resp.read(256 * 1024)
            if not chunk:
                break
            out.write(chunk)

    s1, s512, size = hash_file(tmp)
    if hash_fmt == "sha1" and s1 != expected_hash:
        os.remove(tmp)
        raise RuntimeError(f"SHA1 mismatch for {fn}: expected {expected_hash}, got {s1}")

    os.replace(tmp, cached)
    return rel, cached, url, s1, size, s512


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", help="Output .mrpack path")
    parser.add_argument(
        "--bundle-cf",
        action="store_true",
        help="Bundle CurseForge jars in overrides/mods/ instead of linking forgecdn URLs",
    )
    args = parser.parse_args()

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    out_path = os.path.abspath(args.output)
    os.chdir(repo_root)

    with open("pack.toml", "rb") as f:
        pack = tomllib.load(f)
    with open("index.toml", "rb") as f:
        index = tomllib.load(f)

    mr_mods = []
    cf_mods = []
    url_files = []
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
            elif meta.get("download", {}).get("url"):
                url_files.append((rel, meta))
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
        mode_desc = "bundling" if args.bundle_cf else "linking CDN URLs for"
        print(f"==> Verifying & {mode_desc} {len(cf_mods)} CurseForge mods...")
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {ex.submit(resolve_cf_mod, rel, meta, cache_dir): (rel, meta) for rel, meta in cf_mods}
            for fut in as_completed(futs):
                rel, meta = futs[fut]
                _, cached_path, url, s1, size, s512 = fut.result()
                folder = os.path.dirname(rel)
                dest_rel = f"{folder}/{meta['filename']}" if folder else meta["filename"]
                if args.bundle_cf:
                    cf_bundled.append((f"overrides/{dest_rel}", cached_path))
                else:
                    manifest_files.append(
                        {
                            "path": dest_rel,
                            "hashes": {"sha1": s1, "sha512": s512},
                            "env": env_from_side(meta.get("side", "both")),
                            "downloads": [url],
                            "fileSize": size,
                        }
                    )

    if url_files:
        print(f"==> Resolving {len(url_files)} direct-URL assets (GitHub Releases / external)...")
        for rel, meta in url_files:
            fn = meta["filename"]
            url = meta["download"]["url"]
            folder = os.path.dirname(rel)
            dest_rel = f"{folder}/{fn}" if folder else fn
            expected = meta["download"].get("hash", "").lower()
            hfmt = meta["download"].get("hash-format", "").lower()
            # Prefer local file or cache to compute exact sha1/sha512/size without redownloading
            local_candidates = [dest_rel, os.path.join("archive", fn), os.path.join(cache_dir, fn)]
            src_path = next((p for p in local_candidates if os.path.exists(p)), None)
            if src_path is None:
                cached = os.path.join(cache_dir, fn)
                tmp = f"{cached}.part"
                req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-Exporter/1.0"})
                with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as out:
                    while True:
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        out.write(chunk)
                os.replace(tmp, cached)
                src_path = cached
            s1, s512, size = hash_file(src_path)
            if hfmt == "sha512" and expected and s512 != expected:
                raise RuntimeError(f"SHA512 mismatch for {fn}: expected {expected}, got {s512}")
            if hfmt == "sha1" and expected and s1 != expected:
                raise RuntimeError(f"SHA1 mismatch for {fn}: expected {expected}, got {s1}")
            manifest_files.append(
                {
                    "path": dest_rel,
                    "hashes": {"sha1": s1, "sha512": s512},
                    "env": env_from_side(meta.get("side", "client")),
                    "downloads": [url],
                    "fileSize": size,
                }
            )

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
        # Also seed top-level overrides/options.txt on fresh .mrpack imports so Pixlli & 6/6 defaults apply immediately
        if os.path.exists("config/defaultoptions/options.txt") and "options.txt" not in override_files:
            out_zip.write("config/defaultoptions/options.txt", "overrides/options.txt")
        for dest_path, cached_path in cf_bundled:
            out_zip.write(cached_path, dest_path)

    print(
        f"==> Built {out_path} ({len(manifest_files)} manifest downloads, "
        f"{len(cf_bundled)} bundled CF jars, {len(override_files)} config overrides)"
    )


if __name__ == "__main__":
    main()
