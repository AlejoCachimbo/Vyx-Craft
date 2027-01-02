#!/usr/bin/env python3
"""Check or sync external Vyx companion repositories from their latest GitHub Releases.

Manages:
  1. AlejoCachimbo/Vyx-Shaders -> shaderpacks/vyx-shaders.pw.toml
     (+ optional version mentions in README.md and docs/VYX_CRAFT_PLAYBOOK.md)
  2. AlejoCachimbo/Vyx-Craft-Textures -> resourcepacks/vyx-craft-textures-*.pw.toml (12 packs)

Uses `gh release view` (falls back to GitHub REST API if `gh` is unavailable), downloads
changed release assets into ~/.cache/vyx-cf-cache/ to compute exact SHA-512 digests, and
updates the packwiz `.pw.toml` metafiles cleanly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[1]
CACHE_DIR = Path.home() / ".cache" / "vyx-cf-cache"

SHADERS_REPO = "AlejoCachimbo/Vyx-Shaders"
TEXTURES_REPO = "AlejoCachimbo/Vyx-Craft-Textures"


def fetch_latest_release(repo: str) -> dict:
    """Return {'tagName': ..., 'assets': [{'name': ..., 'url': ...}]} for a GitHub repo's latest release."""
    try:
        r = subprocess.run(
            ["gh", "release", "view", "--repo", repo, "--json", "tagName,name,assets"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(r.stdout)
        return {
            "tagName": data["tagName"],
            "name": data.get("name", data["tagName"]),
            "assets": [{"name": a["name"], "url": a["url"]} for a in data.get("assets", [])],
        }
    except Exception:
        req = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/releases/latest",
            headers={"User-Agent": "Vyx-Craft-ExternalSync/1.0", "Accept": "application/vnd.github+json"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
        return {
            "tagName": data["tag_name"],
            "name": data.get("name", data["tag_name"]),
            "assets": [
                {"name": a["name"], "url": a["browser_download_url"]}
                for a in data.get("assets", [])
            ],
        }


def download_sha512(url: str, cache_key: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cached = CACHE_DIR / cache_key
    if not cached.exists():
        tmp = cached.with_name(cached.name + ".part")
        req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-ExternalSync/1.0"})
        with urllib.request.urlopen(req, timeout=300) as resp, tmp.open("wb") as out:
            while True:
                chunk = resp.read(256 * 1024)
                if not chunk:
                    break
                out.write(chunk)
        tmp.replace(cached)
    h = hashlib.sha512()
    with cached.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def render_pw_toml(name: str, filename: str, side: str, url: str, sha512: str) -> str:
    return (
        f'name = {json.dumps(name)}\n'
        f'filename = {json.dumps(filename)}\n'
        f'side = {json.dumps(side)}\n'
        f'\n'
        f'[download]\n'
        f'url = {json.dumps(url)}\n'
        f'hash-format = "sha512"\n'
        f'hash = {json.dumps(sha512)}\n'
    )


def sync_shaders(apply: bool) -> tuple[bool, str]:
    pw_path = REPO_ROOT / "shaderpacks/vyx-shaders.pw.toml"
    cur = tomllib.loads(pw_path.read_text(encoding="utf-8"))
    cur_url = cur["download"]["url"]
    rel = fetch_latest_release(SHADERS_REPO)
    tag = rel["tagName"]
    ver = tag.removeprefix("vyx-").removeprefix("v")
    asset = next(
        (a for a in rel["assets"] if a["name"].startswith("Vyx-Shaders") and a["name"].endswith(".zip")),
        None,
    )
    if not asset:
        raise RuntimeError(f"No Vyx-Shaders*.zip asset found in {SHADERS_REPO}@{tag}")

    new_url = asset["url"]
    if cur_url == new_url:
        print(f"==> [Vyx-Shaders] Up to date ({tag})")
        return False, ver

    print(f"==> [Vyx-Shaders] Update available: {cur_url.rsplit('/', 2)[-2]} -> {tag} ({asset['name']})")
    if not apply:
        return True, ver

    digest = download_sha512(new_url, f"shaders-{tag}-{asset['name']}")
    pw_path.write_text(
        render_pw_toml(cur["name"], cur["filename"], cur.get("side", "client"), new_url, digest),
        encoding="utf-8",
    )
    # Keep shader version string in README.md and docs/VYX_CRAFT_PLAYBOOK.md aligned.
    for doc_rel in ("README.md", "docs/VYX_CRAFT_PLAYBOOK.md"):
        doc = REPO_ROOT / doc_rel
        if doc.exists():
            txt = doc.read_text(encoding="utf-8")
            updated = re.sub(
                r"(\[Vyx Shaders\]\(https://github\.com/AlejoCachimbo/Vyx-Shaders\)\s+`)[0-9]+\.[0-9]+\.[0-9]+(`)",
                rf"\g<1>{ver}\g<2>",
                txt,
            )
            if updated != txt:
                doc.write_text(updated, encoding="utf-8")
    print(f"    Updated {pw_path.relative_to(REPO_ROOT)} to {tag} (sha512={digest[:12]})")
    return True, ver


def sync_textures(apply: bool) -> tuple[bool, str]:
    pw_files = sorted((REPO_ROOT / "resourcepacks").glob("vyx-craft-textures-*.pw.toml"))
    rel = fetch_latest_release(TEXTURES_REPO)
    tag = rel["tagName"]
    assets_by_name = {a["name"]: a["url"] for a in rel["assets"]}

    changed_count = 0
    for pw_path in pw_files:
        cur = tomllib.loads(pw_path.read_text(encoding="utf-8"))
        fn = cur["filename"]
        if fn not in assets_by_name:
            raise RuntimeError(f"Asset {fn} missing from {TEXTURES_REPO}@{tag}")
        new_url = assets_by_name[fn]
        if cur["download"]["url"] == new_url:
            continue
        changed_count += 1
        if apply:
            digest = download_sha512(new_url, f"textures-{tag}-{fn}")
            pw_path.write_text(
                render_pw_toml(cur["name"], fn, cur.get("side", "client"), new_url, digest),
                encoding="utf-8",
            )

    if changed_count == 0:
        print(f"==> [Vyx-Craft-Textures] Up to date ({tag}, {len(pw_files)} packs)")
        return False, tag

    if apply:
        print(f"==> [Vyx-Craft-Textures] Updated {changed_count}/{len(pw_files)} packs to {tag}")
    else:
        print(f"==> [Vyx-Craft-Textures] Update available: {changed_count}/{len(pw_files)} packs behind {tag}")
    return True, tag


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check for newer external releases without editing files (default)")
    mode.add_argument("--apply", action="store_true", help="Download hashes and update shader/texture .pw.toml files")
    args = parser.parse_args()

    apply = bool(args.apply)
    s_changed, s_ver = sync_shaders(apply)
    t_changed, t_tag = sync_textures(apply)
    if not apply and (s_changed or t_changed):
        print(f"    Run `python3 scripts/sync-external-packs.py --apply` to update (Shaders {s_ver}, Textures {t_tag}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
