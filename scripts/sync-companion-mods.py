#!/usr/bin/env python3
"""Build in-repo Vyx companion micro-mods (scripts/vyx-*/mod.json) and sync mods/*.pw.toml.

Standard convention for any in-repo companion micro-mod:
  - Lives in scripts/vyx-<slug>/ with build.sh and mod.json:
      {"slug": "...", "name": "...", "filename": "...", "side": "client"|"server"|"both"}
  - build.sh deterministically writes scripts/vyx-<slug>/dist/<filename>.
  - If mods/<slug>.pw.toml already matches the built JAR's filename + SHA-512 AND
    points to a release tag that already exists on GitHub (or != current unpublished tag),
    its existing published URL is preserved untouched.
  - Otherwise, mods/<slug>.pw.toml is created/updated to point at the target release tag
    (https://github.com/AlejoCachimbo/Vyx-Craft/releases/download/<tag>/<filename>)
    and the JAR is staged in dist/ and listed in dist/release-assets.json so
    scripts/release.py uploads it alongside the .mrpack and server installer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_SLUG = "AlejoCachimbo/Vyx-Craft"
RELEASE_URL_RE = re.compile(
    rf"^https://github\.com/{re.escape(REPO_SLUG)}/releases/download/([^/]+)/([^/]+)$"
)


def sha512_of(path: Path) -> str:
    h = hashlib.sha512()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_pack_version() -> str:
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    return pack["version"]


def existing_git_tags() -> set[str]:
    r = subprocess.run(
        ["git", "tag", "--list"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if r.returncode != 0:
        return set()
    return {line.strip() for line in r.stdout.splitlines() if line.strip()}


def discover_companion_mods() -> list[tuple[Path, dict]]:
    found = []
    for meta_path in sorted((REPO_ROOT / "scripts").glob("vyx-*/mod.json")):
        mod_dir = meta_path.parent
        build_sh = mod_dir / "build.sh"
        if not build_sh.exists():
            raise RuntimeError(f"{meta_path} has no sibling build.sh")
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        for key in ("slug", "name", "filename", "side"):
            if not meta.get(key):
                raise RuntimeError(f"{meta_path} missing required field {key!r}")
        if meta["side"] not in ("client", "server", "both"):
            raise RuntimeError(f"{meta_path} invalid side {meta['side']!r}")
        found.append((mod_dir, meta))
    return found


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tag",
        help="Target GitHub Release tag for new/updated companion mod URLs (default: v<pack.toml version>)",
    )
    parser.add_argument(
        "--no-build",
        action="store_true",
        help="Skip running build.sh if dist/<filename> already exists",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify mods/<slug>.pw.toml matches built JARs without modifying files",
    )
    args = parser.parse_args()

    target_tag = args.tag or f"v{read_pack_version()}"
    if not target_tag.startswith("v"):
        target_tag = "v" + target_tag

    tags = existing_git_tags()
    mods = discover_companion_mods()
    dist_dir = REPO_ROOT / "dist"
    assets_manifest: list[dict] = []
    check_errors: list[str] = []

    for mod_dir, meta in mods:
        slug = meta["slug"]
        name = meta["name"]
        filename = meta["filename"]
        side = meta["side"]
        jar_path = mod_dir / "dist" / filename

        if not (args.no_build and jar_path.exists()):
            print(f"==> Building companion mod {slug} ({mod_dir.relative_to(REPO_ROOT)})...")
            subprocess.run(["bash", str(mod_dir / "build.sh")], cwd=mod_dir, check=True)

        if not jar_path.exists():
            raise RuntimeError(f"Expected built JAR at {jar_path}, but it does not exist")

        digest = sha512_of(jar_path)
        pw_path = REPO_ROOT / "mods" / f"{slug}.pw.toml"
        existing = tomllib.loads(pw_path.read_text(encoding="utf-8")) if pw_path.exists() else None

        existing_url = existing.get("download", {}).get("url", "") if existing else ""
        existing_hash = existing.get("download", {}).get("hash", "").lower() if existing else ""
        existing_fn = existing.get("filename", "") if existing else ""
        existing_side = existing.get("side", "") if existing else ""
        existing_name = existing.get("name", "") if existing else ""

        url_match = RELEASE_URL_RE.match(existing_url)
        existing_tag = url_match.group(1) if url_match else None
        # Reuse existing URL only when hash+filename match AND the tag is already published (not target_tag).
        already_published = bool(
            existing
            and existing_fn == filename
            and existing_hash == digest
            and existing_url
            and (existing_tag is None or (existing_tag in tags and existing_tag != target_tag))
        )

        desired_url = (
            existing_url
            if already_published
            else f"https://github.com/{REPO_SLUG}/releases/download/{target_tag}/{filename}"
        )
        needs_upload = not already_published
        desired_toml = render_pw_toml(name, filename, side, desired_url, digest)

        if args.check:
            if not pw_path.exists():
                check_errors.append(f"Missing {pw_path.relative_to(REPO_ROOT)} for companion mod {slug}")
            elif (
                existing_fn != filename
                or existing_hash != digest
                or existing_side != side
                or existing_name != name
            ):
                check_errors.append(
                    f"{pw_path.relative_to(REPO_ROOT)} is out of sync with {jar_path.relative_to(REPO_ROOT)} "
                    f"(expected sha512={digest[:16]}..., side={side})"
                )
            else:
                state = f"published at {existing_tag}" if already_published else f"queued for {existing_tag or target_tag}"
                print(f"    [OK] {slug}: sha512={digest[:12]} ({state})")
            continue

        current_text = pw_path.read_text(encoding="utf-8") if pw_path.exists() else ""
        if current_text != desired_toml:
            pw_path.write_text(desired_toml, encoding="utf-8")
            print(f"    [SYNC] Wrote {pw_path.relative_to(REPO_ROOT)} -> {desired_url}")
        else:
            print(f"    [OK] {pw_path.relative_to(REPO_ROOT)} up to date ({desired_url})")

        if needs_upload:
            dist_dir.mkdir(parents=True, exist_ok=True)
            staged = dist_dir / filename
            shutil.copy2(jar_path, staged)
            assets_manifest.append(
                {
                    "slug": slug,
                    "name": name,
                    "filename": filename,
                    "side": side,
                    "tag": target_tag,
                    "url": desired_url,
                    "sha512": digest,
                    "path": str(staged.relative_to(REPO_ROOT)),
                }
            )

    if args.check:
        if check_errors:
            for err in check_errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        print(f"==> Verified {len(mods)} companion micro-mod(s).")
        return 0

    dist_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = dist_dir / "release-assets.json"
    manifest_path.write_text(
        json.dumps({"tag": target_tag, "companion_mods": assets_manifest}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"==> Synced {len(mods)} companion micro-mod(s) "
        f"({len(assets_manifest)} queued for upload on {target_tag})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
