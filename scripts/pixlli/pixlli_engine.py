"""Pixlli-style LabPBR 1.3 texture generator for the Vyx-Craft modpack.

Look (modelled on Pixlli V58 128x): the original pixel art is kept, colour-similar
neighbouring pixels merge into tiles, each tile gets an inset bevel with a thin dark
crevice, and a material-specific procedural grain sits on top.

Output encoding (LabPBR 1.3, https://shaderlabs.org/wiki/LabPBR_Material_Standard):
    _n  R,G = normal XY, DirectX convention (Y-, green points down the image)
        B   = ambient occlusion (255 = none)
        A   = POM height (255 = no depth)
    _s  R   = perceptual smoothness
        G   = F0 (0 = dielectric here) or hardcoded metal id (230..237)
        B   = porosity 0..64, or subsurface scattering 65..255
        A   = emission 1..254, 255 = not emissive

Classifier contract (see ``process_domain``):
    classifier(namespace, rel_path, kind) -> str | dict | None
    ``rel_path`` is relative to ``textures/`` ("block/andesite_casing.png"),
    ``kind`` is "block" or "item". ``None`` skips the texture. A str is a preset
    name (or "auto"). A dict is {"preset": name, <param overrides>}; extra keys
    "target_res" (per-texture resolution) and "force" (process an overlay).
"""

from __future__ import annotations

import collections
import io
import json
import math
import multiprocessing
import os
import re
import time
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

# --------------------------------------------------------------------------- paths

MC_DIR = "/mnt/c/Users/alejo/AppData/Roaming/PrismLauncher/instances/Vyx Craft/minecraft"
MODS_DIR = os.environ.get("VYX_MODS_DIR") or os.path.join(MC_DIR, "mods")
NESTED_DIR = os.path.expanduser("~/.cache/vyx-pixlli/nested")  # jars shipped inside other jars
PIXLLI_ZIP = os.path.join(MC_DIR, "resourcepacks", "Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip")
VANILLA_JAR = "/mnt/c/Users/alejo/AppData/Roaming/PrismLauncher/libraries/com/mojang/minecraft/1.21.1/minecraft-1.21.1-client.jar"
VYX_ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kubejs", "assets", "vyx")

MAX_ATLAS_DIM = 2048
HIRES_NAMESPACES = ("minecraft", "vyx")  # default target 128, everything else 64
NORMAL_Y_DOWN = True  # LabPBR / Pixlli use DirectX normals. False would emit OpenGL.

NORMAL_GAIN = 0.58  # calibrated against real Pixlli V58 stone/cobble/deepslate/iron_block _n stddevs

# LabPBR 1.3 hardcoded metal ids
IRON, GOLD, ALUMINUM, CHROME, COPPER, LEAD, PLATINUM, SILVER = range(230, 238)

# ----------------------------------------------------------------------- presets

_BASE = dict(
    merge=9.0,  # colour distance below which neighbouring pixels share a tile
    bevel=0.46,  # normal slope of the tile bevel (uniform Pixlli V58 relief)
    bevel_width=0.30,  # fraction of a native pixel
    corner=0.24,  # rounded corner radius, fraction of a native pixel
    level=0.20,  # tile height step (native pixels) driven by tile luminance
    invert=False,  # True: brighter tiles sit lower (mortar)
    mortar=False,  # recess pale desaturated lines in saturated masonry
    seams=False,  # recess the dark horizontal gap rows between planks
    crevice=0.16,  # albedo darkening at tile edges
    highlight=0.040,  # top/left light, bottom/right shade inside each tile
    ao=44.0,
    pom=28.0,
    pom_crevice=12.0,
    pom_flat=False,
    grain="mineral",
    grain_normal=0.28,
    grain_color=0.085,
    facet=0.0,  # slope of crystal facets
    smooth=(48.0, 130.0),
    f0=0,
    metal_mask="all",  # all | neutral | brass | rust
    blue=0,  # porosity (0..64) or SSS (65..255)
    emit=None,  # dict(v, s, white, q, floor, max)
    segment=None,  # "ore" | "handle"
    sub=None,  # preset used inside the segment mask
    pixlli_host=None,  # real Pixlli V58 host rock key for ores: stone|deepslate|netherrack|endstone|blackstone
)


def _p(**kw):
    d = dict(_BASE)
    d.update(kw)
    return d


def _metal(f0, smooth=(120.0, 178.0), **kw):
    base = dict(merge=5.0, bevel=0.56, crevice=0.15, highlight=0.065, grain="brushed",
                grain_normal=0.13, grain_color=0.045, smooth=smooth, f0=f0, level=0.15,
                pom=20.0, pom_crevice=14.0, ao=50.0)
    base.update(kw)
    return _p(**base)


def _emit(v=150, s=0.0, white=236, q=50, floor=70, mx=230):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def _item(**kw):
    base = dict(pom_flat=True, merge=10.0, crevice=0.15, highlight=0.055, bevel=0.48, ao=40.0)
    base.update(kw)
    return _p(**base)


