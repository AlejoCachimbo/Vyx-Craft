"""Build a client-only LabPBR supplement for Paxi using procedural Pixlli materials.

Run with the installed pack's mods directory:
uv run --with pillow --with numpy --with scipy python scripts/pixlli/worldgen_materials.py /path/to/mods

Only read sprite names, sizes and frame layouts. The mods supply their own colors,
cutouts and animations. Static grain follows the same tile on every animation frame.
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import re
import struct
import sys
import tomllib
import zipfile
import zlib

import numpy as np
from PIL import Image

import pixlli_engine as engine

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "config/paxi/resourcepacks/Vyx-Craft-Worldgen-PBR.zip"
MODS = ("hybrid-aquatic", "regions-unexplored", "yungs-cave-biomes")
GEAR = re.compile(r"_(axe|pickaxe|spear|shovel|hoe|hook|helmet|leggings|suit|boots|chestplate|scarf|rod)$")


def material(path):
    if "/item/" in path:
        if "/armor/" in path or not GEAR.search(Path(path).stem):
            return None
        return "metal_iron" if "diving" in path or "hook" in path else "item_generic"
    for pattern, preset in (
        ("icicle|rare_ice|ice_sheet", "ice_packed"),
        ("crystal|prismarite|prismaglass|pearl", "crystal_gem"),
        ("sandstone|stone|chalk|marble|travertine|schist|argillite|bricks|vent|geyser", "stone"),
        ("sand|gravel|ash_block", "sand_gravel"),
        ("dirt|farmland|peat|silt|mud", "soil_dirt"),
        ("planks|door|crate|raft", "wood_planks"),
        ("stripped", "wood_stripped"),
        ("log|branch", "wood_log"),
        ("leaves|leaf_litter", "foliage_leaves"),
        # Wet growth (kelp, algae, coral, shellfish) is glossier than dry cutout plants.
        ("mushroom|shroom|sponge|coral|anemone|kelp|algae|lettuce|sargassum|delesseria|worm|clam|mussel|oyster", "mushroom_organic"),
        ("grass_block|grass_top", "grass_top"),
        ("buoy|depth_charge", "metal_iron"),
        ("brine_|slime|glowstick", "glass"),
    ):
        if re.search(pattern, Path(path).stem):
            return preset
    return "plant_cutout"


def maps(path, preset, width, height, meta, alpha=None):
    fw, fh, _ = engine._frame_layout(width, height, meta)
    rng = np.random.default_rng(zlib.crc32(path.encode()))
    params = engine.MATERIAL_PRESETS[preset]
    grain = engine._grain(params["grain"], rng, fh, fw, 1)
    dx, dy = engine._scharr(grain * params["grain_normal"], wrap=True)
    scale = 127 / np.sqrt(1 + dx * dx + dy * dy)
    normal = np.empty((fh, fw, 4), np.uint8)
    normal[..., 0] = np.rint(128 - scale * dx)
    normal[..., 1] = np.rint(128 - scale * dy)
    normal[..., 2] = 255 - np.maximum(0, -grain * params["ao"] * 0.5)
    # Avoid shifting the UVs of vegetation, multipart blocks and worn equipment.
    normal[..., 3] = 255
    spec = np.empty_like(normal)
    lo, hi = params["smooth"]
    spec[..., 0] = np.rint(lo + (hi - lo) * (0.5 + 0.5 * grain))
    spec[..., 1:] = (params["f0"], params["blue"], 255)
    if alpha is not None:
        # Match the engine: cutout texels carry no specular or normal detail,
        # so SSS/roughness cannot bleed in from discarded pixels at mip levels.
        cutout = alpha[:fh, :fw] < 255
        if cutout.any():
            spec[cutout] = (0, 0, 0, 255)
            normal[cutout] = (128, 128, 255, 255)
    for suffix, tile in (("_n", normal), ("_s", spec)):
        png = io.BytesIO()
        Image.fromarray(np.tile(tile, (height // fh, width // fw, 1))).save(png, format="PNG")
        yield path[:-4] + suffix + ".png", png.getvalue()


def build(mods):
    files = {"pack.mcmeta": json.dumps({"pack": {
        "pack_format": 34, "description": "Vyx-Craft | LabPBR for forests, reefs and caves"
    }}).encode()}
    for slug in MODS:
        manifest = tomllib.loads((ROOT / "mods" / (slug + ".pw.toml")).read_text())
        jar = mods / manifest["filename"]
        if hashlib.sha512(jar.read_bytes()).hexdigest() != manifest["download"]["hash"]:
            raise ValueError(f"Unexpected build of {slug}")
        with zipfile.ZipFile(jar) as source:
            paths = set(source.namelist())
            count = 0
            for path in sorted(paths):
                if not re.fullmatch(r"assets/[^/]+/textures/(block|item)/.+\.png", path):
                    continue
                preset = material(path)
                if not preset or path.endswith(("_n.png", "_s.png", "_glowmask.png")):
                    continue
                with source.open(path) as stream:
                    image = Image.open(stream)
                    image.load()
                    width, height = image.size
                    alpha = np.array(image.convert("RGBA"))[..., 3]
                mcmeta = path + ".mcmeta"
                meta = json.loads(source.read(mcmeta)) if mcmeta in paths else {}
                for name, data in maps(path, preset, width, height, meta, alpha):
                    if name not in paths:
                        files[name] = data
                        count += 1
                        # Iris reads each map's animation layout independently.
                        if "animation" in meta:
                            files[name + ".mcmeta"] = json.dumps({"animation": meta["animation"]}).encode()
            print(slug, count, "maps")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w") as pack:
        for name, data in sorted(files.items()):
            pack.writestr(zipfile.ZipInfo(name), data, compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
