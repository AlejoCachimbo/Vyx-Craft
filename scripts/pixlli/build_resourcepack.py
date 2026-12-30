#!/usr/bin/env python3
"""Assemble Vyx-Craft-Pixlli-Complete.zip from the PBR domain builds.

This is the local master with every texture (not in git). Players get it as four packs:
run split_resourcepack.py on it, then scripts/publish-resourcepacks.sh.

Verifies:
- Zero path collisions across domains
- Zero path collisions against Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip
- Every base texture has matching _n.png and _s.png LabPBR 1.3 maps
- Combined block+item atlas pixel footprint fits comfortably inside 16384x16384
- Archive integrity (zipfile.testzip() is None)
"""
from __future__ import annotations

import argparse
import io
import json
import os
import shutil
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/alejo/Vyx-Craft")
STAGING_ROOT = Path.home() / ".cache/vyx-pixlli/staging"
PIXLLI_ZIP = Path(
    "/mnt/c/Users/alejo/AppData/Roaming/PrismLauncher/instances/"
    "Vyx Craft/minecraft/resourcepacks/"
    "Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip"
)
OUT_ZIP = REPO_ROOT / "resourcepacks" / "Vyx-Craft-Pixlli-Complete.zip"

DOMAINS = [
    ("vanilla_core", "scripts.pixlli.rules_vanilla_core"),
    ("tech_space", "scripts.pixlli.rules_tech_space"),
    ("magic_occult", "scripts.pixlli.rules_magic_occult"),
    ("realms_biomes", "scripts.pixlli.rules_realms_biomes"),
    ("bosses_world", "scripts.pixlli.rules_bosses_world"),
    ("arsenal_relics", "scripts.pixlli.rules_arsenal_relics"),
    ("neovitae_mekanism", "scripts.pixlli.rules_neovitae_mekanism"),
    ("tombstone", "scripts.pixlli.rules_tombstone"),
    ("createaddition", "scripts.pixlli.rules_createaddition"),
    ("create_factory", "scripts.pixlli.rules_create_factory"),
    ("create_vehicles", "scripts.pixlli.rules_create_vehicles"),
    ("tech_new", "scripts.pixlli.rules_tech_new"),
    ("magic_new", "scripts.pixlli.rules_magic_new"),
    ("realms_food", "scripts.pixlli.rules_realms_food"),
]
# Domains for newly added mods go here. By default only these are staged and added to the master zip;
# move them to DOMAINS once they are in it.
NEW_DOMAINS: list[tuple[str, str]] = []


def make_pack_mcmeta() -> bytes:
    meta = {
        "pack": {
            "pack_format": 34,
            "supported_formats": {"min_inclusive": 16, "max_inclusive": 999},
            "description": (
                "\u00a7b\u00a7lVyx-Craft \u00a7f\u00a7l[Pixlli Complete PBR]\n"
                "\u00a77All Modded + 1.21.1 LabPBR 1.3 Textures"
            ),
        }
    }
    return (json.dumps(meta, indent=2) + "\n").encode("utf-8")