MATERIAL_PRESETS = {
    # rock (calibrated directly against Pixlli V58 128x stone / deepslate / cobble / bricks)
    "stone": _p(blue=0, smooth=(45, 130), bevel=0.40, grain_normal=0.26, grain_color=0.075, crevice=0.14, ao=34, pom=24, pom_crevice=10),
    "deepslate": _p(blue=0, smooth=(45, 128), bevel=0.48, grain_normal=0.30, grain_color=0.09, crevice=0.17, ao=48, pom=30, pom_crevice=12, merge=8),
    "cobble": _p(blue=0, bevel=0.52, level=0.28, pom=34, pom_crevice=10, ao=52, crevice=0.17, smooth=(50, 145)),
    "brick": _p(blue=0, bevel=0.50, level=0.28, mortar=True, merge=20, pom=34, ao=52, crevice=0.17, smooth=(22, 102)),
    "terracotta": _p(blue=0, grain="fine", grain_color=0.05, grain_normal=0.22, crevice=0.13, smooth=(45, 100), merge=7),
    "obsidian": _p(blue=0, smooth=(75, 150), facet=0.28, grain_color=0.09, merge=7, crevice=0.18),
    "netherrack": _p(blue=0, grain="cells", grain_normal=0.50, grain_color=0.085, bevel=0.56, smooth=(40, 110)),
    "endstone": _p(blue=0, grain="cells", grain_normal=0.38, grain_color=0.06, smooth=(52, 118)),
    # wood (calibrated against Pixlli V58 oak_planks & oak_log)
    "wood_planks": _p(seams=True, merge=27, grain="wood_h", grain_normal=0.28, grain_color=0.10, bevel=0.58, level=0.34,
                      crevice=0.17, pom=34, ao=56, blue=0, smooth=(66, 146), corner=0.10),
    "wood_log": _p(merge=6, grain="wood_v", grain_normal=0.48, grain_color=0.11, bevel=0.55, level=0.36,
                   pom=36, ao=56, blue=0, smooth=(22, 76), corner=0.12, crevice=0.17),
    "wood_stripped": _p(merge=22, grain="wood_v", grain_normal=0.20, grain_color=0.085, bevel=0.42, level=0.20,
                        pom=24, ao=42, blue=0, smooth=(72, 138), corner=0.10),
    # metals (calibrated against Pixlli V58 iron_block / gold_block / copper_block)
    "metal_iron": _metal(IRON, (96, 138)),
    "metal_gold": _metal(GOLD, (118, 158), grain_color=0.04),
    "metal_copper": _metal(COPPER, (76, 166)),
    "metal_brass": _metal(GOLD, (112, 168)),
    "metal_silver": _metal(SILVER, (125, 175)),
    "metal_chrome": _metal(CHROME, (148, 185), grain_normal=0.08, grain_color=0.035),
    "metal_dark": _metal(IRON, (98, 148), grain_color=0.07),
    "metal_rusted": _metal(IRON, (95, 145), metal_mask="rust", grain="mineral", grain_normal=0.42,
                           grain_color=0.09, blue=0),
    # ores (host rock + segmented vein; vanilla hosts composite directly onto real Pixlli V58 rock)
    "ore_gem": _p(blue=0, smooth=(45, 130), segment="ore", sub="_vein_gem"),
    "ore_metal": _p(blue=0, smooth=(45, 130), segment="ore", sub="_vein_metal"),
    "_vein_gem": _p(grain="fine", grain_normal=0.07, grain_color=0.04, facet=0.22, bevel=0.38, highlight=0.075,
                    crevice=0.13, smooth=(155, 212), blue=0, pom=12, level=0.18, ao=32),
    "_vein_metal": _metal(IRON, (105, 162), facet=0.16, highlight=0.07, crevice=0.13, pom=12, level=0.18,
                          bevel=0.38, ao=34),
    # crystal / glass
    "crystal_gem": _p(merge=12, facet=0.48, grain="fine", grain_normal=0.06, grain_color=0.04, highlight=0.085,
                      crevice=0.15, smooth=(165, 225), blue=215),
    "ice_packed": _p(merge=12, facet=0.28, grain_normal=0.15, grain_color=0.045, crevice=0.10, ao=30, pom=18,
                     smooth=(185, 235), blue=205),
    "glass": _p(merge=10, facet=0.0, grain="none", grain_normal=0.0, grain_color=0.0, bevel=0.30, crevice=0.06,
                highlight=0.05, ao=14, pom_flat=True, level=0.05, smooth=(218, 247)),
    "stained_glass": _p(merge=10, grain="fine", grain_normal=0.04, grain_color=0.02, bevel=0.30, crevice=0.07,
                        highlight=0.05, ao=14, pom_flat=True, level=0.05, smooth=(215, 245), blue=200),
    # ground / plants (calibrated against Pixlli V58 dirt / oak_leaves)
    "soil_dirt": _p(grain="cells", grain_normal=0.55, grain_color=0.09, merge=10, bevel=0.46, crevice=0.15,
                    ao=48, pom=28, blue=0, smooth=(20, 105)),
    "sand_gravel": _p(grain="fine", grain_normal=0.52, grain_color=0.085, merge=8, bevel=0.38, crevice=0.11,
                      level=0.28, ao=38, pom=22, blue=0, smooth=(35, 105)),
    "grass_top": _p(grain="organic", grain_normal=0.52, grain_color=0.09, merge=9, bevel=0.42, crevice=0.13,
                    blue=90, smooth=(35, 95)),
    "snow": _p(grain="fine", grain_normal=0.28, grain_color=0.025, crevice=0.05, highlight=0.025, bevel=0.28,
               ao=24, pom=14, blue=100, smooth=(90, 135), merge=14),
    "foliage_leaves": _p(grain="organic", grain_normal=0.40, grain_color=0.08, merge=12, bevel=0.44, crevice=0.14,
                         ao=36, pom_flat=True, blue=153, smooth=(18, 96)),
    "plant_cutout": _p(grain="organic", grain_normal=0.24, grain_color=0.055, merge=14, bevel=0.32, crevice=0.10,
                       ao=28, pom_flat=True, blue=153, smooth=(18, 96)),
    "mushroom_organic": _p(grain="organic", grain_normal=0.36, grain_color=0.07, merge=14, bevel=0.42,
                           crevice=0.13, blue=80, smooth=(55, 118)),
    # organic
    "fabric_wool": _p(grain="woven", grain_normal=0.48, grain_color=0.065, merge=11, bevel=0.38, crevice=0.12,
                      highlight=0.025, ao=38, pom=22, blue=0, smooth=(45, 82)),
    "leather_hide": _p(grain="cells", grain_normal=0.32, grain_color=0.07, merge=14, bevel=0.42, crevice=0.13,
                       blue=0, smooth=(62, 122)),
    "bone_fossil": _p(grain="mineral", grain_normal=0.28, grain_color=0.06, merge=12, blue=0, smooth=(70, 135)),
    "sculk_organic": _p(grain="organic", grain_normal=0.45, grain_color=0.085, merge=9, blue=0, smooth=(75, 150),
                        emit=_emit(v=120, s=0.55, white=245, q=80, floor=45, mx=180)),
    "slime_gel": _p(grain="organic", grain_normal=0.20, grain_color=0.035, merge=14, bevel=0.55, crevice=0.09,
                    ao=28, pom=18, blue=225, smooth=(185, 235)),
    # machines / magic / light
    "machine_metal": _metal(IRON, (96, 158), metal_mask="neutral", merge=9, bevel=0.56, level=0.24, pom=28),
    "machine_brass": _metal(GOLD, (112, 170), metal_mask="brass", merge=9, bevel=0.56, level=0.24, pom=28),
    "machine_tech_glow": _metal(IRON, (98, 162), metal_mask="neutral", merge=9, bevel=0.54, level=0.22,
                                emit=_emit(v=165, s=0.45, white=238, q=60, floor=80, mx=220)),
    "magic_stone_glow": _p(blue=0, smooth=(58, 140), emit=_emit(v=130, s=0.42, white=232, q=68, floor=75, mx=220)),
    "emissive_lamp": _p(merge=10, bevel=0.45, grain_normal=0.20, grain_color=0.05, smooth=(90, 160),
                        emit=_emit(v=150, s=0.0, white=225, q=42, floor=90, mx=245)),
    "emissive_crystal": _p(merge=12, facet=0.45, grain="fine", grain_normal=0.06, grain_color=0.035,
                           highlight=0.085, smooth=(170, 235), blue=225,
                           emit=_emit(v=130, s=0.25, white=220, q=45, floor=55, mx=200)),
    "emissive_fire": _p(grain="organic", grain_normal=0.20, grain_color=0.04, crevice=0.05, bevel=0.25, ao=12,
                        pom_flat=True, smooth=(50, 90), emit=_emit(v=150, s=0.25, white=220, q=20, floor=110, mx=250)),
    "fluid_lava": _p(grain="organic", grain_normal=0.45, grain_color=0.05, merge=20, bevel=0.25, crevice=0.05,
                     highlight=0.02, ao=10, pom_flat=True, smooth=(70, 120),
                     emit=_emit(v=0, s=0.0, white=256, q=0, floor=120, mx=250)),
    "fluid_water": _p(grain="organic", grain_normal=0.35, grain_color=0.02, merge=40, bevel=0.0, crevice=0.0,
                      highlight=0.0, ao=0, level=0.10, corner=0.0, pom_flat=True, smooth=(225, 245), blue=0),
    # items
    "item_sword_metal": _item(grain="brushed", grain_normal=0.15, grain_color=0.06, smooth=(140, 195), f0=IRON,
                              segment="handle", sub="item_wood"),
    "item_sword_gem": _item(grain="fine", grain_normal=0.05, grain_color=0.04, facet=0.50, smooth=(175, 235),
                            blue=205, segment="handle", sub="item_wood"),
    "item_tool_metal": _item(grain="brushed", grain_normal=0.18, grain_color=0.06, smooth=(130, 190), f0=IRON,
                             segment="handle", sub="item_wood"),
    "item_tool_wood": _item(grain="wood_h", grain_normal=0.30, grain_color=0.10, smooth=(65, 140)),
    "item_armor_metal": _item(grain="brushed", grain_normal=0.15, grain_color=0.05, smooth=(130, 190), f0=IRON),
    "item_armor_leather": _item(grain="cells", grain_normal=0.30, grain_color=0.07, smooth=(65, 130), blue=18),
    "item_ingot_metal": _item(grain="brushed", grain_normal=0.14, grain_color=0.05, smooth=(135, 195), f0=IRON),
    "item_gem": _item(facet=0.55, grain="fine", grain_normal=0.05, grain_color=0.035, highlight=0.09,
                      smooth=(180, 235), blue=215),
    "item_magic_glow": _item(grain="fine", grain_normal=0.12, grain_color=0.05, smooth=(90, 180),
                             emit=_emit(v=150, s=0.45, white=236, q=62, floor=60, mx=200)),
    "item_wood": _item(grain="wood_h", grain_normal=0.30, grain_color=0.10, smooth=(65, 135), blue=8),
    "item_food": _item(grain="organic", grain_normal=0.25, grain_color=0.07, smooth=(65, 140), blue=80, crevice=0.11),
    "item_fabric": _item(grain="woven", grain_normal=0.40, grain_color=0.06, smooth=(50, 90), blue=50),
    "item_potion": _item(grain="fine", grain_normal=0.04, grain_color=0.025, smooth=(175, 232), blue=140, crevice=0.09),
    "item_generic": _item(grain="mineral", grain_normal=0.20, grain_color=0.06, smooth=(75, 150)),
}

# --------------------------------------------------------------------- classifier

_F0_WORDS = (
    (("netherite", "tungsten", "adamantite", "adamantine", "osmium", "darksteel"), IRON),
    (("gold", "golden", "electrum", "brass", "pyrite"), GOLD),
    (("copper", "bronze", "cuprite", "orichalcum"), COPPER),
    (("silver",), SILVER),
    (("aluminum", "aluminium", "tin", "zinc", "nickel"), ALUMINUM),
    (("chrome", "titanium"), CHROME),
    (("lead",), LEAD),
    (("platinum", "mithril", "iridium"), PLATINUM),
    (("iron", "steel", "starmetal", "manasteel"), IRON),
)
_F0_PRESET = {IRON: "metal_iron", GOLD: "metal_gold", COPPER: "metal_copper", SILVER: "metal_silver",
              ALUMINUM: "metal_silver", CHROME: "metal_chrome", LEAD: "metal_dark", PLATINUM: "metal_chrome"}

_GEMS = {"diamond", "emerald", "crystal", "amethyst", "ruby", "sapphire", "topaz", "quartz", "gem", "prismarine",
         "lapis", "jade", "opal", "peridot", "garnet", "amber", "onyx", "crystals", "shard", "tanzanite", "glacite"}
_SWORDS = {"sword", "katana", "claymore", "rapier", "sai", "spear", "glaive", "warglaive", "cutlass", "chakram",
           "greatsword", "longsword", "shortsword", "broadsword", "dagger", "blade", "scythe", "halberd", "lance",
           "twinblade", "claw", "machete", "saber", "sabre", "cleaver", "nunchaku"}
_TOOLS = {"pickaxe", "axe", "shovel", "hoe", "hammer", "mace", "paxel", "shears", "wrench", "drill", "saw",
          "sickle", "knife", "flail", "trident", "greataxe", "greathammer", "warhammer", "excavator", "mattock",
          "crowbar", "chisel", "battleaxe", "javelin", "tomahawk"}
_ARMOR = {"helmet", "chestplate", "leggings", "boots", "armor", "armour", "cap", "tunic", "pants", "greaves",
          "gauntlet", "gauntlets", "shield", "horse"}
_TECH_NS = {"ae2", "powah", "oritech", "draconicevolution", "stellaris", "computercraft", "pipez", "mekanism"}
_DYES = {"white", "orange", "magenta", "yellow", "lime", "pink", "gray", "grey", "cyan", "purple", "blue", "brown",
         "green", "red", "black", "tinted", "stained"}


def _tokens(rel_path):
    stem = rel_path.rsplit(".", 1)[0]
    parts = stem.split("/")[1:] or stem.split("/")
    name = parts[-1].lower()
    toks = {t for t in re.split(r"[_\-\.\d]+", name) if t}
    dirs = {t for d in parts[:-1] for t in re.split(r"[_\-\.\d]+", d.lower()) if t}
    return name, toks, dirs


def _f0_from(toks):
    for words, f0 in _F0_WORDS:
        if toks & set(words):
            return f0
    return None


