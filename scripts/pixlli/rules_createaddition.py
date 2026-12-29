"""Pixlli LabPBR 1.3 material rules for Create Crafts & Additions (``createaddition`` domain)."""

from __future__ import annotations

import argparse
import os
import sys

try:
    from . import pixlli_engine as engine
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as engine

IRON, GOLD, COPPER, ALUMINUM = engine.IRON, engine.GOLD, engine.COPPER, engine.ALUMINUM

NAMESPACES = ["createaddition"]
STAGED_MODS_DIR = "/tmp/vyx-createaddition"
PRISM_MODS_DIRS = [
    os.path.join(os.path.dirname(os.path.dirname(engine.MC_DIR)), "Vyx Craft", "minecraft", "mods"),
    engine.MODS_DIR,
]


def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def classify(namespace, rel_path, img):
    if namespace != "createaddition":
        return None
    kind, _, rest = rel_path.partition("/")
    name = rest[:-4] if rest.endswith(".png") else rest
    low = name.lower()

    if kind == "block":
        if any(k in low for k in ("tesla", "connector", "capacitor", "glow", "light", "display")):
            return S("machine_tech_glow")
        if any(k in low for k in ("brass", "electrum", "gold")):
            return S("machine_brass")
        if any(k in low for k in ("copper", "coil", "spool")):
            return S("metal_copper")
        if any(k in low for k in ("cake", "chocolate", "honey")):
            return S("soil_dirt")
        if any(k in low for k in ("biomass", "bioethanol", "seed_oil")):
            return S("fluid_water")
        return S("machine_metal")

    if kind == "item":
        if any(k in low for k in ("cake", "chocolate", "honey", "biomass", "straw")):
            return S("item_food")
        if any(k in low for k in ("bucket", "bottle")):
            return S("item_potion")
        if any(k in low for k in ("copper", "spool")):
            return S("item_ingot_metal", f0=COPPER)
        if any(k in low for k in ("gold", "electrum", "brass")):
            return S("item_ingot_metal", f0=GOLD)
        if any(k in low for k in ("zinc", "aluminum")):
            return S("item_ingot_metal", f0=ALUMINUM)
        if any(k in low for k in ("capacitor", "tesla", "festive", "spark")):
            return S("item_magic_glow")
        if any(k in low for k in ("iron", "steel", "rod", "wire", "sheet", "ingot", "nugget", "diamond_grit")):
            return S("item_ingot_metal", f0=IRON)
        return S("item_tool_metal", f0=IRON)
    return None


def _pick_mods_dir(explicit=None):
    if explicit:
        return explicit
    for cand in PRISM_MODS_DIRS + [STAGED_MODS_DIR]:
        if os.path.isdir(cand):
            for fn in os.listdir(cand):
                if fn.startswith("createaddition-") and fn.endswith(".jar"):
                    return cand
    return STAGED_MODS_DIR


def run(output_dir="/tmp/vyx-pixlli-staging/createaddition", mods_dir=None, max_workers=2):
    mods = _pick_mods_dir(mods_dir)
    previous = engine.MODS_DIR
    engine.MODS_DIR = mods
    try:
        return engine.process_domain(
            "createaddition",
            NAMESPACES,
            output_dir,
            classifier=classify,
            max_workers=max_workers,
        )
    finally:
        engine.MODS_DIR = previous


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mods-dir", default=None)
    ap.add_argument("--output-dir", default="/tmp/vyx-pixlli-staging/createaddition")
    args = ap.parse_args()
    stats = run(output_dir=args.output_dir, mods_dir=args.mods_dir)
    print("CreateAddition PBR build stats:", stats)
