#!/usr/bin/env python3
"""Fast, incremental in-place updater for a local Prism Launcher Vyx-Craft instance.

Syncs ONLY newly added/updated mods, shaders, resource packs, configs, quests,
and KubeJS scripts from this repo into an existing Prism instance in seconds —
never re-downloading unchanged mods and never touching saves/, options.txt,
servers.dat, screenshots/, or Xaero waypoints.

Usage:
  ./scripts/sync-prism.sh [--dry-run] [--enable-pixlli] [/path/to/instance/minecraft]
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time
import tomllib
import urllib.parse
import urllib.request

from pack_history import KEPT, is_seed_once, retired_files

REPO_ROOT = Path(__file__).resolve().parents[1]
PRISM_INSTANCES = Path("/mnt/c/Users/alejo/AppData/Roaming/PrismLauncher/instances")
DEFAULT_PRISM_MC = next(
    (
        p / "minecraft"
        for p in (PRISM_INSTANCES / "Vyx Craft", PRISM_INSTANCES / "Vyx-Craft-0.1.0")
        if (p / "minecraft").exists()
    ),
    PRISM_INSTANCES / "Vyx Craft" / "minecraft",
)
STATE_FILE = ".vyx-sync-manifest.json"
PIXLLI_PACK_IDS = [
    "file/Vyx-Craft-Textures-16x-Terrain.zip",
    "file/Vyx-Craft-Textures-16x-Building-Blocks.zip",
    "file/Vyx-Craft-Textures-16x-Plants.zip",
    "file/Vyx-Craft-Textures-16x-Machines.zip",
    "file/Vyx-Craft-Textures-16x-Items.zip",
    "file/Vyx-Craft-Textures-16x-Chests-Armor-Models.zip",
]
RETIRED_PIXLLI_PACK_IDS = {
    "file/Vyx-Craft-Pixlli-Complete.zip",
    "file/Vyx-Craft-Pixlli-1-Essentials-Blocks.zip",
    "file/Vyx-Craft-Pixlli-2-Essentials-Tools-Items.zip",
    "file/Vyx-Craft-Pixlli-3-Addons-Blocks.zip",
    "file/Vyx-Craft-Pixlli-4-Addons-Tools-Items.zip",
    "file/Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip",
}


def file_hash(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def cf_cdn_url(file_id: int, filename: str) -> str:
    fid = str(file_id)
    p1, p2 = fid[:-3], str(int(fid[-3:]))
    return f"https://mediafilez.forgecdn.net/files/{p1}/{p2}/{urllib.parse.quote(filename)}"


def download_meta(dest: Path, meta: dict, cache_dir: Path, dry_run: bool) -> tuple[str, str]:
    dl = meta.get("download", {})
    hfmt = dl.get("hash-format", "").lower()
    expected = dl.get("hash", "").lower()
    fn = meta["filename"]

    if dest.exists() and hfmt in ("sha1", "sha256", "sha512") and expected:
        if file_hash(dest, hfmt) == expected:
            return "skip", str(dest.name)

    url = dl.get("url")
    if not url and "curseforge" in meta.get("update", {}):
        fid = meta["update"]["curseforge"]["file-id"]
        url = cf_cdn_url(fid, fn)
        cached = cache_dir / f"{fid}-{fn}"
        if cached.exists() and (hfmt != "sha1" or file_hash(cached, "sha1") == expected):
            if not dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(cached, dest)
            return "cached", fn

    if not url:
        raise RuntimeError(f"No download URL for {fn}")

    if dry_run:
        return "download", fn

    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-Sync/1.0"})
            with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            if hfmt in ("sha1", "sha256", "sha512") and expected:
                got = file_hash(tmp, hfmt)
                if got != expected:
                    raise RuntimeError(f"Hash mismatch for {fn}: expected {expected}, got {got}")
            tmp.replace(dest)
            return "download", fn
        except Exception as e:
            last_err = e
            tmp.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(1 + attempt * 2)
    raise RuntimeError(f"Download failed after 3 attempts for {fn}: {last_err}")


def enable_pixlli_in_options(mc_dir: Path, dry_run: bool) -> bool:
    opt = mc_dir / "options.txt"
    if not opt.exists():
        return False
    lines = opt.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    changed = False
    for i, line in enumerate(lines):
        if line.startswith("resourcePacks:"):
            raw = line[len("resourcePacks:") :].strip()
            try:
                packs = json.loads(raw)
            except Exception:
                return False
            for old in list(RETIRED_PIXLLI_PACK_IDS):
                if old in packs:
                    packs.remove(old)
                    changed = True
            for pid in PIXLLI_PACK_IDS:
                if pid not in packs:
                    packs.append(pid)
                    changed = True
            if changed:
                ending = "\r\n" if line.endswith("\r\n") else "\n"
                lines[i] = "resourcePacks:" + json.dumps(packs, separators=(",", ":")) + ending
            break
    if changed and not dry_run:
        opt.write_text("".join(lines), encoding="utf-8")
    return changed


def merge_dh_ignored_dimensions(mc_dir: Path, dry_run: bool) -> list[str]:
    """Non-destructively append newly ignored pack dimensions into an existing DistantHorizons.toml."""
    repo_dh = REPO_ROOT / "config" / "DistantHorizons.toml"
    dst_dh = mc_dir / "config" / "DistantHorizons.toml"
    if not repo_dh.exists() or not dst_dh.exists():
        return []
    try:
        repo_cfg = tomllib.loads(repo_dh.read_text(encoding="utf-8"))
        repo_csv = (
            repo_cfg.get("client", {})
            .get("advanced", {})
            .get("graphics", {})
            .get("experimental", {})
            .get("ignoredDimensionCsv", "")
        )
    except Exception:
        return []
    repo_dims = [d.strip() for d in str(repo_csv).split(",") if d.strip()]
    if not repo_dims:
        return []

    raw = dst_dh.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(r'^([ \t]*ignoredDimensionCsv[ \t]*=[ \t]*)"([^"]*)"([ \t]*\r?)$', re.MULTILINE)
    m = pat.search(raw)
    if not m:
        return []

    existing = [d.strip() for d in m.group(2).split(",") if d.strip()]
    existing_set = set(existing)
    added = [d for d in repo_dims if d not in existing_set]
    if not added:
        return []

    merged_csv = ",".join(existing + added)
    if not dry_run:
        updated = raw[: m.start()] + f'{m.group(1)}"{merged_csv}"{m.group(3)}' + raw[m.end() :]
        dst_dh.write_text(updated, encoding="utf-8")
    return added


def main() -> None:
    parser = argparse.ArgumentParser(description="Incrementally sync Vyx-Craft into a Prism Launcher instance.")
    parser.add_argument("target", nargs="?", type=Path, default=DEFAULT_PRISM_MC, help="Path to Prism instance minecraft/ directory")
    parser.add_argument("--dry-run", action="store_true", help="Show what would change without modifying any files")
    parser.add_argument("--enable-pixlli", action="store_true", help="Also ensure both Pixlli resource packs are enabled in options.txt")
    args = parser.parse_args()

    mc_dir: Path = args.target
    if not mc_dir.exists():
        raise SystemExit(f"Target minecraft directory not found: {mc_dir}")

    os.chdir(REPO_ROOT)
    index = tomllib.loads((REPO_ROOT / "index.toml").read_text(encoding="utf-8"))
    cache_dir = Path.home() / ".cache" / "vyx-cf-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    prev_manifest_path = mc_dir / STATE_FILE
    prev_managed: set[str] = set()
    if prev_manifest_path.exists():
        try:
            prev_managed = set(json.loads(prev_manifest_path.read_text(encoding="utf-8")).get("files", []))
        except Exception:
            prev_managed = set()

    current_managed: set[str] = {k["path"] for k in KEPT}
    meta_jobs: list[tuple[Path, dict]] = []
    override_files: list[str] = []

    for entry in index.get("files", []):
        rel = entry["file"]
        if entry.get("metafile"):
            meta = tomllib.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))
            if meta.get("side", "both") == "server":
                continue
            folder = os.path.dirname(rel)
            dest_rel = f"{folder}/{meta['filename']}" if folder else meta["filename"]
            current_managed.add(dest_rel)
            meta_jobs.append((mc_dir / dest_rel, meta))
        else:
            current_managed.add(rel)
            override_files.append(rel)

    mode_tag = "[DRY RUN] " if args.dry_run else ""
    print(f"==> {mode_tag}Syncing Vyx-Craft into {mc_dir}")

    # 1. Sync metafiles (mods, shaders, resourcepacks from Modrinth/CurseForge)
    counts = {"skip": 0, "download": 0, "cached": 0}
    updated_metas: list[str] = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(download_meta, dest, meta, cache_dir, args.dry_run) for dest, meta in meta_jobs]
        for fut in as_completed(futs):
            status, fn = fut.result()
            counts[status] += 1
            if status != "skip":
                updated_metas.append(f"{status}: {fn}")

    # 2. Sync override files (configs, kubejs, quests, local shaders/resourcepacks)
    copied = 0
    unchanged = 0
    copied_list: list[str] = []
    for rel in override_files:
        src = REPO_ROOT / rel
        dst = mc_dir / rel
        if dst.exists() and is_seed_once(rel):
            unchanged += 1
            continue
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            if file_hash(src, "sha256") == file_hash(dst, "sha256"):
                unchanged += 1
                continue
        copied += 1
        copied_list.append(rel)
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    # 3. Remove retired pack files (only files previously managed by Vyx-Craft + known retired quests)
    removed: list[str] = []
    to_remove = sorted((prev_managed - current_managed) | set(retired_files()))
    for rel in to_remove:
        p = mc_dir / rel
        if p.exists() and p.is_file():
            removed.append(rel)
            if not args.dry_run:
                p.unlink()

    if not args.dry_run:
        prev_manifest_path.write_text(
            json.dumps({"files": sorted(current_managed)}, indent=2) + "\n",
            encoding="utf-8",
        )

    dh_merged = merge_dh_ignored_dimensions(mc_dir, args.dry_run)

    pixlli_updated = False
    if args.enable_pixlli:
        pixlli_updated = enable_pixlli_in_options(mc_dir, args.dry_run)

    print(
        f"  Mods/Packs: {counts['download']} downloaded, {counts['cached']} from cache, "
        f"{counts['skip']} unchanged"
    )
    for item in sorted(updated_metas):
        print(f"    + {item}")
    print(f"  Overrides:  {copied} updated, {unchanged} unchanged")
    for item in copied_list[:20]:
        print(f"    ~ {item}")
    if len(copied_list) > 20:
        print(f"    ... and {len(copied_list) - 20} more")
    if removed:
        print(f"  Retired:    {len(removed)} removed")
        for item in removed:
            print(f"    - {item}")
    if dh_merged:
        print(f"  DistantHorizons.toml: merged {len(dh_merged)} newly ignored dimension(s): {', '.join(dh_merged)}")
    if args.enable_pixlli:
        print(f"  options.txt texture packs: {'enabled' if pixlli_updated else 'already enabled'}")
    print("Done! Your saves/, servers.dat, screenshots/, and waypoints were untouched.")


if __name__ == "__main__":
    main()