def _classify_item(ns, name, t, dirs):
    f0 = _f0_from(t)
    gem = bool(t & _GEMS)
    wooden = bool(t & {"wooden", "wood"})

    if "trial" in t and "key" in t:
        f0 = COPPER

    def metal(preset):
        return {"preset": preset, "f0": f0} if f0 else preset

    if t & {"potion", "bottle", "vial", "flask", "tincture", "elixir"}:
        return "item_potion"
    if t & _SWORDS:
        if wooden:
            return "item_tool_wood"
        if "stone" in t:
            return {"preset": "item_tool_metal", "f0": 0, "smooth": (60, 125), "grain": "mineral"}
        return "item_sword_gem" if gem and not f0 else metal("item_sword_metal")
    if t & _TOOLS:
        if wooden:
            return "item_tool_wood"
        if "stone" in t:
            return {"preset": "item_tool_metal", "f0": 0, "smooth": (60, 125), "grain": "mineral"}
        return "item_sword_gem" if gem and not f0 else metal("item_tool_metal")
    if t & {"bow", "crossbow", "stick", "boat", "raft", "sign", "planks", "log", "sapling", "bowl"} or (wooden and not f0):
        return "item_wood"
    if t & _ARMOR:
        if t & {"leather", "hide", "fur", "hunter", "scale", "scales"}:
            return "item_armor_leather"
        if t & {"robe", "hood", "cloth", "wizard", "mage", "silk", "wool"}:
            return "item_fabric"
        return "item_gem" if gem and not f0 else metal("item_armor_metal")
    if t & {"staff", "wand", "rune", "orb", "essence", "soul", "spirit", "catalyst", "sigil", "focus",
            "star", "core", "ember", "mana", "arcane", "enchanted"}:
        return "item_magic_glow"
    if "raw" in t and f0:
        return {"preset": "item_ingot_metal", "f0": f0, "smooth": (100, 160), "grain": "mineral"}
    if t & {"ingot", "nugget", "plate", "sheet", "gear", "cog", "rod", "wire", "coil", "bolt", "screw",
            "mechanism", "key", "bucket", "ring", "amulet", "necklace", "crown", "coin", "chain", "compass",
            "clock", "upgrade", "component", "part"}:
        if t & {"blaze", "breeze"}:
            return "item_magic_glow"
        return "item_gem" if gem and not f0 else metal("item_ingot_metal")
    if gem or t & {"pearl", "pearls"}:
        return "item_gem"
    if t & {"leather", "hide", "fur", "pelt", "scale", "membrane", "saddle"}:
        return "item_armor_leather"
    if t & {"wool", "cloth", "silk", "string", "fabric", "carpet", "banner", "robe", "hat", "feather"}:
        return "item_fabric"
    if t & {"apple", "bread", "meat", "beef", "porkchop", "pork", "chicken", "mutton", "rabbit", "fish", "cod",
            "salmon", "stew", "soup", "pie", "cake", "cookie", "berries", "berry", "carrot", "potato", "melon",
            "seed", "seeds", "cooked", "raw", "fruit", "salad", "sandwich", "roll", "rice", "tomato", "onion",
            "cabbage", "wheat", "sugar", "egg", "pumpkin", "mushroom", "flesh", "juice", "slice", "leaf"}:
        return "item_food"
    if f0:
        return metal("item_ingot_metal")
    return None


def _classify_block(ns, name, t, dirs):
    f0 = _f0_from(t)
    gem = bool(t & _GEMS)
    lit = bool(t & {"on", "lit", "active", "powered", "glow", "glowing", "emissive", "lights", "energized", "charged"})

    if t & {"lava", "magma", "molten"}:
        return "fluid_lava"
    if t & {"water"} and t & {"still", "flow", "flowing", "overlay"}:
        return "fluid_water"
    if "fluid" in dirs or "fluids" in dirs or ({"still", "flow", "flowing"} & t and not t & {"ice"}):
        return "fluid_water"
    if t & {"fire", "flame", "flames", "torch", "campfire"} or (t & {"candle", "candles"} and lit) or (t & {"furnace", "smoker"} and lit):
        return "emissive_fire" if not (t & {"log"}) or lit else "wood_log"
    if "glowstone" in name or "shroomlight" in name or "froglight" in name or t & {"lamp", "lantern", "beacon"} or (
            "light" in t and not (t & {"blue", "gray", "grey"})):
        return "emissive_lamp"
    if t & {"glass", "pane"}:
        return "stained_glass" if t & _DYES else "glass"
    if "ore" in t or "ores" in dirs:
        host = "deepslate" if "deepslate" in name else "netherrack" if "nether" in name else \
            "endstone" if ("end" in t or "endstone" in name) else None
        metal = f0 or (IRON if t & {"uraninite", "uranium", "debris", "ancient"} else None)
        spec = {"preset": "ore_metal", "f0": metal} if metal else {"preset": "ore_gem"}
        if host:
            spec["host"] = host
        return spec
    if t & {"leaves", "foliage", "needles", "leaf"}:
        return "foliage_leaves"
    if t & {"planks", "plank", "parquet"}:
        return "wood_planks"
    if t & {"mushroom", "fungus", "shroom", "cap", "mycelium"} or "shroom" in name:
        return "mushroom_organic" if "mycelium" not in t else "soil_dirt"
    if t & {"sapling", "flower", "plant", "fern", "vine", "vines", "roots", "root", "sprout", "sprouts", "crop",
            "crops", "stage", "kelp", "seagrass", "coral", "bush", "tendril", "petals", "weed", "lily", "reeds",
            "cattail", "seedling", "bamboo"} and "dirt" not in t:
        return "plant_cutout"
    if "stripped" in t:
        return "wood_stripped"
    if t & {"log", "bark", "stem", "hyphae", "trunk"} or (t & {"wood"} and not t & {"block"}):
        return "wood_log"
    if t & {"wool", "carpet", "cloth", "banner", "bed", "curtain", "canvas", "tapestry", "cushion", "sail"}:
        return "fabric_wool"
    if t & {"leather", "hide", "fur", "pelt"}:
        return "leather_hide"
    if t & {"bone", "skull", "fossil", "rib", "ribs", "ivory"}:
        return "bone_fossil"
    if "sculk" in t:
        return "sculk_organic"
    if t & {"slime", "gel", "honey", "jelly", "ooze"}:
        return "slime_gel"
    if t & {"rune", "runes", "glyph", "arcane", "enchanting", "enchanted", "altar", "portal", "ritual", "mana",
            "source", "sigil", "soul", "spirit"}:
        return "magic_stone_glow"
    if "starcore" in name or t & {"blazing"}:
        return "emissive_crystal"
    if t & {"cluster", "bud", "crystal", "crystals"} or (gem and not t & {"brick", "bricks", "tile", "tiles"}):
        if lit or t & {"energized", "nitro", "niotic", "spirited", "blazing"}:
            return "emissive_crystal"
        return "crystal_gem"
    if t & {"ice", "frost", "frozen", "icy"}:
        return "ice_packed"
    if t & {"snow", "snowy"} and not t & {"grass"}:
        return "snow"

    tech = ns in _TECH_NS or bool(t & {"machine", "controller", "generator", "reactor", "energy", "cell", "solar",
                                       "battery", "capacitor", "core", "terminal", "monitor", "computer",
                                       "conduit", "transmitter", "thermo", "panel"})
    if lit:
        return "machine_tech_glow" if tech or ns == "create" else "magic_stone_glow"
    if t & {"rust", "rusted", "rusty", "weathered", "oxidized", "corroded"}:
        return "metal_rusted"
    if "brass" in t:
        return "metal_brass" if "block" in t else "machine_brass"
    if t & {"casing", "gear", "cog", "cogwheel", "shaft", "pipe", "tank", "press", "crusher", "millstone", "pump",
            "belt", "funnel", "tunnel", "chute", "depot", "bearing", "piston", "motor", "engine", "anvil",
            "cauldron", "hopper", "rail", "rails", "bars", "chain", "grate", "valve", "frame", "machine", "vault"}:
        return "machine_metal"
    # Being in a tech mod is not enough to glow: that needs a lit state or a powered part.
    if t & {"controller", "reactor", "energy", "terminal", "monitor", "core", "conduit", "capacitor", "battery",
            "transmitter", "solar"}:
        return "machine_tech_glow"
    if "belt" in dirs:
        return "leather_hide"
    if "window" in t:
        return "stained_glass" if t & _DYES else "glass"
    if tech:
        return "machine_metal"
    if f0:
        if t & {"door", "trapdoor", "block", "plated", "plate", "sheet", "bars", "cut", "tiles", "pillar"} or len(t) <= 2:
            return {"preset": "metal_dark" if "netherite" in t else _F0_PRESET[f0], "f0": f0}
        return "machine_metal"
    if "obsidian" in name:
        return "obsidian"
    if "netherrack" in name or "nylium" in t and "top" not in t:
        return "netherrack"
    if ("end" in t and "stone" in t) or "endstone" in name or "end_stone" in name:
        return "brick" if t & {"brick", "bricks"} else "endstone"
    if t & {"brick", "bricks", "tile", "tiles", "shingles", "paving", "masonry"}:
        return "brick"
    if "deepslate" in t:
        return "deepslate"
    if "cobblestone" in name or "cobble" in name or "rubble" in t:
        return "cobble"
    if t & {"terracotta", "concrete", "plaster", "ceramic", "porcelain"} and "powder" not in t:
        return "terracotta"
    if t & {"grass", "nylium", "moss", "turf"} and t & {"top", "block", "moss"}:
        return "grass_top"
    if "sandstone" in name:
        return "stone"
    if t & {"sand", "gravel", "powder", "silt", "ash"}:
        return "sand_gravel"
    if t & {"dirt", "mud", "soil", "farmland", "clay", "podzol", "path", "loam", "peat"}:
        return "soil_dirt"
    if t & {"door", "trapdoor", "bookshelf", "barrel", "crate", "chest", "fence", "sign", "table", "shelf",
            "ladder", "beam", "drawer", "cabinet", "scaffolding", "composter", "lectern"}:
        return "wood_planks"
    if "grass" in t:
        return "plant_cutout"
    if "stone" in name or "slate" in name or t & {"andesite", "diorite", "granite", "tuff", "basalt", "calcite",
                                                   "marble", "limestone", "rock", "shale", "pillar", "smooth"}:
        return "stone"
    return None


def _image_fallback(rgba, kind):
    """Colour/alpha heuristics for names that say nothing about the material."""
    a = rgba[..., 3]
    opaque = a > 0
    if not opaque.any():
        return "item_generic" if kind == "item" else "stone"
    rgb = rgba[..., :3][opaque].astype(np.float32)
    mean = rgb.mean(0)
    mx, mn = float(mean.max()), float(mean.min())
    sat = (mx - mn) / (mx + 1e-3)
    r, g, b = (float(c) for c in mean)
    cutout = float((a == 0).mean()) > 0.04
    if kind == "item":
        if sat > 0.3 and r > g >= b and mx < 150:
            return "item_wood"
        if sat < 0.12 and mx > 120:
            return "item_ingot_metal"
        return "item_generic"
    if 0 < a[opaque].mean() < 230:
        return "stained_glass"
    if cutout and g > r * 1.08 and g > b * 1.08:
        return "plant_cutout"
    if cutout:
        return "plant_cutout" if sat > 0.35 else "machine_metal"
    if 0.28 < sat < 0.72 and r > g > b and mx < 180:
        return "wood_planks"
    return "stone"


def classify_default(namespace, rel_path, kind, image=None):
    """Return a preset name or override dict. Without ``image``, unknown names give "auto"."""
    name, toks, dirs = _tokens(rel_path)
    fn = _classify_item if kind == "item" else _classify_block
    result = fn(namespace, name, toks, dirs)
    if result is None:
        return _image_fallback(image, kind) if image is not None else "auto"
    return result