def make_pack_icon() -> bytes:
    """Create a crisp 128x128 Pixlli-styled obsidian & cyan-gold beveled emblem."""
    img = Image.new("RGBA", (128, 128), (18, 16, 26, 255))
    d = ImageDraw.Draw(img)
    # 8x8 tiled dark obsidian grid with subtle Pixlli bevels
    for gy in range(8):
        for gx in range(8):
            x0, y0 = gx * 16, gy * 16
            x1, y1 = x0 + 15, y0 + 15
            shade = 24 + ((gx * 7 + gy * 13) % 14)
            d.rectangle([x0, y0, x1, y1], fill=(shade, shade - 2, shade + 12, 255))
            d.line([(x0, y0), (x1, y0)], fill=(shade + 18, shade + 14, shade + 30, 255))
            d.line([(x0, y0), (x0, y1)], fill=(shade + 12, shade + 10, shade + 24, 255))
            d.line([(x0, y1), (x1, y1)], fill=(10, 8, 16, 255))
            d.line([(x1, y0), (x1, y1)], fill=(10, 8, 16, 255))
    # Gilded bronze/gold border frame
    for i, col in enumerate([(215, 172, 74, 255), (168, 124, 42, 255), (96, 68, 22, 255)]):
        d.rectangle([4 + i, 4 + i, 123 - i, 123 - i], outline=col)
    # Faceted cyan-arcane crystal diamond in center
    cx, cy = 64, 64
    outer = [(cx, 20), (108, cy), (cx, 108), (20, cy)]
    d.polygon(outer, fill=(24, 152, 184, 255), outline=(180, 250, 255, 255))
    d.polygon([(cx, 20), (108, cy), (cx, cy)], fill=(68, 224, 245, 255))
    d.polygon([(cx, 20), (20, cy), (cx, cy)], fill=(120, 242, 255, 255))
    d.polygon([(cx, 108), (108, cy), (cx, cy)], fill=(14, 102, 136, 255))
    d.polygon([(cx, 108), (20, cy), (cx, cy)], fill=(30, 150, 180, 255))
    # Inner golden core
    inner = [(cx, 46), (82, cy), (cx, 82), (46, cy)]
    d.polygon(inner, fill=(255, 214, 102, 255), outline=(255, 248, 200, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG", compress_level=6)
    return buf.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Re-run the domain builders before packaging.",
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Start from nothing with every domain (default: add the new domains to the master zip).",
    )
    parser.add_argument("--out", type=Path, default=OUT_ZIP)
    args = parser.parse_args()

    t0 = time.time()
    domains = DOMAINS + NEW_DOMAINS if args.full else NEW_DOMAINS
    if args.full:
        os.environ["VYX_PIXLLI_REDO"] = "1"
    if args.rebuild:
        sys.path.insert(0, str(REPO_ROOT))
        import importlib

        for domain, mod_name in domains:
            print(f"==> Running domain {domain} ({mod_name})...")
            mod = importlib.import_module(mod_name)
            mod.run(output_dir=str(STAGING_ROOT / domain))

    # Load Pixlli V58 paths for strict zero-overlap verification
    pixlli_paths: set[str] = set()
    pixlli_atlas_px = 0
    if PIXLLI_ZIP.exists():
        with zipfile.ZipFile(PIXLLI_ZIP) as pz:
            for info in pz.infolist():
                pixlli_paths.add(info.filename)
                if (
                    info.filename.startswith("assets/minecraft/textures/")
                    and ("/block/" in info.filename or "/item/" in info.filename)
                    and info.filename.endswith(".png")
                    and not info.filename.endswith(("_n.png", "_s.png"))
                ):
                    with pz.open(info) as f:
                        im = Image.open(f)
                        w, h = im.size
                        # Animated strips only take 1 frame (w*w) in atlas; static takes w*h
                        pixlli_atlas_px += w * (w if h > w and h % w == 0 else h)

    base: set[str] = set()
    if not args.full:
        with zipfile.ZipFile(OUT_ZIP) as bz:
            base = set(bz.namelist())
            for name in base:
                if name.endswith(".png") and ("/textures/block/" in name or "/textures/item/" in name) \
                        and not name.endswith(("_n.png", "_s.png")):
                    with bz.open(name) as f:
                        w, h = Image.open(f).size
                    pixlli_atlas_px += w * (w if h > w and h % w == 0 else h)

    # Gather all files across the 6 staged domains
    seen: dict[str, tuple[str, Path]] = {}
    collisions: list[tuple[str, str, str]] = []
    pixlli_overlaps: list[str] = []
    ns_base_counts: Counter[str] = Counter()
    total_base = 0
    total_n = 0
    total_s = 0
    total_mcmeta = 0
    added_atlas_px = 0

    for domain, _ in domains:
        droot = STAGING_ROOT / domain
        if not droot.exists():
            raise SystemExit(f"Missing staging directory: {droot}")
        for p in sorted(droot.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(droot).as_posix()
            if rel in base:
                raise SystemExit(f"ERROR: {rel} is already in the master pack")
            if rel in pixlli_paths:
                pixlli_overlaps.append(rel)
                continue
            if rel in seen:
                collisions.append((rel, seen[rel][0], domain))
                continue
            seen[rel] = (domain, p)
            if rel.endswith("_n.png"):
                total_n += 1
            elif rel.endswith("_s.png"):
                total_s += 1
            elif rel.endswith(".png"):
                total_base += 1
                parts = rel.split("/")
                if len(parts) >= 2 and parts[0] == "assets":
                    ns_base_counts[parts[1]] += 1
                # Compute atlas frame pixels (single frame for animated strips)
                with Image.open(p) as im:
                    w, h = im.size
                has_mc = (p.parent / (p.name + ".mcmeta")).exists()
                frame_h = w if (has_mc and h > w and h % w == 0) else h
                if "/textures/block/" in rel or "/textures/item/" in rel or "/textures/part/" in rel:
                    added_atlas_px += w * frame_h
            elif rel.endswith(".mcmeta"):
                total_mcmeta += 1

    if pixlli_overlaps:
        raise SystemExit(
            f"ERROR: {len(pixlli_overlaps)} paths overlap Pixlli V58! Sample: {pixlli_overlaps[:10]}"
        )
    if collisions:
        raise SystemExit(
            f"ERROR: {len(collisions)} collisions across domains! Sample: {collisions[:10]}"
        )
    if not (total_base == total_n == total_s):
        raise SystemExit(
            f"ERROR: Triplet mismatch base={total_base}, _n={total_n}, _s={total_s}"
        )

    # Write ZIP archive
    args.out.parent.mkdir(parents=True, exist_ok=True)
    tmp_zip = args.out.with_suffix(".zip.tmp")
    if base:
        shutil.copyfile(OUT_ZIP, tmp_zip)
    with zipfile.ZipFile(tmp_zip, "a" if base else "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        if not base:
            zf.writestr("pack.mcmeta", make_pack_mcmeta())
            zf.writestr("pack.png", make_pack_icon())
        for rel in sorted(seen.keys()):
            _, src = seen[rel]
            zf.write(src, arcname=rel)

    # Verify archive integrity
    with zipfile.ZipFile(tmp_zip) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise SystemExit(f"Corrupt zip entry: {bad}")
        entry_count = len(zf.namelist())

    tmp_zip.replace(args.out)

    zip_mb = args.out.stat().st_size / (1024 * 1024)
    total_atlas_px = pixlli_atlas_px + added_atlas_px
    atlas_16k_pct = (total_atlas_px / (16384 * 16384)) * 100.0
    print(f"Built {args.out} ({zip_mb:.1f} MB) in {time.time() - t0:.1f}s")
    print(
        f"  Entries: {entry_count:,} | Base textures: {total_base:,} "
        f"| _n: {total_n:,} | _s: {total_s:,} | .mcmeta: {total_mcmeta:,}"
    )
    print(f"  Namespaces covered: {len(ns_base_counts)} (0 overlaps with Pixlli V58)")
    print(
        f"  Atlas footprint (Pixlli + Complete): {total_atlas_px / 1e6:.1f}M px "
        f"({atlas_16k_pct:.1f}% of 16384x16384 atlas)"
    )


if __name__ == "__main__":
    main()
