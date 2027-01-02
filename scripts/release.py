#!/usr/bin/env python3
"""Standard release orchestrator for Vyx-Craft.

Handles the complete release lifecycle in one repeatable command:
  1. Optional remote freshness check (`git fetch origin`) so releases never fork behind origin/main
  2. Optional external companion sync (`Vyx-Shaders` & `Vyx-Craft-Textures` GitHub Releases)
  3. Consistent version bump across pack.toml, README.md, FancyMenu title screen, and server JVM args
  4. Build & sync all in-repo companion micro-mods (`scripts/vyx-*/`) -> `mods/<slug>.pw.toml`
     + queue any new/changed JARs for GitHub Release upload (zero chicken-and-egg!)
  5. Pre-export pack verification (`scripts/verify-pack.py`)
  6. Export (`scripts/export-pack.sh`: packwiz refresh, .mrpack, server/client manifests, server zip)
  7. Post-export manifest verification (`scripts/verify-pack.py --check-manifests`)
  8. Generate structured release notes (`dist/RELEASE_NOTES.md`)
  9. (Unless --prepare-only) Commit, annotate tag `vX.Y.Z`, push `main` + tag, create GitHub Release
     uploading `.mrpack`, `-server-installer.zip`, AND any queued companion micro-mod JARs, then
     verify HTTP 200 on every published companion mod download URL.

Examples:
  # Check pack health & external shader/texture release freshness without editing files:
  python3 scripts/release.py --check-only

  # Prepare v0.1.28 locally (build companion mods, verify, export dist/) without committing/pushing:
  python3 scripts/release.py --bump patch --prepare-only --summary "110 Apexes & multi-route questbook"

  # Full release + GitHub Release publish (also syncing latest Shaders & Textures):
  python3 scripts/release.py --bump patch --sync-external --summary "110 Apexes & multi-route questbook"
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def run(cmd: list[str], *, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=REPO_ROOT, check=check, capture_output=capture, text=True)


def parse_semver(ver: str) -> tuple[int, int, int]:
    m = SEMVER_RE.match(ver.removeprefix("v"))
    if not m:
        raise ValueError(f"Expected MAJOR.MINOR.PATCH version, got {ver!r}")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def bump_semver(ver: str, kind: str) -> str:
    major, minor, patch = parse_semver(ver)
    if kind == "major":
        return f"{major + 1}.0.0"
    if kind == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def latest_published_version() -> str:
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    best = parse_semver(pack["version"])
    r = run(["git", "tag", "--list", "v*"], check=False, capture=True)
    if r.returncode == 0:
        for line in r.stdout.splitlines():
            m = SEMVER_RE.match(line.strip().removeprefix("v"))
            if m:
                cand = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
                if cand > best:
                    best = cand
    return f"{best[0]}.{best[1]}.{best[2]}"


def check_git_sync(allow_behind: bool, fetch: bool) -> None:
    if fetch:
        print("==> Fetching origin tags and refs...")
        run(["git", "fetch", "origin", "--tags"], check=False)
    branch = run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture=True).stdout.strip()
    behind_r = run(["git", "rev-list", "--count", "HEAD..origin/main"], check=False, capture=True)
    behind = int(behind_r.stdout.strip()) if behind_r.returncode == 0 and behind_r.stdout.strip().isdigit() else 0
    if behind > 0:
        msg = f"Local branch {branch!r} is {behind} commit(s) behind origin/main."
        if not allow_behind:
            raise RuntimeError(
                f"{msg} Sync with origin/main first (or pass --allow-behind for local testing)."
            )
        print(f"    [WARN] {msg} Continuing because --allow-behind was specified.")
    else:
        print(f"==> Git branch {branch!r} is up to date with origin/main.")


def bump_version_files(new_version: str) -> list[str]:
    changed: list[str] = []

    def update_file(rel: str, pattern: str, repl: str) -> None:
        p = REPO_ROOT / rel
        if not p.exists():
            return
        old = p.read_text(encoding="utf-8")
        new, count = re.subn(pattern, repl, old, count=1, flags=re.MULTILINE)
        if count == 0:
            raise RuntimeError(f"Could not locate version pattern in {rel}")
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed.append(rel)

    update_file("pack.toml", r'^(version\s*=\s*")\d+\.\d+\.\d+(")', rf"\g<1>{new_version}\g<2>")
    update_file("README.md", r"(Download `Vyx-Craft-)\d+\.\d+\.\d+(\.mrpack`)", rf"\g<1>{new_version}\g<2>")
    update_file(
        "config/fancymenu/customization/title_screen_layout.txt",
        r"(^\s*source\s*=\s*v)\d+\.\d+\.\d+(\s*·\s*NeoForge)",
        rf"\g<1>{new_version}\g<2>",
    )
    update_file(
        "server/user_jvm_args.txt",
        r"(# Tuned for the full v)\d+\.\d+\.\d+( pack)",
        rf"\g<1>{new_version}\g<2>",
    )
    return changed


def build_release_notes(version: str, summary: str, companion_mods: list[dict]) -> str:
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    mc = pack["versions"]["minecraft"]
    nf = pack["versions"]["neoforge"]
    shader_pw = tomllib.loads((REPO_ROOT / "shaderpacks/vyx-shaders.pw.toml").read_text(encoding="utf-8"))
    shader_tag = shader_pw["download"]["url"].rsplit("/", 2)[-2]
    tex_files = sorted((REPO_ROOT / "resourcepacks").glob("vyx-craft-textures-16x-*.pw.toml"))
    tex_tag = tomllib.loads(tex_files[0].read_text(encoding="utf-8"))["download"]["url"].rsplit("/", 2)[-2] if tex_files else "unknown"

    safe_name = pack["name"].replace(" ", "-")
    lines = [
        f"# Vyx-Craft v{version}",
        "",
        f"**Minecraft `{mc}` · NeoForge `{nf}` · Vyx Shaders `{shader_tag}` · Vyx Textures `{tex_tag}`**",
        "",
    ]
    if summary:
        lines += [summary, ""]

    lines += [
        "## Downloads",
        f"- **Client (Prism Launcher):** `{safe_name}-{version}.mrpack` (existing Prism instances auto-update on launch via `vyx-auto-update`)",
        f"- **Dedicated Server:** `{safe_name}-{version}-server-installer.zip` (existing servers update via `update-server.sh` / `update-server.bat`)",
        "",
    ]
    if companion_mods:
        lines += ["## Shipped Companion Micro-Mods", ""]
        for m in companion_mods:
            lines.append(f"- **{m['name']}** (`{m['filename']}`, side: `{m['side']}`, SHA-512: `{m['sha512'][:16]}...`)")
        lines.append("")

    # Include recent commit subjects since last v* tag when available.
    prev_tag_r = run(["git", "describe", "--tags", "--abbrev=0", "--match", "v*"], check=False, capture=True)
    if prev_tag_r.returncode == 0 and prev_tag_r.stdout.strip():
        prev_tag = prev_tag_r.stdout.strip()
        log_r = run(["git", "log", f"{prev_tag}..HEAD", "--oneline", "--no-merges"], check=False, capture=True)
        commits = [line.strip() for line in log_r.stdout.splitlines() if line.strip()]
        if commits:
            lines += [f"## Changes Since {prev_tag}", ""]
            lines += [f"- {c}" for c in commits[:30]]
            lines.append("")

    return "\n".join(lines)


def verify_live_urls(urls: list[str]) -> None:
    for url in urls:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Vyx-Craft-ReleaseVerify/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            if resp.status >= 400:
                raise RuntimeError(f"Uploaded asset URL returned HTTP {resp.status}: {url}")
        print(f"    [HTTP 200] {url}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ver_group = parser.add_mutually_exclusive_group()
    ver_group.add_argument("--version", help="Explicit target SemVer (e.g. 0.1.28)")
    ver_group.add_argument("--bump", choices=("patch", "minor", "major"), help="Auto-bump from latest published version")
    parser.add_argument("--summary", default="", help="Short release summary for commit message and release notes")
    parser.add_argument("--notes-file", help="Optional custom Markdown release notes file")
    parser.add_argument("--sync-external", action="store_true", help="Sync Vyx-Shaders & Vyx-Craft-Textures to latest GitHub Releases")
    parser.add_argument("--check-only", action="store_true", help="Run verification + external freshness checks only; modify nothing")
    parser.add_argument("--prepare-only", action="store_true", help="Build, verify, and export locally without git commit/tag/push/GitHub Release")
    parser.add_argument("--draft", action="store_true", help="Create the GitHub Release as a draft")
    parser.add_argument("--skip-quests", action="store_true", help="Forward --skip-quests to verify-pack.py")
    parser.add_argument("--allow-behind", action="store_true", help="Allow running even when behind origin/main")
    parser.add_argument("--no-fetch", action="store_true", help="Skip `git fetch origin --tags`")
    args = parser.parse_args()

    if args.check_only:
        check_git_sync(allow_behind=True, fetch=not args.no_fetch)
        v_cmd = [sys.executable, "scripts/verify-pack.py"]
        if args.skip_quests:
            v_cmd.append("--skip-quests")
        run(v_cmd)
        run([sys.executable, "scripts/sync-external-packs.py", "--check"])
        return 0

    check_git_sync(allow_behind=args.allow_behind or args.prepare_only, fetch=not args.no_fetch)

    if args.version:
        target_version = args.version.removeprefix("v")
        parse_semver(target_version)
    elif args.bump:
        target_version = bump_semver(latest_published_version(), args.bump)
    else:
        target_version = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))["version"]
        parse_semver(target_version)

    tag = f"v{target_version}"
    existing_tags = set(run(["git", "tag", "--list"], capture=True).stdout.splitlines())
    if not args.prepare_only and tag in existing_tags:
        raise RuntimeError(f"Tag {tag} already exists! Pass --bump patch or a newer --version.")

    print(f"==> Preparing Vyx-Craft release {tag} (prepare_only={args.prepare_only})...")

    if args.sync_external:
        run([sys.executable, "scripts/sync-external-packs.py", "--apply"])

    bumped = bump_version_files(target_version)
    if bumped:
        print(f"==> Updated version to {target_version} in: {', '.join(bumped)}")

    # 1. Build & sync all in-repo companion micro-mods -> mods/*.pw.toml + dist/release-assets.json
    run([sys.executable, "scripts/sync-companion-mods.py", "--tag", tag])

    # 2. Pre-export pack validation (quests, L2Hostility, JS, JSON, TOML, companion SHA parity)
    v_cmd = [sys.executable, "scripts/verify-pack.py"]
    if args.skip_quests:
        v_cmd.append("--skip-quests")
    run(v_cmd)

    # 3. Export .mrpack, manifests, and server installer (reusing just-built companion JARs)
    run(["bash", "scripts/export-pack.sh", "--tag", tag, "--no-build-companion-mods"])

    # 4. Post-export manifest verification
    v_post = [sys.executable, "scripts/verify-pack.py", "--check-manifests", "--skip-quests"]
    run(v_post)

    # 5. Assemble upload list & release notes
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    safe_name = pack["name"].replace(" ", "-")
    dist_dir = REPO_ROOT / "dist"
    mrpack = dist_dir / f"{safe_name}-{target_version}.mrpack"
    server_zip = dist_dir / f"{safe_name}-{target_version}-server-installer.zip"
    assets_data = json.loads((dist_dir / "release-assets.json").read_text(encoding="utf-8"))
    companion_mods = assets_data.get("companion_mods", [])

    upload_files = [mrpack, server_zip] + [REPO_ROOT / m["path"] for m in companion_mods]
    for f in upload_files:
        if not f.exists():
            raise RuntimeError(f"Expected release artifact missing: {f}")

    notes_path = dist_dir / "RELEASE_NOTES.md"
    if args.notes_file:
        notes_text = Path(args.notes_file).read_text(encoding="utf-8")
    else:
        notes_text = build_release_notes(target_version, args.summary, companion_mods)
    notes_path.write_text(notes_text, encoding="utf-8")

    print("\n==> Release artifacts staged:")
    for f in upload_files:
        size_mb = f.stat().st_size / (1024 * 1024)
        print(f"    - {f.relative_to(REPO_ROOT)} ({size_mb:.2f} MiB)")
    print(f"    - {notes_path.relative_to(REPO_ROOT)}")

    if args.prepare_only:
        print(
            f"\n==> Prepared {tag} locally (--prepare-only). Review `git status` / `dist/RELEASE_NOTES.md`, "
            f"then publish without --prepare-only when ready."
        )
        return 0

    # 6. Commit, annotate tag, push, and publish GitHub Release
    commit_msg = f"Release {tag}: {args.summary}" if args.summary else f"Release {tag}"
    print(f"\n==> Committing release {tag}...")
    run(["git", "add", "-A"])
    status = run(["git", "status", "--porcelain"], capture=True).stdout.strip()
    if status:
        run(["git", "commit", "-m", commit_msg])
    else:
        print("    Working tree already clean; tagging current HEAD.")

    run(["git", "tag", "-a", tag, "-m", f"Vyx-Craft {tag}"])
    print(f"==> Pushing main and {tag} to origin...")
    run(["git", "push", "origin", "HEAD:main", tag])

    gh_cmd = [
        "gh",
        "release",
        "create",
        tag,
        "--title",
        f"Vyx-Craft {tag}",
        "--notes-file",
        str(notes_path),
    ]
    if args.draft:
        gh_cmd.append("--draft")
    gh_cmd.extend(str(f) for f in upload_files)
    print(f"==> Publishing GitHub Release {tag} with {len(upload_files)} asset(s)...")
    run(gh_cmd)

    if companion_mods and not args.draft:
        print("==> Verifying live HTTP 200 on uploaded companion micro-mod URLs...")
        verify_live_urls([m["url"] for m in companion_mods])

    print(f"\n==> Published Vyx-Craft {tag} cleanly!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