# ---------------------------------------------------------- Pixlli V58 host rock

_PIXLLI_HOST_FILES = {
    "stone": "stone",
    "deepslate": "deepslate",
    "netherrack": "netherrack",
    "endstone": "end_stone",
    "blackstone": "blackstone",
}
_CUSTOM_ROCK_WORDS = (
    "holystone", "depthrock", "dreadrock", "shiverstone", "tremblecrust",
    "grimstone", "voidstone", "gloomslate", "darkstone", "otherstone", "sculk",
    "moon_", "mars_", "mercury_", "venus_", "glacio_", "aether", "eternal_ice",
    "haze_ice", "nightfall", "shingle", "sandstone", "basalt", "tuff",
    "granite", "diorite", "andesite", "calcite", "dungeon", "cthonic",
    "iesnium", "stella", "deposit", "diamondort",
)
_VANILLA_HOST_CACHE: dict[str, np.ndarray | None] = {}
_PIXLLI_HOST_CACHE: dict[tuple[str, int, int], tuple[np.ndarray, np.ndarray, np.ndarray] | None] = {}


def _get_vanilla_host(host_key: str) -> np.ndarray | None:
    """Cached 16x16 float32 RGB array of a vanilla Minecraft host rock."""
    if host_key in _VANILLA_HOST_CACHE:
        return _VANILLA_HOST_CACHE[host_key]
    block = _PIXLLI_HOST_FILES.get(host_key)
    if not block or not os.path.exists(VANILLA_JAR):
        _VANILLA_HOST_CACHE[host_key] = None
        return None
    try:
        with zipfile.ZipFile(VANILLA_JAR) as vz:
            raw = vz.read(f"assets/minecraft/textures/block/{block}.png")
        arr = np.asarray(Image.open(io.BytesIO(raw)).convert("RGBA"), dtype=np.float32)[..., :3]
        _VANILLA_HOST_CACHE[host_key] = arr
        return arr
    except Exception:
        _VANILLA_HOST_CACHE[host_key] = None
        return None


def _get_pixlli_host(host_key: str, ow: int, oh: int):
    """Cached (albedo, normal, specular) uint8 (oh, ow, 4) arrays from Pixlli V58."""
    cache_key = (host_key, ow, oh)
    if cache_key in _PIXLLI_HOST_CACHE:
        return _PIXLLI_HOST_CACHE[cache_key]
    block = _PIXLLI_HOST_FILES.get(host_key)
    if not block or not os.path.exists(PIXLLI_ZIP):
        _PIXLLI_HOST_CACHE[cache_key] = None
        return None
    native_key = (host_key, 128, 128)
    if native_key not in _PIXLLI_HOST_CACHE:
        try:
            with zipfile.ZipFile(PIXLLI_ZIP) as pz:
                a = np.asarray(Image.open(io.BytesIO(pz.read(f"assets/minecraft/textures/block/{block}.png"))).convert("RGBA"), dtype=np.uint8)
                n = np.asarray(Image.open(io.BytesIO(pz.read(f"assets/minecraft/textures/block/{block}_n.png"))).convert("RGBA"), dtype=np.uint8)
                s = np.asarray(Image.open(io.BytesIO(pz.read(f"assets/minecraft/textures/block/{block}_s.png"))).convert("RGBA"), dtype=np.uint8)
            _PIXLLI_HOST_CACHE[native_key] = (a, n, s)
        except Exception:
            _PIXLLI_HOST_CACHE[native_key] = None
    native = _PIXLLI_HOST_CACHE[native_key]
    if native is None:
        _PIXLLI_HOST_CACHE[cache_key] = None
        return None
    a, n, s = native
    if (a.shape[1], a.shape[0]) == (ow, oh):
        _PIXLLI_HOST_CACHE[cache_key] = native
        return native
    ra = np.asarray(Image.fromarray(a, "RGBA").resize((ow, oh), Image.LANCZOS), dtype=np.uint8)
    rn = np.asarray(Image.fromarray(n, "RGBA").resize((ow, oh), Image.BILINEAR), dtype=np.uint8)
    # Resize specular R smoothly, keep discrete LabPBR channels (F0/porosity/emit) crisp.
    rs_r = np.asarray(Image.fromarray(s[..., 0], "L").resize((ow, oh), Image.BILINEAR), dtype=np.uint8)
    rs_gba = np.asarray(Image.fromarray(s, "RGBA").resize((ow, oh), Image.NEAREST), dtype=np.uint8)
    rs = rs_gba.copy()
    rs[..., 0] = rs_r
    res = (ra, rn, rs)
    _PIXLLI_HOST_CACHE[cache_key] = res
    return res


def _prewarm_hosts():
    """Load vanilla & Pixlli V58 128x host rocks once before forking worker processes."""
    for hk in _PIXLLI_HOST_FILES:
        _get_vanilla_host(hk)
        _get_pixlli_host(hk, 128, 128)


def _detect_pixlli_host(frame: np.ndarray, rel_path: str, explicit_host: str | None = None) -> str | None:
    """Return a Pixlli V58 host rock key iff ``frame`` sits on genuine vanilla rock."""
    stem = rel_path.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()
    if any(w in stem for w in _CUSTOM_ROCK_WORDS):
        return None
    if frame.shape[:2] != (16, 16):
        return None
    opaque = frame[..., 3] > 0
    if float(opaque.mean()) < 0.45:
        return None
    rgb = frame[..., :3].astype(np.float32)
    scores: dict[str, float] = {}
    for hk in _PIXLLI_HOST_FILES:
        vh = _get_vanilla_host(hk)
        if vh is None:
            continue
        dist = np.sqrt(((rgb - vh) ** 2).sum(-1))
        scores[hk] = float((dist[opaque] <= 22.0).mean())
    if not scores:
        return None
    if explicit_host in scores and scores[explicit_host] >= 0.32:
        if explicit_host != "blackstone" or "blackstone" in stem:
            return explicit_host
    best_h = max(scores, key=scores.get)
    best_f = scores[best_h]
    if best_h == "blackstone":
        return "blackstone" if ("blackstone" in stem and best_f >= 0.40) else None
    return best_h if best_f >= 0.36 else None


def resolve_params(spec, namespace, rel_path, kind, image):
    """Turn a classifier result into (preset_name, params, sub_params|None)."""
    over = {}
    if isinstance(spec, dict):
        over = dict(spec)
        spec = over.pop("preset", None)
    if spec is None or spec == "auto":
        auto = classify_default(namespace, rel_path, kind, image)
        if isinstance(auto, dict):
            auto = dict(auto)
            spec = auto.pop("preset")
            over = {**auto, **over}
        else:
            spec = auto
    if spec not in MATERIAL_PRESETS:
        raise KeyError(f"unknown material preset {spec!r} for {namespace}:{rel_path}")
    over.pop("target_res", None)
    over.pop("force", None)
    host = over.pop("host", None)
    params = dict(MATERIAL_PRESETS[spec])
    sub = None
    if host:
        for key in ("blue", "smooth", "grain", "grain_normal", "grain_color", "merge", "bevel"):
            params[key] = MATERIAL_PRESETS[host][key]
    if params["segment"]:
        sub = dict(MATERIAL_PRESETS[params["sub"]])
        sub.update(over.pop("sub_overrides", {}))
        if params["segment"] == "ore":  # f0 / sss / emission describe the vein, not the rock
            for key in ("f0", "emit"):
                if key in over:
                    sub[key] = over.pop(key)
    unknown = set(over) - set(_BASE)
    if unknown:
        raise KeyError(f"unknown override(s) {sorted(unknown)} for {namespace}:{rel_path}")
    params.update(over)
    if (
        params["segment"] == "ore"
        and kind == "block"
        and params["pixlli_host"] is None
        and image is not None
    ):
        ih, iw = image.shape[:2]
        frame0 = image[:iw, :iw] if (ih > iw and ih % iw == 0) else image
        params["pixlli_host"] = _detect_pixlli_host(frame0, rel_path, explicit_host=host)
    return spec, params, sub


# ------------------------------------------------------------------------ helpers

def _value_noise(rng, h, w, cy, cx):
    """Periodic value noise in [-1, 1] with cells of about (cy, cx) output pixels."""
    gy, gx = max(1, int(round(h / cy))), max(1, int(round(w / cx)))
    grid = rng.random((gy, gx), dtype=np.float32) * 2.0 - 1.0
    y = np.arange(h, dtype=np.float32) * (gy / h)
    x = np.arange(w, dtype=np.float32) * (gx / w)
    y0, x0 = y.astype(np.intp), x.astype(np.intp)
    ty, tx = y - y0, x - x0
    ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
    y0 %= gy
    x0 %= gx
    y1, x1 = (y0 + 1) % gy, (x0 + 1) % gx
    r0, r1 = grid[y0], grid[y1]
    top = r0[:, x0] * (1 - tx) + r0[:, x1] * tx
    bot = r1[:, x0] * (1 - tx) + r1[:, x1] * tx
    return top * (1 - ty[:, None]) + bot * ty[:, None]


def _voronoi(rng, h, w, cell):
    """Periodic jittered-grid Voronoi: (nearest distance, second distance, cell id, ncells)."""
    gy, gx = max(2, int(round(h / cell))), max(2, int(round(w / cell)))
    sy, sx = h / gy, w / gx
    jit = rng.random((2, gy, gx), dtype=np.float32)
    yy = (np.arange(h, dtype=np.float32) + 0.5)[:, None]
    xx = (np.arange(w, dtype=np.float32) + 0.5)[None, :]
    cy = (yy / sy).astype(np.intp)
    cx = (xx / sx).astype(np.intp)
    dist = np.empty((9, h, w), dtype=np.float32)
    ids = np.empty((9, h, w), dtype=np.intp)
    k = 0
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            ny, nx = cy + oy, cx + ox
            my, mx = ny % gy, nx % gx
            py = (ny + jit[0][my, mx]) * sy
            px = (nx + jit[1][my, mx]) * sx
            dist[k] = np.hypot(yy - py, xx - px)
            ids[k] = my * gx + mx
            k += 1
    first = dist.argmin(0)
    ident = np.take_along_axis(ids, first[None], 0)[0]
    part = np.partition(dist, 1, axis=0)
    return part[0], part[1], ident, gy * gx


