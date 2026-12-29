"""Pixlli LabPBR 1.3 material rules for Corail Tombstone (``tombstone`` domain).

    /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_tombstone.py [--mods-dir DIR]
"""

from __future__ import annotations

import argparse
import os
import sys
import zipfile

try:
    from . import pixlli_engine as engine
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as engine

IRON, GOLD, SILVER = engine.IRON, engine.GOLD, engine.SILVER

NAMESPACES = ["tombstone"]
STAGED_MODS_DIR = "/tmp/vyx-tombstone"
PRISM_MODS_DIRS = [
    os.path.join(os.path.dirname(os.path.dirname(engine.MC_DIR)), "Vyx Craft", "minecraft", "mods"),
    engine.MODS_DIR,
]

_FLAT = dict(bevel=0.0, crevice=0.0, highlight=0.0, level=0.0, grain="none",
             grain_normal=0.0, grain_color=0.0, ao=0.0)


def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.0, white=256, q=0, floor=70, mx=200):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def _item_surface(preset, **over):
    """Apply a block material preset with clean flat-height item silhouette."""
    return S(preset, bevel=0.22, crevice=0.14, level=0.0, **over)


BLOCK_RULES = {
    "tombstone": S("deepslate", smooth=(45, 95), grain_normal=0.35),
    "white_tombstone": S("stone", smooth=(55, 110), grain_normal=0.28),
    "blue_tombstone": S("stone", smooth=(50, 105), grain_normal=0.30),
    "green_tombstone": S("stone", smooth=(50, 105), grain_normal=0.30),
    "carmin_tombstone": S("stone", smooth=(50, 105), grain_normal=0.30),
    "grave_plate": S("stone", smooth=(40, 88), grain_normal=0.32),
    "thornveil": S("plant_cutout"),
    "circle": S("emissive_lamp", smooth=(90, 155), emit=E(v=1, floor=115, mx=225), **_FLAT),
    "cape": S("fabric_wool"),
    "gift_lap": S("fabric_wool"),
    "pompon": S("fabric_wool"),
}

ITEM_RULES = {
    # Skip tint overlay mask
    "grave_dust_tint": None,
    # Gilded & metallic relics
    "ankh": S("item_ingot_metal", f0=GOLD, emit=E(v=215, s=0.35, white=256, floor=55, mx=155)),
    "gold_heart": S("item_ingot_metal", f0=GOLD),
    "treasure": S("item_ingot_metal", f0=GOLD),
    "grave_key": S("item_tool_metal", f0=IRON),
    # Glowing soul & familiar receptacles
    "soul_receptacle": S("item_magic_glow", emit=E(v=165, s=0.30, white=250, floor=85, mx=225)),
    "familiar_receptacle": S("item_magic_glow", emit=E(v=165, s=0.30, white=250, floor=75, mx=205)),
    # Bone & necromancy
    "bone_needle": _item_surface("bone_fossil"),
    "bone_needle_filled": _item_surface("bone_fossil", emit=E(v=160, s=0.45, white=256, floor=65, mx=175)),
    "bone_scepter": _item_surface("bone_fossil", emit=E(v=185, s=0.40, white=256, floor=60, mx=170)),
    "skull": _item_surface("bone_fossil"),
    "undead_mount": _item_surface("bone_fossil"),
    "essence_of_undeath": S("item_magic_glow", emit=E(v=145, s=0.35, white=250, floor=90, mx=230)),
    "revive": S("item_magic_glow", emit=E(v=150, s=0.30, white=250, floor=80, mx=215)),
    "exorcism": S("item_magic_glow", emit=E(v=155, s=0.30, white=250, floor=80, mx=215)),
    "pray_of_protection": S("item_magic_glow", emit=E(v=160, s=0.30, white=250, floor=75, mx=205)),
    "rune": S("item_magic_glow", emit=E(v=150, s=0.25, white=250, floor=85, mx=220)),
    "rune_border": S("item_magic_glow", emit=E(v=150, s=0.25, white=250, floor=85, mx=220)),
    "magic_stone": S("item_gem", emit=E(v=175, s=0.35, white=256, floor=65, mx=190)),
    # Carved stone tablets & grave plates
    "tablet": _item_surface("deepslate"),
    "lost_tablet": _item_surface("deepslate", emit=E(v=175, s=0.35, white=256, floor=60, mx=175)),
    "grave_plate": _item_surface("stone"),
    "grave_inscription": _item_surface("stone"),
    "exploration": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "village": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "home": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "recall": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "assistance": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "cupidity": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    "guard": _item_surface("deepslate", emit=E(v=170, s=0.35, white=256, floor=60, mx=175)),
    # Scrolls, books & parchment
    "scroll": S("item_fabric"),
    "ancient": S("item_fabric"),
    "ancient_magic_scroll": S("item_fabric", emit=E(v=185, s=0.35, white=256, floor=60, mx=165)),
    "enchanted_magic_scroll": S("item_magic_glow", emit=E(v=165, s=0.30, white=256, floor=75, mx=205)),
    "book_part1": S("item_armor_leather"),
    "book_part2": S("item_fabric"),
    "black_note": S("item_fabric"),
    "knowledge": S("item_magic_glow", emit=E(v=170, s=0.30, white=256, floor=70, mx=195)),
    "combination": S("item_magic_glow", emit=E(v=170, s=0.30, white=256, floor=70, mx=195)),
    # Arcane scroll effect sigils
    "aquatic_life": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "feather_fall": S("item_magic_glow", emit=E(v=150, s=0.25, white=256, floor=70, mx=195)),
    "frost_resistance": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "lightning_resistance": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=80, mx=215)),
    "mercy": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "preservation": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "projectile_reflection": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "purification": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "reach": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=75, mx=205)),
    "true_sight": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=80, mx=215)),
    "unstable_intangibility": S("item_magic_glow", emit=E(v=150, s=0.30, white=256, floor=80, mx=215)),
    # Dusts, bags, wood & consumables
    "grave_dust": _item_surface("sand_gravel"),
    "bag_of_seeds": S("item_fabric"),
    "voodoo_poppet": S("item_fabric"),
    "wing": S("item_fabric"),
    "ritual_flute": S("item_wood"),
    "lollipop_bottom": S("item_wood"),
    "lollipop_top": S("item_potion"),
}


def classify(namespace, rel_path, img):
    if namespace != "tombstone":
        return None
    kind, _, rest = rel_path.partition("/")
    name = rest[:-4] if rest.endswith(".png") else rest
    if kind == "block":
        return BLOCK_RULES.get(name, S("stone"))
    if kind == "item":
        if name in ITEM_RULES:
            return ITEM_RULES[name]
        return S("item_magic_glow")
    return None


def _pick_mods_dir(explicit=None):
    if explicit:
        return explicit
    for cand in PRISM_MODS_DIRS + [STAGED_MODS_DIR]:
        if os.path.isdir(cand):
            for fn in os.listdir(cand):
                if fn.startswith("tombstone-") and fn.endswith(".jar"):
                    return cand
    return STAGED_MODS_DIR


def run(output_dir="/tmp/vyx-pixlli-staging/tombstone", mods_dir=None, max_workers=2):
    mods = _pick_mods_dir(mods_dir)
    previous = engine.MODS_DIR
    engine.MODS_DIR = mods
    try:
        return engine.process_domain(
            "tombstone",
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
    ap.add_argument("--output-dir", default="/tmp/vyx-pixlli-staging/tombstone")
    args = ap.parse_args()
    stats = run(output_dir=args.output_dir, mods_dir=args.mods_dir)
    print("Tombstone PBR build stats:", stats)