def _grain(kind, rng, h, w, s):
    """Zero-centred grain field, roughly [-1, 1]."""
    u = max(1.0, min(s, 8.0)) / 4.0  # feature size grows with upscale factor
    if kind == "none":
        return np.zeros((h, w), np.float32)
    if kind == "mineral":
        g = (0.50 * _value_noise(rng, h, w, 6 * u, 6 * u) + 0.32 * _value_noise(rng, h, w, 2.4, 2.4)
             + 0.30 * _value_noise(rng, h, w, 1, 1))
    elif kind == "fine":
        g = 0.65 * _value_noise(rng, h, w, 1, 1) + 0.35 * _value_noise(rng, h, w, 2.5, 2.5)
    elif kind in ("wood_h", "wood_v"):
        vert = kind == "wood_v"
        a, b = (h, w) if not vert else (w, h)
        g = (0.62 * _value_noise(rng, a, b, 1.15, 14 * u) + 0.30 * _value_noise(rng, a, b, 2.6 * u, 24 * u)
             + 0.22 * _value_noise(rng, a, b, 1, 3))
        if vert:
            g = g.T
    elif kind == "brushed":
        g = (0.70 * _value_noise(rng, h, w, 1, 10 * u) + 0.22 * _value_noise(rng, h, w, 7 * u, 7 * u)
             + 0.16 * _value_noise(rng, h, w, 1, 1))
    elif kind == "cells":
        d1, d2, _, _ = _voronoi(rng, h, w, max(2.6, 4.2 * u))
        g = np.clip((d2 - d1) / 2.0, 0, 1) - 0.65 + 0.28 * _value_noise(rng, h, w, 1, 1)
    elif kind == "organic":
        g = (0.60 * _value_noise(rng, h, w, 4 * u, 4 * u) + 0.35 * _value_noise(rng, h, w, 2, 2)
             + 0.18 * _value_noise(rng, h, w, 1, 1))
    elif kind == "woven":
        per = max(2, int(round(s))) if s >= 2 else 3
        yy, xx = np.ogrid[0:h, 0:w]
        warp = np.sin((xx % per + 0.5) / per * math.pi)
        weft = np.sin((yy % per + 0.5) / per * math.pi)
        checker = (((yy // per) + (xx // per)) % 2).astype(bool)
        g = (np.where(checker, warp, weft).astype(np.float32) - 0.65) * 1.4 + 0.35 * _value_noise(rng, h, w, 1, 1)
    else:
        raise KeyError(f"unknown grain {kind!r}")
    return np.clip(g, -1.0, 1.0).astype(np.float32)


def _facets(rng, h, w, s):
    """Flat crystal facets: per-pixel slopes (sx, sy) in [-1, 1]."""
    _, _, ident, n = _voronoi(rng, h, w, max(4.0, 1.9 * min(s, 10.0)))
    ang = rng.random(n, dtype=np.float32) * (2 * math.pi)
    mag = 0.35 + 0.65 * rng.random(n, dtype=np.float32)
    return (np.cos(ang) * mag)[ident], (np.sin(ang) * mag)[ident]


def _hsv(rgb):
    """Hue (degrees), saturation (0..1), value (0..255) for a float RGB array."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    v = np.maximum(np.maximum(r, g), b)
    c = v - np.minimum(np.minimum(r, g), b)
    sat = c / np.maximum(v, 1.0)
    safe = np.maximum(c, 1e-3)
    hue = np.where(v == r, ((g - b) / safe) % 6, np.where(v == g, (b - r) / safe + 2, (r - g) / safe + 4)) * 60.0
    return np.where(c > 0, hue, 0.0), sat, v


def _lum(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def _clusters(frame, seg, merge, wrap):
    """Label connected runs of colour-similar native pixels."""
    h, w = seg.shape
    rgb = frame[..., :3].astype(np.float32)
    alpha = frame[..., 3].astype(np.int16)
    idx = np.arange(h * w).reshape(h, w)
    weights = np.array([2.0, 4.0, 3.0], np.float32) / 9.0
    rows, cols = [], []
    for axis in (0, 1):
        d = rgb - np.roll(rgb, -1, axis)
        dist = (d * d) @ weights
        a2 = np.roll(alpha, -1, axis)
        both_clear = (alpha == 0) & (a2 == 0)
        both_solid = (alpha > 0) & (a2 > 0) & (np.abs(alpha - a2) < 48)
        link = both_clear | (both_solid & (dist <= merge * merge) & (seg == np.roll(seg, -1, axis)))
        if not wrap:
            if axis == 0:
                link[-1, :] = False
            else:
                link[:, -1] = False
        rows.append(idx[link])
        cols.append(np.roll(idx, -1, axis)[link])
    r, c = np.concatenate(rows), np.concatenate(cols)
    graph = coo_matrix((np.ones(len(r), np.int8), (r, c)), shape=(h * w, h * w))
    _, labels = connected_components(graph, directed=False)
    return labels.reshape(h, w)


def _board_joints(lum, seam_rows, contrast):
    """One short vertical joint per board: a column darker than both its neighbours."""
    joints = np.zeros(lum.shape, bool)
    edges = np.flatnonzero(np.diff(np.r_[False, ~seam_rows, False].astype(np.int8)))
    for top, bottom in zip(edges[::2], edges[1::2]):
        if bottom - top < 2:
            continue
        cols = lum[top:bottom].mean(0)
        dip = np.minimum(np.roll(cols, 1), np.roll(cols, -1)) - cols
        found = (dip >= 0.11 * contrast) & (cols <= cols.mean() - 0.17 * contrast)
        if found.any():
            joints[top:bottom, int(np.argmax(np.where(found, dip, -1e9)))] = True
    return joints


def _neighbor(a, dy, dx, wrap):
    """a[y+dy, x+dx], wrapping or clamping at the border."""
    if wrap:
        return np.roll(a, (-dy, -dx), (0, 1))
    h, w = a.shape
    return a[np.clip(np.arange(h) + dy, 0, h - 1)][:, np.clip(np.arange(w) + dx, 0, w - 1)]


def _axis_map(n, out):
    """Nearest-neighbour index map plus distance (output px) to both edges of the source pixel."""
    pos = np.arange(out)
    idx = pos * n // out
    start = -((-np.arange(n + 1) * out) // n)
    lo = (pos - start[idx] + 0.5).astype(np.float32)
    hi = (start[idx + 1] - pos - 0.5).astype(np.float32)
    return idx, lo, hi


def _scharr(height, wrap):
    p = np.pad(height, 1, mode="wrap" if wrap else "edge")
    dx = p[:, 2:] - p[:, :-2]
    dy = p[2:, :] - p[:-2, :]
    gx = (3 * dx[:-2] + 10 * dx[1:-1] + 3 * dx[2:]) / 32.0
    gy = (3 * dy[:, :-2] + 10 * dy[:, 1:-1] + 3 * dy[:, 2:]) / 32.0
    return gx, gy


# ----------------------------------------------------------------------- frames

def _frame_layout(w, h, meta):
    """(frame_w, frame_h, animated) following Minecraft's frame-size rules."""
    anim = meta.get("animation") if isinstance(meta, dict) else None
    if isinstance(anim, dict):
        fw, fh = anim.get("width"), anim.get("height")
        if fw or fh:
            fw, fh = fw or w, fh or h
        else:
            fw = fh = min(w, h)
        if fw > 0 and fh > 0 and w % fw == 0 and h % fh == 0:
            return fw, fh, True
        return w, h, False
    if h > w and h % w == 0:
        return w, w, True
    return w, h, False


def _output_size(w, h, fw, fh, animated, target):
    """Output frame size; never downscales, keeps strips inside the atlas limit."""
    if fw >= target:
        return fw, fh
    rows, cols = h // fh, w // fw
    if fw != fh and not animated:
        k = max(1, min(target // min(fw, fh), MAX_ATLAS_DIM // max(fw, fh)))
        return fw * k, fh * k
    candidates = [target] + [c for c in (32,) if fw < c < target]
    for cand in candidates:
        ow, oh = cand, max(1, fh * cand // fw)
        if oh * rows <= MAX_ATLAS_DIM and ow * cols <= MAX_ATLAS_DIM:
            return ow, oh
    return fw, fh


# ------------------------------------------------------------------------ masks

def _global_stats(rgba, params, sub):
    """Statistics over every frame, so thresholds do not flicker during animation."""
    opaque = rgba[..., 3] > 0
    if not opaque.any():
        opaque = np.ones_like(opaque)
    rgb = rgba[..., :3].astype(np.float32)[opaque]
    lum = _lum(rgb)
    _, sat, val = _hsv(rgb)
    lo, hi = np.percentile(lum, (2, 98))
    if hi - lo < 24:
        mid = (hi + lo) / 2
        lo, hi = mid - 12, mid + 12
    stats = dict(lo=float(lo), hi=float(hi), med_rgb=np.median(rgb, 0), vmax=float(val.max()))
    for key, p in (("base", params), ("sub", sub)):
        if p and p["emit"]:
            e = p["emit"]
            thr = max(e["v"], float(np.percentile(val, e["q"]))) if e["q"] else e["v"]
            stats["vthr_" + key] = min(thr, max(e["v"], stats["vmax"] - 12))
    return stats


def _segment_mask(frame, mode, stats, pixlli_host=None):
    """Native-resolution mask of the pixels that take the sub preset."""
    opaque = frame[..., 3] > 0
    rgb = frame[..., :3].astype(np.float32)
    if mode == "ore":
        if pixlli_host and frame.shape[:2] == (16, 16):
            vh = _get_vanilla_host(pixlli_host)
            if vh is not None:
                vdiff = np.sqrt(((rgb - vh) ** 2).sum(-1))
                lum = _lum(rgb)
                vlum = _lum(vh)
                chroma = rgb - lum[..., None]
                vchroma = vh - vlum[..., None]
                cdiff = np.sqrt(((chroma - vchroma) ** 2).sum(-1))
                ldiff = lum - vlum
                vlo, vhi = float(np.percentile(vlum, 3)), float(np.percentile(vlum, 97))
                # Reject shifted/older-MC neutral rock pixels that fall inside the host rock's own luminance band
                shifted_rock = (cdiff < 12.0) & (lum >= vlo - 6.0) & (lum <= vhi + 6.0) & (vdiff < 30.0)
                for c_thr, hi_thr, lo_thr, v_thr in (
                    (14.0, 22.0, -34.0, 42.0),
                    (18.0, 28.0, -42.0, 52.0),
                    (11.0, 16.0, -26.0, 32.0),
                ):
                    mask = opaque & ~shifted_rock & (
                        (cdiff > c_thr) | (ldiff > hi_thr) | (ldiff < lo_thr) | (vdiff > v_thr)
                    )
                    frac = mask.sum() / max(1, opaque.sum())
                    if 0.03 <= frac <= 0.56:
                        return mask
        med = stats["med_rgb"]
        med_lum = float(_lum(med))
        lum = _lum(rgb)
        chroma = rgb - lum[..., None]
        cdist = np.sqrt(((chroma - (med - med_lum)) ** 2).sum(-1))
        ldist = lum - med_lum
        for c_thr, l_thr in ((30, 42), (42, 58), (20, 30)):
            mask = opaque & ((cdist > c_thr) | (np.abs(ldist) > l_thr))
            frac = mask.sum() / max(1, opaque.sum())
            if 0.03 <= frac <= 0.62:
                return mask
        return np.zeros_like(opaque)
    if mode == "handle":
        h, w = opaque.shape
        hue, sat, val = _hsv(rgb)
        brown = (hue >= 16) & (hue <= 48) & (sat > 0.32) & (val < 150) & opaque
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        lower_left = (xx + 0.5) / w + 1.0 - (yy + 0.5) / h < 1.25
        mask = brown & lower_left
        # An all-brown weapon (copper, bronze, rust) is blade material, not handle.
        if mask.sum() > 0.45 * max(1, opaque.sum()):
            return np.zeros_like(opaque)
        return mask
    return np.zeros_like(opaque)


def _metal_mask(frame, mode):
    """(is_metal mask, f0 override array or None) at native resolution."""
    rgb = frame[..., :3].astype(np.float32)
    if mode == "all":
        return np.ones(frame.shape[:2], bool), None
    hue, sat, val = _hsv(rgb)
    if mode == "neutral":
        return (sat < 0.24) & (val > 55), None
    if mode == "brass":
        warm = (hue >= 22) & (hue <= 58) & (sat > 0.36) & (val > 115)
        steel = (sat < 0.16) & (val > 110)
        return warm | steel, np.where(steel, IRON, 0)
    if mode == "rust":
        rust = (hue >= 5) & (hue <= 45) & (sat > 0.35)
        return ~rust, None
    raise KeyError(f"unknown metal_mask {mode!r}")


# ------------------------------------------------------------------- core render

def _render_frame(frame, ow, oh, params, sub, stats, noise, wrap, pom_flat):
    fh, fw = frame.shape[:2]
    s = ow / fw
    alpha_n = frame[..., 3]
    opaque_n = alpha_n > 0

    seg = _segment_mask(frame, params["segment"], stats, params.get("pixlli_host")) if sub else np.zeros((fh, fw), bool)
    has_seg = bool(seg.any())

    iy, dt, db = _axis_map(fh, oh)
    ix, dl, dr = _axis_map(fw, ow)

    def up(a):
        return a.take(iy, axis=0).take(ix, axis=1)

    seg_o = up(seg) if has_seg else None

    def par(key, idx=None):
        a = params[key] if idx is None else params[key][idx]
        if not has_seg:
            return np.float32(a)
        b = sub[key] if idx is None else sub[key][idx]
        return np.where(seg_o, np.float32(b), np.float32(a))

    # --- tiles ---------------------------------------------------------------
    rgb_n = frame[..., :3].astype(np.float32)
    lum_n = _lum(rgb_n)
    # Dark or low-contrast art needs a tighter threshold or every tile melts into one slab.
    merge = min(params["merge"], max(4.0, 0.36 * (stats["hi"] - stats["lo"])))
    gap = np.zeros((fh, fw), bool)
    if params["seams"] and opaque_n.all():
        rows = lum_n.mean(1)
        dark = rows < rows.mean() - 0.6 * rows.std()
        if rows.std() > 3 and dark.mean() <= 0.4:
            gap = dark[:, None] | _board_joints(lum_n, dark, stats["hi"] - stats["lo"])
    labels = _clusters(frame, seg.astype(np.int8) + 2 * gap, merge, wrap)
    flat = labels.ravel()
    count = np.bincount(flat)
    tile_n = (np.bincount(flat, weights=lum_n.ravel()) / np.maximum(count, 1))[labels].astype(np.float32)
    tile_n = np.clip((tile_n - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    if params["invert"]:
        tile_n = 1 - tile_n
    if params["mortar"]:
        _, sat_n, _ = _hsv(rgb_n)
        pale = (sat_n < 0.6 * np.median(sat_n)) & (lum_n > np.median(lum_n) + 6)
        if 0.04 < pale.mean() < 0.45:
            tile_n = np.where(pale, tile_n * 0.2, 0.35 + 0.65 * tile_n).astype(np.float32)
    if gap.any():
        tile_n = np.where(gap, tile_n * 0.25, 0.4 + 0.6 * tile_n).astype(np.float32)
    if has_seg and params["segment"] == "ore":
        tile_n = np.where(seg, 0.6 + 0.4 * tile_n, 0.75 * tile_n).astype(np.float32)

    # --- distance to tile edges ----------------------------------------------
    sides = {}
    for name, (oy, ox) in (("l", (0, -1)), ("r", (0, 1)), ("t", (-1, 0)), ("b", (1, 0))):
        bound = (_neighbor(labels, oy, ox, wrap) != labels) & opaque_n
        other_clear = ~_neighbor(opaque_n, oy, ox, wrap)
        higher = _neighbor(tile_n, oy, ox, wrap) > tile_n + 0.02
        weight = np.where(other_clear, 0.7, np.where(higher, 1.0, 0.55)).astype(np.float32)
        sides[name] = (up(bound), up(weight * bound))

    k_s = float(np.interp(s, (1.0, 2.0, 4.0), (0.30, 0.62, 1.0)))
    cw = max(0.85, 0.19 * s)
    bw = max(1.0, params["bevel_width"] * s)
    radius = params["corner"] * s if s >= 3 else 0.0
    dist = {"l": dl[None, :], "r": dr[None, :], "t": dt[:, None], "b": db[:, None]}
    big = np.float32(1e3)

    d = np.full((oh, ow), big, np.float32)
    crev = np.zeros((oh, ow), np.float32)
    band = {}
    for name, (bound, weight) in sides.items():
        d = np.minimum(d, np.where(bound, dist[name], big))
        ramp = np.clip(1.0 - (dist[name] - 0.5) / cw, 0, 1)
        crev = np.maximum(crev, weight * ramp)
        band[name] = bound * np.clip(1.0 - (dist[name] - 0.5) / (cw + 0.75), 0, 1)

    for v, hz, oy, ox in (("t", "l", -1, -1), ("t", "r", -1, 1), ("b", "l", 1, -1), ("b", "r", 1, 1)):
        bv, wv = sides[v]
        bh, wh = sides[hz]
        dv, dh = dist[v], dist[hz]
        if radius > 0.75:  # rounded convex corners
            zone = bv & bh & (dv < radius) & (dh < radius)
            if zone.any():
                rd = np.maximum(radius - np.hypot(radius - dv, radius - dh), 0)
                d = np.where(zone, np.minimum(d, rd), d)
                corner_ramp = np.clip(1.0 - (rd - 0.5) / cw, 0, 1)
                crev = np.where(zone, np.maximum(crev, np.maximum(wv, wh) * corner_ramp), crev)
        diag = up((_neighbor(labels, oy, ox, wrap) != labels) & opaque_n) & ~bv & ~bh
        if diag.any():  # concave corners
            cd = np.hypot(dv, dh)
            d = np.where(diag, np.minimum(d, cd), d)
            crev = np.where(diag, np.maximum(crev, 0.6 * np.clip(1.0 - (cd - 0.5) / cw, 0, 1)), crev)

    opaque = up(opaque_n)
    crev = crev * opaque
    t = np.clip(d / bw, 0, 1)
    profile = (1.0 - (1.0 - t) * (1.0 - t)).astype(np.float32)

    grain = noise["grain"]
    if has_seg and noise["grain_sub"] is not None:
        grain = np.where(seg_o, noise["grain_sub"], grain)

    tile = up(tile_n)
    color_n = frame[..., :3]
    color = up(color_n).astype(np.float32)

    # --- normal map ----------------------------------------------------------
    # Cap tile-step scale at 4x so 128x textures don't double the normal gradient vs 64x
    height = (par("level") * min(s, 4.0) * k_s * tile + par("bevel") * bw * 0.85 * k_s * profile
              + par("grain_normal") * (1.0 if s >= 2 else 0.7) * grain)
    if s <= 2:  # native-resolution detail carries its own relief
        soft = ndimage.gaussian_filter(up(lum_n), 0.6, mode="wrap" if wrap else "nearest")
        height = height + soft / 255.0 * (2.2 if s <= 1 else 1.4)
    height = np.where(opaque, height, 0).astype(np.float32)
    gx, gy = _scharr(height, wrap)
    gx = gx * NORMAL_GAIN
    gy = gy * NORMAL_GAIN

    facet_amt = par("facet") * opaque
    facet_shade = 0.0
    if noise["facets"] is not None and np.any(facet_amt):
        fx, fy = noise["facets"]
        gx = gx + fx * facet_amt
        gy = gy + fy * facet_amt
        facet_shade = (fx + fy) * facet_amt * 0.10  # lit from the top left

    nx, ny = -gx, -gy if NORMAL_Y_DOWN else gy
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
    normal = np.empty((oh, ow, 4), np.uint8)
    normal[..., 0] = np.clip(np.rint(128 + 127 * nx * inv), 0, 255)
    normal[..., 1] = np.clip(np.rint(128 + 127 * ny * inv), 0, 255)
    ao = 255.0 - par("ao") * crev * max(k_s, 0.55)
    normal[..., 2] = np.clip(np.rint(ao), 150, 255)
    if pom_flat:
        normal[..., 3] = 255
    else:
        depth = par("pom") * (1.0 - tile) + par("pom_crevice") * (1.0 - profile)
        if s <= 2:
            depth = depth * k_s
        depth = depth - 2.5 * grain
        normal[..., 3] = np.clip(np.rint(255 - depth), 190, 255)
    normal[~opaque] = (128, 128, 255, 255)

    # --- albedo --------------------------------------------------------------
    shade = (1.0
             - par("crevice") * crev * k_s
             + par("highlight") * k_s * ((band["t"] + band["l"]) * 0.75 - (band["b"] + band["r"]) * 0.6)
             + par("grain_color") * grain * (1.0 if s >= 2 else 0.55)
             + facet_shade)
    albedo = np.empty((oh, ow, 4), np.uint8)
    lit = np.clip(np.rint(color * shade[..., None]), 0, 255)
    albedo[..., :3] = np.where(opaque[..., None], lit, color)
    albedo[..., 3] = up(alpha_n)

    # --- specular ------------------------------------------------------------
    lo, hi = par("smooth", 0), par("smooth", 1)
    span = hi - lo
    val01 = np.clip((up(lum_n) - stats["lo"]) / (stats["hi"] - stats["lo"]), 0, 1)
    smooth = lo + span * (0.12 + 0.50 * tile + 0.26 * val01 + 0.20 * grain - 0.28 * crev)
    smooth = np.clip(smooth, lo, hi)

    f0 = np.zeros((oh, ow), np.float32)
    for p, region in ((params, ~seg), (sub if has_seg else None, seg)):
        if p is None or not p["f0"]:
            continue
        mask, f0_alt = _metal_mask(frame, p["metal_mask"])
        ids = np.full((fh, fw), p["f0"], np.float32)
        if f0_alt is not None:
            ids = np.where(f0_alt > 0, f0_alt, ids).astype(np.float32)
        f0 = np.where(up(mask & region), up(ids), f0)
        if p["metal_mask"] != "all":  # paint, wood and stone on a machine stay matte
            dull = up(~mask & region)
            smooth = np.where(dull, 55 + (smooth - 55) * 0.5, smooth)

    emission = np.full((oh, ow), 255, np.uint8)
    for key, p, region in (("base", params, ~seg), ("sub", sub if has_seg else None, seg)):
        if p is None or not p["emit"]:
            continue
        e = p["emit"]
        _, sat_n, val_n = _hsv(rgb_n)
        thr = stats["vthr_" + key]
        glow = ((val_n >= thr) & (sat_n >= e["s"])) | (val_n >= e["white"])
        glow &= opaque_n & region
        if not glow.any():
            continue
        ramp = np.clip((val_n - thr) / max(1.0, stats["vmax"] - thr), 0, 1)
        strength = np.clip(np.rint(e["floor"] + (e["max"] - e["floor"]) * ramp), 1, 254)
        native = np.where(glow, strength, 255).astype(np.uint8)
        emission = np.where(up(glow), up(native), emission)

    specular = np.empty((oh, ow, 4), np.uint8)
    specular[..., 0] = np.rint(smooth)
    specular[..., 1] = f0
    specular[..., 2] = np.broadcast_to(par("blue"), (oh, ow))
    specular[..., 3] = emission
    specular[~opaque] = (0, 0, 0, 255)

    # Composite genuine vanilla-rock modded ores directly onto real Pixlli V58 rock
    host_key = params.get("pixlli_host")
    if params["segment"] == "ore" and host_key and (has_seg or not opaque_n.all()):
        host_maps = _get_pixlli_host(host_key, ow, oh)
        if host_maps is not None:
            ha, hn, hs = (m.copy() for m in host_maps)
            if has_seg:
                r1 = max(1, int(round(s * 0.25)))
                r2 = max(2, int(round(s * 0.48)))
                dil1 = ndimage.binary_dilation(seg_o, iterations=r1) & ~seg_o
                dil2 = ndimage.binary_dilation(seg_o, iterations=r2) & ~seg_o & ~dil1
                # Subtle socket shadow & rock indentation right around embedded ore veins
                ha_rgb = ha[..., :3].astype(np.float32)
                ha_rgb[dil1] *= 0.84
                ha_rgb[dil2] *= 0.93
                ha[..., :3] = np.clip(np.rint(ha_rgb), 0, 255).astype(np.uint8)
                hn_ao = hn[..., 2].astype(np.int16)
                hn_ao[dil1] -= 22
                hn_ao[dil2] -= 10
                hn[..., 2] = np.clip(hn_ao, 165, 255).astype(np.uint8)
                if not pom_flat:
                    hn_h = hn[..., 3].astype(np.int16)
                    hn_h[dil1] -= 6
                    hn_h[dil2] -= 2
                    hn[..., 3] = np.clip(hn_h, 212, 255).astype(np.uint8)
                    # Keep ore vein POM height harmonized with Pixlli V58 stone/deepslate height (225..255)
                    vein_h = np.clip(np.rint(234.0 + 19.0 * profile + 2.0 * tile), 225, 255).astype(np.uint8)
                    normal[..., 3] = np.where(seg_o, vein_h, normal[..., 3])
                ha[seg_o] = albedo[seg_o]
                hn[seg_o] = normal[seg_o]
                hs[seg_o] = specular[seg_o]
            if not opaque_n.all():
                ha[~opaque] = albedo[~opaque]
                hn[~opaque] = (128, 128, 255, 255)
                hs[~opaque] = (0, 0, 0, 255)
            return ha, hn, hs

    return albedo, normal, specular


def process_texture(rgba, namespace, rel_path, kind, spec=None, target_res=None, meta=None):
    """Render one texture.

    rgba: (H, W, 4) uint8. meta: parsed .mcmeta dict or None.
    Returns (albedo, normal, specular, info) as uint8 arrays plus a dict.
    """
    explicit_res = isinstance(spec, dict) and bool(spec.get("target_res"))
    is_model = rel_path.split("/", 1)[0] in MODEL_DIRS  # UV sheet: not tiled, no parallax
    if target_res is None:
        target_res = 128 if namespace in HIRES_NAMESPACES else 64
    if explicit_res:
        target_res = spec["target_res"]
    h, w = rgba.shape[:2]
    fw, fh, animated = _frame_layout(w, h, meta)
    if is_model and not explicit_res:  # own texture, outside the block atlas
        target_res = min(max(fw, fw * 4), 512)
    preset, params, sub = resolve_params(spec, namespace, rel_path, kind, rgba)
    if params.get("pixlli_host") and not explicit_res:
        target_res = max(int(target_res), 128)
    ow, oh = _output_size(w, h, fw, fh, animated, int(target_res))
    stats = _global_stats(rgba, params, sub)

    has_alpha = bool((rgba[..., 3] < 255).any())
    wrap = kind == "block" and not has_alpha
    pom_flat = bool(kind == "item" or has_alpha or params["pom_flat"] or fw != fh)

    # One seed and one set of noise fields per texture: grain never crawls between frames.
    seed = zlib.crc32(f"{namespace}:{rel_path}".encode())
    s = ow / fw
    noise = dict(
        grain=_grain(params["grain"], np.random.default_rng([seed, 1]), oh, ow, s),
        grain_sub=_grain(sub["grain"], np.random.default_rng([seed, 2]), oh, ow, s) if sub else None,
        facets=_facets(np.random.default_rng([seed, 3]), oh, ow, s)
        if params["facet"] or (sub and sub["facet"]) else None,
    )

    if is_model:
        wrap, pom_flat = False, True
    rows, cols = h // fh, w // fw
    albedo = np.empty((rows * oh, cols * ow, 4), np.uint8)
    normal = np.empty_like(albedo)
    specular = np.empty_like(albedo)
    for j in range(rows):
        for i in range(cols):
            frame = rgba[j * fh:(j + 1) * fh, i * fw:(i + 1) * fw]
            a, n, sp = _render_frame(frame, ow, oh, params, sub, stats, noise, wrap, pom_flat)
            sl = (slice(j * oh, (j + 1) * oh), slice(i * ow, (i + 1) * ow))
            albedo[sl], normal[sl], specular[sl] = a, n, sp

    info = dict(preset=preset, frames=rows * cols, animated=animated, native=(w, h), frame=(fw, fh),
                out_frame=(ow, oh), size=(cols * ow, rows * oh), wrap=wrap, pom_flat=pom_flat)
    return albedo, normal, specular, info


# ------------------------------------------------------------------------ runner

_SKIP_NAME = re.compile(r"^(destroy_stage_|missing|debug)|empty_slot|empty_armor_slot|_[ns]$")
# Machines and held tools drawn by code keep their art in these folders instead of block/ or item/.
MODEL_DIRS = ("model", "models", "pnc_model", "render", "special", "entity")
_TEXTURE_PATH = re.compile(r"^assets/([a-z0-9_.\-]+)/textures/((block|item|part|model|models|pnc_model|render|special)/.+)\.png$")


def _nested_jars():
    """Unpack jars bundled inside mod jars (Create Aeronautics ships Simulated and Offroad this way)."""
    out = []

    def walk(z, label, depth):
        for info in z.infolist():
            if info.filename.startswith("META-INF/jarjar/") and info.filename.endswith(".jar"):
                path = os.path.join(NESTED_DIR, f"{info.CRC:08x}-{os.path.basename(info.filename)}")
                if not os.path.exists(path):
                    tmp = f"{path}.{os.getpid()}"
                    with open(tmp, "wb") as f:
                        f.write(z.read(info))
                    os.replace(tmp, path)
                out.append(path)
                if depth < 3:
                    with zipfile.ZipFile(path) as inner:
                        walk(inner, path, depth + 1)

    os.makedirs(NESTED_DIR, exist_ok=True)
    for jar in sorted(os.listdir(MODS_DIR)):
        if jar.endswith(".jar"):
            with zipfile.ZipFile(os.path.join(MODS_DIR, jar)) as z:
                walk(z, jar, 0)
    return sorted(set(out))


def _covered():
    """Textures already in the shipped pack: they stay as they are."""
    pack = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../resourcepacks/Vyx-Craft-Pixlli-Complete.zip")
    if os.environ.get("VYX_PIXLLI_REDO") or not os.path.exists(pack):
        return set()
    with zipfile.ZipFile(pack) as z:
        return set(z.namelist())


def _collect_sources(namespaces, vanilla_missing_only):
    """{member path: (container, is_zip)}; mod overrides of vanilla win, as in game."""
    wanted = set(namespaces)
    found = {}

    def add_zip(path, only=None):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                m = _TEXTURE_PATH.match(name)
                if m and m.group(1) in (only or wanted):
                    found.setdefault(name, (path, True))

    mod_wanted = set() if vanilla_missing_only else wanted
    if mod_wanted:
        for jar in _nested_jars():
            add_zip(jar, mod_wanted)
        for jar in sorted(os.listdir(MODS_DIR)):
            if jar.endswith(".jar"):
                add_zip(os.path.join(MODS_DIR, jar), mod_wanted)
    if "minecraft" in wanted:
        add_zip(VANILLA_JAR, {"minecraft"})
        with zipfile.ZipFile(PIXLLI_ZIP) as z:
            for name in z.namelist():
                if name.startswith("assets/minecraft/") and name.endswith(".png"):
                    found.pop(name, None)
    if "vyx" in wanted and not vanilla_missing_only:
        root = os.path.realpath(VYX_ASSETS)
        for base, _, files in os.walk(os.path.join(root, "textures")):
            for f in files:
                full = os.path.join(base, f)
                name = "assets/vyx/" + os.path.relpath(full, root).replace(os.sep, "/")
                if _TEXTURE_PATH.match(name):
                    found[name] = (full, False)
    for name in _covered():
        found.pop(name, None)
    return found


def _read_sources(found, names):
    """Yield (name, png_bytes, mcmeta_bytes|None), opening each archive once."""
    by_container = collections.defaultdict(list)
    for name in names:
        by_container[found[name]].append(name)
    for (path, is_zip), members in by_container.items():
        if is_zip:
            with zipfile.ZipFile(path) as z:
                present = set(z.namelist())
                for n in members:
                    yield n, z.read(n), z.read(n + ".mcmeta") if n + ".mcmeta" in present else None
        else:
            for n in members:
                with open(path, "rb") as f:
                    png = f.read()
                meta = None
                if os.path.exists(path + ".mcmeta"):
                    with open(path + ".mcmeta", "rb") as f:
                        meta = f.read()
                yield n, png, meta


def _parse_meta(raw):
    if not raw:
        return None
    try:
        text = raw.decode("utf-8-sig", "replace")
        return json.loads(re.sub(r",\s*([}\]])", r"\1", text), strict=False)
    except ValueError:
        return None


def _save(array, path):
    Image.fromarray(array, "RGBA").save(path, "PNG", compress_level=6)
    return os.path.getsize(path)


def _worker(task):
    name, png, meta_raw, spec, target_res, output_dir, existing = task
    m = _TEXTURE_PATH.match(name)
    ns, rel, kind = m.group(1), m.group(2) + ".png", "item" if m.group(3) == "item" else "block"
    try:
        with Image.open(io.BytesIO(png)) as im:
            rgba = np.asarray(im.convert("RGBA"))
        meta = _parse_meta(meta_raw)
        albedo, normal, specular, info = process_texture(rgba, ns, rel, kind, spec, target_res, meta)

        out = os.path.join(output_dir, name)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        stem = out[:-4]
        written = _save(albedo, out)
        outputs = [out]
        # A source file already called <name>_n / _s is never overwritten.
        for suffix, data in (("_n", normal), ("_s", specular)):
            if suffix not in existing:
                written += _save(data, f"{stem}{suffix}.png")
                outputs.append(f"{stem}{suffix}.png")

        if meta_raw is not None:
            anim = meta.get("animation") if isinstance(meta, dict) else None
            if isinstance(anim, dict) and ("width" in anim or "height" in anim):
                (fw, fh), (ow, oh) = info["frame"], info["out_frame"]
                if "width" in anim:
                    anim["width"] = anim["width"] * ow // fw
                if "height" in anim:
                    anim["height"] = anim["height"] * oh // fh
                meta_raw = json.dumps(meta, indent=2).encode()
            # Iris reads animation metadata from the PBR files themselves.
            for target in outputs if anim is not None else outputs[:1]:
                with open(target + ".mcmeta", "wb") as f:
                    f.write(meta_raw)
                written += len(meta_raw)
        info.update(name=name, bytes=written, error=None)
        return info
    except Exception as exc:  # one broken PNG must not stop the domain
        return dict(name=name, bytes=0, error=f"{type(exc).__name__}: {exc}")


def make_contact_sheet(entries, path, cell=192):
    """entries: (label, original, albedo, normal, specular) RGBA arrays. Columns follow that order."""
    pad, head, lab = 6, 20, 16
    sheet = Image.new("RGB", (4 * (cell + pad) + pad, head + len(entries) * (cell + lab + pad) + pad), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    for c, title in enumerate(("Original", "Pixlli albedo", "_n normal (RGB)", "_s specular (RGB)")):
        draw.text((pad + c * (cell + pad), 5), title, fill=(235, 235, 235))
    yy, xx = np.mgrid[0:cell, 0:cell]
    checker = Image.fromarray(np.where(((yy // 12 + xx // 12) % 2)[..., None], 62, 48).astype(np.uint8)
                              .repeat(3, axis=2))
    for r, (label, *images) in enumerate(entries):
        y = head + r * (cell + lab + pad)
        draw.text((pad, y + 2), label, fill=(255, 214, 120))
        for c, arr in enumerate(images):
            im = Image.fromarray(np.ascontiguousarray(arr), "RGBA")
            scale = min(cell / im.width, cell / im.height)
            size = (max(1, int(im.width * scale)), max(1, int(im.height * scale)))
            im = im.resize(size, Image.NEAREST if scale >= 1 else Image.BOX)
            x = pad + c * (cell + pad)
            if c < 2:
                tile = checker.crop((0, 0, *size)).convert("RGBA")
                tile.alpha_composite(im)
                sheet.paste(tile.convert("RGB"), (x, y + lab))
            else:  # show data channels as stored, not alpha-blended
                sheet.paste(im.convert("RGB"), (x, y + lab))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    sheet.save(path, "PNG", compress_level=6)


def _sheet_entries(results, sources, output_dir, rows):
    """Sample one texture per preset first, then fill evenly."""
    ok = sorted((r for r in results if not r["error"]), key=lambda r: r["name"])
    by_preset = {}
    for r in ok:
        by_preset.setdefault(r["preset"], r)
    picked = [by_preset[k] for k in sorted(by_preset)][:rows]
    rest = [r for r in ok if r not in picked]
    need = rows - len(picked)
    if need > 0 and rest:
        picked += rest[:: max(1, len(rest) // need)][:need]
    entries = []
    for r in picked:
        name = r["name"]
        with Image.open(io.BytesIO(sources[name])) as im:
            original = np.asarray(im.convert("RGBA"))
        stem = os.path.join(output_dir, name)[:-4]
        imgs = []
        ow, oh = r["out_frame"]
        for suffix in ("", "_n", "_s"):
            with Image.open(f"{stem}{suffix}.png") as im:
                imgs.append(np.asarray(im.convert("RGBA"))[:oh, :ow])
        fw, fh = r["frame"]
        label = "{}  [{}]  {}x{} -> {}x{}{}".format(
            name.replace("assets/", "").replace("/textures/", ":"), r["preset"], fw, fh, ow, oh,
            f"  x{r['frames']} frames" if r["frames"] > 1 else "")
        entries.append((label, original[:fh, :fw], *imgs))
    return entries


def process_domain(domain_name, namespaces, output_dir, classifier=None, target_res=None,
                   vanilla_missing_only=False, max_workers=None, contact_sheet_path=None,
                   include=None, contact_sheet_rows=24):
    """Generate albedo + _n + _s for every block/item texture of the given namespaces.

    output_dir is a resource pack root (files land in output_dir/assets/<ns>/textures/...).
    target_res=None means 128 for minecraft and vyx, 64 for everything else.
    Vanilla textures already in the Pixlli pack are always skipped; vanilla_missing_only
    further limits the run to vanilla.jar, ignoring mod jars (and their minecraft/ overrides).
    include: optional predicate on "assets/<ns>/textures/<rel>.png" to restrict the run.
    The classifier runs in this process, so lambdas and closures work.
    """
    start = time.perf_counter()
    namespaces = [namespaces] if isinstance(namespaces, str) else list(namespaces)
    output_dir = os.path.abspath(output_dir)
    found = _collect_sources(namespaces, vanilla_missing_only)

    selected, specs, skipped = [], {}, 0
    for name in sorted(found):
        if include and not include(name):
            continue
        m = _TEXTURE_PATH.match(name)
        ns, rel, kind = m.group(1), m.group(2) + ".png", "item" if m.group(3) == "item" else "block"
        stem = rel.rsplit("/", 1)[-1][:-4]
        if _SKIP_NAME.search(stem):
            skipped += 1
            continue
        spec = None
        if classifier is not None:
            spec = classifier(ns, rel, kind)
            if spec is None:
                skipped += 1
                continue
        if "overlay" in stem and not (isinstance(spec, dict) and spec.get("force")):
            skipped += 1
            continue
        selected.append(name)
        specs[name] = spec

    sources, tasks = {}, []
    for name, png, meta in _read_sources(found, selected):
        sources[name] = png
        existing = tuple(s for s in ("_n", "_s") if f"{name[:-4]}{s}.png" in found)
        res = target_res if target_res is not None else (128 if name.split("/")[1] in HIRES_NAMESPACES else 64)
        tasks.append((name, png, meta, specs[name], res, output_dir, existing))

    workers = max_workers or os.cpu_count() or 1
    _prewarm_hosts()
    if workers == 1 or len(tasks) < 8:
        results = [_worker(t) for t in tasks]
    else:
        tasks.sort(key=lambda t: len(t[1]), reverse=True)  # big sheets first for balance
        ctx = multiprocessing.get_context("fork")
        with ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as pool:
            results = list(pool.map(_worker, tasks, chunksize=max(1, min(24, len(tasks) // (workers * 16)))))

    elapsed = time.perf_counter() - start
    ok = [r for r in results if not r["error"]]
    errors = [(r["name"], r["error"]) for r in results if r["error"]]
    histogram = collections.Counter(r["preset"] for r in ok)
    summary = dict(domain=domain_name, count=len(ok), skipped=skipped, errors=errors, elapsed=elapsed,
                   textures_per_sec=len(ok) / elapsed if elapsed else 0.0,
                   mb=sum(r["bytes"] for r in ok) / 1e6, presets=dict(histogram.most_common()),
                   animated=sum(1 for r in ok if r["frames"] > 1), results=results)

    print(f"[pixlli:{domain_name}] {len(ok)} textures ({summary['animated']} multi-frame), {skipped} skipped, "
          f"{len(errors)} errors | {elapsed:.1f}s ({summary['textures_per_sec']:.0f}/s, {workers} workers) | "
          f"{summary['mb']:.1f} MB")
    if histogram:
        print("  presets: " + ", ".join(f"{k}={v}" for k, v in histogram.most_common()))
    for name, err in errors[:20]:
        print(f"  ERROR {name}: {err}")
    if len(errors) > 20:
        print(f"  ... {len(errors) - 20} more errors (see summary['errors'])")

    if contact_sheet_path and ok:
        make_contact_sheet(_sheet_entries(results, sources, output_dir, contact_sheet_rows), contact_sheet_path)
        print(f"  contact sheet: {contact_sheet_path}")
    return summary
