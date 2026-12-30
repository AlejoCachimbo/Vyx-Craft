"""Material rules for the Create add-ons and factory decor mods (``create_factory`` domain).

Shared materials (andesite, brass, copper, casings, train parts, glass, belts) use the
same specs as the older Create rules in ``rules_tech_space.py``.

    VYX_MODS_DIR=<mods> uv run --with pillow --with numpy --with scipy python scripts/pixlli/rules_create_factory.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import IRON, GOLD, ALUMINUM, COPPER, PLATINUM  # noqa: E402

NAMESPACES = ['railways', 'dndecor', 'createdeco', 'createcasing', 'copycats', 'bellsandwhistles', 'interiors',
              'escalated', 'create_connected', 'createadditionallogistics', 'create_factory_logistics',
              'createrailwaysnavigator', 'extra_gauges', 'create_mobile_packages', 'deployer',
              'create_central_kitchen', 'create_integrated_farming', 'create_power_loader',
              'create_aquatic_ambitions', 'sliceanddice', 'create_pattern_schematics', 'trading_floor',
              'mechanicals', 'create_mechanical_extruder', 'create_dragons_plus', 'create_enchantment_industry',
              'create_hypertube', 'create_tweaked_controllers', 'dragonlib', 'creategoggles', 'create_jetpack',
              'create']

STAGING = os.path.expanduser("~/.cache/vyx-pixlli/staging/create_factory")


# ------------------------------------------------------------------- spec helpers

def S(preset, **over):
    if isinstance(preset, dict):
        return {**preset, **over}
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.0, white=236, q=50, floor=70, mx=230):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def has(name, *words):
    return any(w in name for w in words)


LED = E(v=150, s=0.82, white=256, q=0, floor=90, mx=220)  # same lamp rule as the older Create rules
CASING = "machine_metal"
BRASS = "machine_brass"
FRAME = S("machine_metal", metal_mask="rust")
GLOW = S("emissive_lamp", emit=E(v=60, white=200, q=0, floor=110, mx=235))
CARDBOARD = S("fabric_wool", grain="mineral", grain_normal=0.30, smooth=(50, 90))
LEATHER = "leather_hide"
CLOTH = "fabric_wool"

ANDESITE = S("metal_iron", grain="mineral", smooth=(90, 145))  # create:andesite_block
ZINC = S("metal_silver", f0=ALUMINUM)
DARK = "metal_dark"
WEATHERED = S("metal_dark", grain="mineral", grain_normal=0.40, smooth=(85, 140))
# Lacquered steel: a dielectric coat, satin, with the brushed relief of the metal under it.
PAINT = S("metal_iron", f0=0, smooth=(105, 162), grain_color=0.035)
PLASTIC = S("terracotta", grain_normal=0.10, smooth=(120, 175))
POLISHED = S("stone", smooth=(70, 155), grain_normal=0.22)
WOOD = "wood_planks"
WOOD_PANEL = S("wood_planks", seams=False, merge=12)  # doors, crates, end grain: no plank gaps

_METALS = {
    "industrial_iron": "metal_iron", "weathered_iron": WEATHERED, "cast_iron": DARK, "polished_iron": "metal_iron",
    "industrial": "metal_iron", "aluminum": ZINC, "andesite": ANDESITE, "brass": "metal_brass",
    "bronze": "metal_copper", "constantan": S("metal_copper", smooth=(100, 165)), "copper": "metal_copper",
    "electrum": "metal_gold", "gold": "metal_gold", "golden": "metal_gold", "invar": "metal_iron",
    "iron": "metal_iron", "netherite": DARK, "nickel": "metal_iron", "zinc": ZINC, "steel": "metal_iron",
    "shadow_steel": DARK, "lead": DARK, "tin": ZINC, "platinum": S("metal_chrome", f0=PLATINUM),
}
_METAL_KEYS = sorted(_METALS, key=len, reverse=True)

_F0 = (("industrial", IRON), ("weathered", IRON), ("aluminum", ALUMINUM), ("andesite", IRON), ("brass", GOLD),
       ("copper", COPPER), ("electrum", GOLD), ("gold", GOLD), ("netherite", IRON), ("zinc", ALUMINUM),
       ("iron", IRON))


def metal_of(name, default=None):
    for k in _METAL_KEYS:
        if name == k or name.startswith(k + "_"):
            return _METALS[k]
    return default


def f0_of(name, default=IRON):
    return next((f for w, f in _F0 if w in name), default)


def ingot(f0=IRON, **over):
    return S("item_ingot_metal", f0=f0, **over)


def mixed_item(f0=IRON):
    return S("item_ingot_metal", f0=f0, metal_mask="neutral")


def device_item(f0=IRON):
    return S("item_magic_glow", f0=f0, metal_mask="neutral")


def glass(**over):
    return S("glass", **over)


def lit(spec, emit=LED):
    return S(spec, emit=emit)


def powered(name):
    return "unpowered" not in name and (name.endswith(("_on", "_powered", "_active")) or "_powered_" in name)


# ------------------------------------------------------------------------ railways

_GREY_PAINT = ("white", "light_gray", "gray", "black", "diorite", "tuff", "limestone", "netherite")
_WARM_PAINT = ("yellow", "orange", "brown", "ochrum", "dripstone", "granite")


def _locometal(name, color):
    if name.startswith(("paint_pitcher", "sandy_pitcher")):
        return glass()
    base = S(PAINT, smooth=(95, 150)) if color in ("netherite", "scorchia") else PAINT
    if "flywheel" in name:
        return S(PAINT, f0=IRON, metal_mask="neutral", smooth=(140, 205))
    if "iron_wrapped" in name and color not in _GREY_PAINT:  # grey bands are bare iron
        return S(PAINT, f0=IRON, metal_mask="neutral", smooth=(140, 205))
    if "wrapped" in name and "iron_wrapped" not in name and color not in _WARM_PAINT + _GREY_PAINT:
        f0 = COPPER if "copper_wrapped" in name else GOLD
        return S(PAINT, f0=f0, metal_mask="brass", smooth=(140, 205))
    return base


def _track(name):
    wood = name
    for p in ("portal_track_mip_", "portal_track_", "standard_track_mip_", "standard_track_crossing_",
              "standard_track_"):
        if wood.startswith(p):
            wood = wood[len(p):]
            break
    if wood == "tieless":
        spec = "metal_iron"
    elif wood in ("blackstone", "ender", "phantom"):
        spec = S("stone", f0=IRON, metal_mask="neutral")
    else:  # wooden sleepers, grey steel rails
        spec = S("wood_planks", f0=IRON, metal_mask="neutral", seams=False, merge=10)
    if name.startswith("portal_track"):  # the portal tint would read as grey metal
        spec = WOOD_PANEL if spec != "metal_iron" else spec
        return S(spec, emit=E(v=232, s=0.20, white=244, q=85, floor=60, mx=170))
    return spec


def _smokestack(name):
    body = name.split("_")[-1]
    if "brass" in name and body == "steel":
        return BRASS
    if body == "brass":
        return "metal_brass"
    if body == "copper":
        return "metal_copper"
    if name.startswith("copper_cap"):
        return S("metal_dark", f0=COPPER)
    return "metal_iron" if name.startswith("iron_cap") else DARK


def _railways_block(name, sub):
    if name == "invisible" or name.endswith("_overlay"):
        return None
    if sub.startswith("palettes"):
        return _locometal(name, sub.split("/")[-1])
    if sub.startswith("track/"):
        return _track(name)
    if sub.startswith("smokestack"):
        if name == "caboosestyle":
            return DARK
        return "metal_iron" if name == "diesel" else _smokestack(name)
    if sub.startswith("buffer"):
        return "machine_metal" if "buffer_" in name and sub != "buffer" else DARK
    if sub.startswith("bogeys"):
        if name in ("bogey_top", "top_invisible"):
            return WOOD
        if "belt" in name:
            return LEATHER
        if has(name, "piston_rods", "18x18", "axis", "0_8_0vg"):
            return "metal_iron"
        return CASING
    if sub == "monorail":
        if name == "monorail_portal":
            return S(CASING, emit=E(v=180, s=0.20, white=240, q=65, floor=70, mx=200))
        return BRASS if name in ("mono_casing", "monorail_bogey") else CASING
    if sub == "track_switch":
        if name == "andesite_switch_flag":
            return CLOTH
        if name == "andesite_switch_top":
            return WOOD_PANEL
        return BRASS if name == "brass_switch" else CASING
    if "window" in name:
        return glass()
    if name == "copycat_vent_visible":
        return PLASTIC
    if name == "semaphore":
        return CASING  # painted arms; the game lights the lamps itself
    if has(name, "coupler"):
        return lit(CASING)
    if name.startswith("track_switch"):
        return CASING
    if name == "flagpole":
        return DARK
    if name == "conductor_whistle":
        return "metal_brass"
    return BRASS  # fuel tanks and interfaces


def _railways_item(name, sub):
    if sub == "buffer":
        return None  # placeholder art that spells "buffer"
    if sub == "dev_caps":
        return "item_fabric"
    if sub.startswith("track"):
        if has(name, "monorail", "tieless", "create_andesite"):
            return ingot(IRON, smooth=(100, 160))
        if has(name, "blackstone", "ender", "phantom"):
            return S("item_generic", f0=IRON, metal_mask="neutral")
        return S("item_wood", f0=IRON, metal_mask="neutral")
    if "pitcher" in name:
        return "item_potion"
    if name == "paint_brush":
        return "item_tool_wood"
    if name in ("conductor_whistle", "remote_lens"):
        return S("item_ingot_metal", f0=GOLD, metal_mask="brass")
    return mixed_item()


# ------------------------------------------------------------------------- dndecor

def _stone(name):
    """Stone palettes, with the same split as create's stone_types."""
    if name.startswith("amethyst"):
        if has(name, "_brick", "_bond", "_basketweave", "_herring", "_slab"):
            return S("brick", smooth=(140, 215), blue=180)
        return S("crystal_gem", facet=0.20)  # keep the cut pattern readable under the facets
    if has(name, "_brick", "_bond", "_basketweave", "_herring"):
        return "brick"
    if has(name, "_polished", "_pillar", "_indented", "_cap"):
        return POLISHED
    if name.startswith(("basalt", "blackstone", "deepslate")):
        return "deepslate"
    if name.startswith("netherrack"):
        return "netherrack"
    if name.startswith("packed_mud"):
        return "soil_dirt"
    return "stone"


def _wood(name):
    if "leaves" in name:
        return "foliage_leaves"
    if "sapling" in name:
        return "plant_cutout"
    if "planks" in name:
        return WOOD
    if name.startswith("stripped"):
        return "wood_stripped"
    if name.endswith("_log"):
        return "wood_log"
    return WOOD_PANEL  # doors, trapdoors, log ends


def _dndecor_block(name, sub):
    if sub == "temp/stones":
        return None  # fully transparent
    if "wood_types" in sub:
        return _wood(name)
    if "stone_types" in sub:
        return _stone(name)
    if sub == "palettes":
        return glass(f0=IRON, metal_mask="neutral")
    if sub.startswith("crushing_wheels/"):
        kind = sub.split("/")[1]
        return _stone(kind)
    if sub == "millstones":
        return _stone(name)
    mat = metal_of(name)
    if sub.startswith("containers"):
        return PAINT
    if sub == "belt" or (not sub and name.startswith("belt")):
        if name.endswith("_belt_casing"):
            return BRASS if name.startswith("brass") else mat or CASING
        return LEATHER
    if sub == "lamps":
        return mat or "metal_iron"  # the lens light is added by _light_lenses
    if sub == "copper":
        if name.startswith("oxidized"):
            return S("terracotta", grain="mineral", smooth=(60, 115))
        if name.startswith(("weathered", "exposed")):
            return S("metal_copper", grain="mineral", smooth=(90, 140))
        return "metal_copper"
    if sub == "small_deepslate_tiles":
        return "brick"
    if sub in ("fan_blades", "flywheels"):
        return S(PAINT, f0=IRON, metal_mask="neutral", smooth=(140, 205))
    if sub == ".new":
        if name.startswith("red_stone"):
            return "brick"
        if name.startswith("wood_support"):
            return WOOD_PANEL
        return BRASS if name == "stepped_lever" else PLASTIC
    if sub == "temp":
        return "metal_gold"
    if sub in ("base_textures", "boilers", "bolts", "catwalks", "frontlight", "large_chains", "sheet_metals",
               "text_plates"):
        key = name[5:] if name.startswith("base_") else name
        return metal_of(key) or ("metal_iron" if sub == "base_textures" else PAINT)
    if sub:  # per-colour folders: cogwheels, girders, dark_metal, stone_metal, display boards
        return mat or PAINT
    # --- plain block/ textures
    if name.startswith("zinc"):
        return ZINC
    if name.startswith(("dark_metal", "netherite", "large_dark", "diagonal_girder", "industrial_cogwheel")):
        return DARK
    if name.startswith("wood_support"):
        return WOOD_PANEL
    if name == "breaker_switch" or name == "stepped_lever":
        return CASING if name == "breaker_switch" else BRASS
    if name == "nickel_bolt":
        return "metal_gold"
    if name.startswith("lamp"):
        return "metal_iron"
    if name.startswith(("ornate_grate", "large_girder", "metal_support", "diagonal_metal", "industrial_", "fan_",
                        "flywheel", "display", "stone_metal", "large_industrial", "small_deepslate")):
        return "brick" if name.startswith("small_deepslate") else DARK
    return mat or "metal_iron"


# ---------------------------------------------------------------------- createdeco

def _createdeco_block(name, sub):
    if name.startswith(("blank_decal", "decal_template")):
        return None
    if "bricks" in sub:
        return "brick"
    if "shipping_containers" in sub:
        return PAINT
    if sub.endswith(("decal", "decals")):
        return PLASTIC
    if sub.endswith("cage_lamp"):
        if name.startswith("light_"):
            return glass() if name.endswith("_off") else GLOW
        return metal_of(name[:-len("_lamp")], "metal_iron")
    if sub.endswith("placard"):
        return BRASS
    if "glass" in name:
        return glass()
    if name.startswith("placeholder"):
        return PAINT
    key = name
    for p in ("locked_", "ladder_"):
        if key.startswith(p):
            key = key[len(p):]
    spec = metal_of(key, "metal_copper" if name.startswith("pipes") else "metal_iron")
    if name.endswith("_overlay"):  # the bar models draw these as ordinary faces
        return S(spec, force=True)
    return spec


def _createdeco_item(name, sub):
    if name.endswith("_brick"):
        return S("item_generic", grain="fine", smooth=(70, 130))
    return ingot(f0_of(name))


# -------------------------------------------------------------------- createcasing

_CASING_MAT = {
    "andesite": CASING,
    "brass": BRASS,
    "copper": "metal_copper",
    "zinc": S("metal_silver", f0=ALUMINUM, metal_mask="rust"),  # brown wood cores stay matte
    "industrial_iron": S("metal_iron", metal_mask="rust"),
    "weathered_iron": WEATHERED,
    "railway": "metal_dark",  # create:railway_casing; the gold trim stays metal
    "shadow_steel": "metal_dark",
    "refined_radiance": S("metal_silver", metal_mask="rust"),
    "creative": FRAME,
}


def _createcasing_block(name, sub):
    if not sub:
        return FRAME
    mat = name
    for suffix in ("_connected", "_top"):
        if mat.endswith(suffix):
            mat = mat[:-len(suffix)]
    if sub in ("cogwheel", "large_cogwheel") and mat not in _CASING_MAT:
        return WOOD
    if "glass" in mat or "glass" in sub or "window" in sub:
        return glass()
    if mat == "mldeg":
        return PLASTIC
    if sub == "shaft":
        return metal_of(mat, "metal_iron")
    spec = _CASING_MAT[mat]
    if sub == "roller_metal":
        return "metal_iron"
    if sub.endswith(("_on", "_powered")):
        return lit(spec)
    return spec


def _createcasing_item(name, sub):
    if name == "recaser":
        return "item_tool_wood"
    if name == "processing_chorium":
        return "item_magic_glow"
    return ingot(f0_of(name))


# ------------------------------------------------------------------- smaller mods

def _copycats(name, sub, kind):
    if name == "identifiable_texture":
        return None  # debug grid
    if "glass" in name:
        return glass()
    if name == "copycat_base_1":
        return "metal_brass"
    if name == "copycat_base_2":
        return "metal_copper"
    return ZINC


def _bells(name, sub, kind):
    if kind == "item":
        return mixed_item()
    if sub == "cowcatchers":
        if name.startswith("polished_"):
            return POLISHED
        return metal_of(name, "metal_iron")
    if sub == "metal_rails":
        return next((_METALS[m] for m in ("andesite", "brass", "copper") if m in name), "metal_iron")
    if sub.startswith("metro"):
        return glass() if "window" in name else PAINT
    if sub == "ornate_iron_trapdoor":
        return "metal_iron"
    if name == "headlight":
        return S(CASING, emit=E(v=200, s=0.45, white=256, q=0, floor=110, mx=240))
    if name == "train_platform":
        return POLISHED
    return PAINT if "door" in name else DARK


def _interiors(name, sub, kind):
    if sub == "chair" and name != "foot":
        return CLOTH
    return WOOD_PANEL


def _escalated(name, sub, kind):
    if sub == "moving_handrail" or name.startswith("moving_handrail"):
        return LEATHER
    if name.startswith("glass"):
        return glass()
    return WOOD_PANEL if name.startswith("wooden") else CASING


def _connected(name, sub, kind):
    if kind == "item":
        if name.startswith("music_disc"):
            return S("item_generic", grain="fine", grain_normal=0.06, smooth=(150, 210))
        return S("item_ingot_metal", f0=GOLD, metal_mask="brass")
    if name.endswith("_debug"):
        return None
    if sub == "kinetic_battery":
        return lit(BRASS)
    if name.startswith(("bamboo_window", "cherry_window")):
        return WOOD_PANEL
    if "window" in name:
        return glass()
    if name == "axis_magnetic":
        return "metal_iron"
    if name == "creeper":
        return "mushroom_organic"
    if name == "dragon":
        return LEATHER
    if name == "sanding_catalyst":
        return "sand_gravel"
    if name == "seething_catalyst":
        return S("emissive_lamp", emit=E(v=200, s=0.20, white=240, q=55, floor=80, mx=210))
    if name == "electron_tube_small":
        return lit(BRASS, E(v=170, s=0.40, white=245, q=0, floor=100, mx=230))
    if name.startswith("sequenced_pulse"):
        return lit(BRASS) if "_on" in name else BRASS
    if name.startswith("inventory_"):
        return lit(BRASS) if name.endswith(("_both", "_positive", "_negative", "_on")) else BRASS
    if name.startswith(("brass_", "dashboard", "fan_catalyst", "kinetic_bridge")):
        return BRASS
    return lit(CASING) if name.endswith(("_on", "_powered")) else CASING


def _logistics(name, sub, kind):
    if kind == "item":
        return "item_armor_leather"  # ledger
    if name == "highlighted":
        return None  # white selection outline
    if name.startswith("copper"):
        return "metal_copper"
    if name.startswith("industrial_iron"):
        return "metal_iron"
    if name.startswith("weathered_iron"):
        return WEATHERED
    if name in ("core", "connected_core"):
        return WOOD_PANEL
    if name.startswith("opening"):
        return "metal_copper" if name.endswith("reversed") else CASING
    if name in ("frame", "connected_frame"):
        return BRASS if "flexible" in sub else CASING
    return BRASS  # cash register, network monitor, package accelerator


def _factory_logistics(name, sub, kind):
    if kind == "item":
        return ingot(COPPER)
    if name == "jar_inside":
        return glass()
    if name == "jarzilla":
        return LEATHER
    if name in ("chemical_tank", "factory_chemical_panel"):
        return CASING
    if "iris" in name:
        return DARK
    if name.startswith("link_"):
        return BRASS
    if name.endswith(("_powered", "_linked")):
        return lit("metal_copper")
    return "metal_copper"


def _navigator(name, sub, kind):
    if kind == "item":
        if name == "dark_metal":
            return ingot(IRON, smooth=(100, 160))
        return S("item_generic", grain="none", grain_normal=0.0, grain_color=0.0, smooth=(195, 235))
    if name in ("advanced_display_connected", "advanced_display_small_connected"):
        return None  # pure white masks that the display tints
    if sub == "penalty_anchor":
        return lit(CASING)
    if name.endswith("_back") or name == "dark_metal":
        return DARK
    if "border" in name or name in ("penalty_anchor_track_indicator", "train_station_clock"):
        return CASING
    if name in ("dial", "crn_logo"):
        return PLASTIC
    return glass()  # dark display screens


def _gauges(name, sub, kind):
    if name.startswith(("link_base_powered", "redstone_port", "rose_quartz_port", "led_panel")):
        return lit(BRASS)
    if name == "nixie_panel":
        return lit(BRASS, E(v=190, s=0.35, white=256, q=0, floor=80, mx=200))
    return BRASS  # factory panels, as create:factory_panel


def _mobile(name, sub, kind):
    if kind == "block":
        return BRASS
    return "item_fabric" if name == "mobile_packager" else S("item_ingot_metal", f0=GOLD, metal_mask="brass")


def _deployer(name, sub, kind):
    if kind == "item":
        return "item_fabric" if sub == "package" else "item_tool_wood"
    return None if name == "panel_connection_highlights" else glass()


def _kitchen(name, sub, kind):
    if name.startswith("dungeon_blaze"):
        if name == "dungeon_blaze_inert":
            return S("emissive_fire", emit=E(v=150, s=0.25, white=220, q=45, floor=60, mx=140))
        return "emissive_fire"
    if name.startswith("fiery"):
        return lit(CLOTH, E(v=190, s=0.55, white=256, q=0, floor=80, mx=200))
    return CLOTH  # chef hats


def _farming(name, sub, kind):
    if name.startswith("basket"):
        return WOOD_PANEL
    if name == "lava_fishing_net_frame":
        return "metal_gold"
    if name == "lava_fishing_net":
        return DARK  # chain mesh
    return BRASS if name == "vacuum_harvester" else CLOTH


def _loader(name, sub, kind):
    if name == "andesite_core_active":
        return lit("obsidian", E(v=55, s=0.40, white=256, q=60, floor=50, mx=150))
    if name == "andesite_core_inactive":
        return "obsidian"
    if name.startswith("core_frame"):
        return "obsidian"
    if name == "ghast":
        return LEATHER
    return BRASS if name.startswith("brass") else CASING


def _aquatic(name, sub, kind):
    if kind == "item":
        if "powder" in name:
            return S("item_generic", grain="fine", grain_normal=0.35, smooth=(60, 120))
        if "alloy" in name:
            return ingot(IRON)
        return "item_generic"
    if name.startswith(("wind", "fake_")):
        return None  # empty / white particle strips
    return "metal_copper" if name == "mechanical_conduit" else S("metal_silver", f0=IRON)


def _slicedice(name, sub, kind):
    if sub == "fluid":
        return "fluid_water"
    return "metal_iron" if name in ("slicer_head", "sprinkler_grid") else "metal_copper"


def _schematics(name, sub, kind):
    return "item_fabric"


def _trading(name, sub, kind):
    return CASING


def _mechanicals(name, sub, kind):
    return "item_fabric" if kind == "item" else _wood(name)


def _extruder(name, sub, kind):
    return BRASS if name.startswith("brass") else CASING


def _dragons(name, sub, kind):
    if kind == "item":
        if sub == "package":
            return "item_fabric"
        if "template" in name:
            return "item_generic"
        return None if name.endswith("_overlay") else mixed_item()
    return CASING if name == "fluid_hatch_open" else "metal_copper"


def _enchanting(name, sub, kind):
    if kind == "item":
        if "cake" in name:
            return "item_food"
        if name == "blazes_enchanting_handbook":
            return "item_armor_leather"
        if name.endswith("essence_bucket") or name in ("experience_bucket", "infused_dragon_breath_bucket"):
            return device_item()
        return "item_magic_glow"  # templates, xp nugget
    if name == "super_experience_block" or name == "experience_hatch_open":
        return "emissive_crystal"
    if name == "experience_lantern_bulb":
        return "emissive_lamp"
    if name == "ender_woven_bag_light":
        return lit("leather_hide", E(v=80, s=0.30, white=240, q=0, floor=80, mx=180))
    if name.startswith("forger_hat"):
        return LEATHER
    if "hat" in name and "hatch" not in name:
        return CLOTH
    if name.startswith("ender_woven"):
        return LEATHER
    if name.startswith("gem_cutter"):
        return "emissive_crystal" if name.endswith("powered") else "crystal_gem"
    if name.startswith(("brass_bookshelf", "blaze_enchanter")):
        return BRASS
    if name == "creative_bookshelf":
        return FRAME
    if name.startswith("affix"):
        return lit(BRASS, E(v=200, s=0.20, white=240, q=70, floor=80, mx=200)) if name.endswith("powered") else BRASS
    return "metal_copper"


def _hypertube(name, sub, kind):
    if kind == "item":
        return mixed_item()
    if name == "cogwheel":
        return WOOD
    if name.startswith("direction_signal") or name == "tube_red_led":
        return S("emissive_lamp", emit=E(v=110, s=0.60, white=256, q=0, floor=100, mx=220))
    if name in ("hypertube", "middle_tube", "tube_base_glass", "tube_base_glass_2", "tube_red_led_off"):
        return glass()
    if name == "tube_red_stop":
        return PLASTIC
    if name.startswith("redstone_detector"):
        return lit(CASING) if name.endswith("_active") else CASING
    return lit(BRASS) if name.endswith("_active") else BRASS


def _tweaked(name, sub, kind):
    return device_item() if name.endswith("_powered") else mixed_item()


def _dragonlib(name, sub, kind):
    return None  # library logo and a plain white tint texture


def _goggles(name, sub, kind):
    if kind == "block":
        if name.startswith("diamond"):
            return S("crystal_gem", facet=0.22)
        if name.startswith(("armored", "netherite")):  # brown harness straps stay matte
            return S(metal_of(name, "metal_iron"), metal_mask="rust")
        return metal_of(name, "metal_iron")
    if name.endswith("_overlay"):
        return None
    if "template" in name:
        return "item_generic"
    if name == "modifier_remover":
        return "item_tool_wood"
    if name == "module_goggle_unit":
        return device_item()
    if "leather" in name or "turtle" in name:
        return "item_armor_leather"
    if "cardboard" in name:
        return "item_fabric"
    if "diamond" in name:
        return "item_gem"
    if name == "goggle":
        return ingot(GOLD)
    f0 = COPPER if name == "goggle_diving_helmet" else GOLD if "golden" in name else IRON
    return S("item_armor_metal", f0=f0)


def _jetpack(name, sub, kind):
    return S(DARK, metal_mask="rust") if name.startswith("netherite") else BRASS


def _create(name, sub, kind):
    """Only what the older Create run did not cover."""
    if sub == "seat":
        return CLOTH
    if sub == "armor":
        if name.startswith("cardboard"):
            return CARDBOARD
        return "metal_copper" if name.startswith("copper") else DARK
    return None  # tint / selection masks in special/, overlays


_PAIRS = {
    "railways": (_railways_block, _railways_item),
    "dndecor": (_dndecor_block, lambda name, sub: "item_armor_leather"),  # belt connector
    "createdeco": (_createdeco_block, _createdeco_item),
    "createcasing": (_createcasing_block, _createcasing_item),
}

_SINGLE = {
    "copycats": _copycats, "bellsandwhistles": _bells, "interiors": _interiors, "escalated": _escalated,
    "create_connected": _connected, "createadditionallogistics": _logistics,
    "create_factory_logistics": _factory_logistics, "createrailwaysnavigator": _navigator,
    "extra_gauges": _gauges, "create_mobile_packages": _mobile, "deployer": _deployer,
    "create_central_kitchen": _kitchen, "create_integrated_farming": _farming, "create_power_loader": _loader,
    "create_aquatic_ambitions": _aquatic, "sliceanddice": _slicedice, "create_pattern_schematics": _schematics,
    "trading_floor": _trading, "mechanicals": _mechanicals, "create_mechanical_extruder": _extruder,
    "create_dragons_plus": _dragons, "create_enchantment_industry": _enchanting, "create_hypertube": _hypertube,
    "create_tweaked_controllers": _tweaked, "dragonlib": _dragonlib, "creategoggles": _goggles,
    "create_jetpack": _jetpack, "create": _create,
}


def classify(namespace, rel_path, kind):
    """``rel_path`` is relative to textures/, e.g. "block/brass_casing.png"."""
    parts = rel_path[:-4].split("/")
    name, sub = parts[-1].lower(), "/".join(parts[1:-1]).lower()
    if namespace in _PAIRS:
        return _PAIRS[namespace][kind == "item"](name, sub)
    if namespace in _SINGLE:
        return _SINGLE[namespace](name, sub, kind)
    return engine.classify_default(namespace, rel_path, kind)


def _light_lenses(output_dir):
    """Decor lamps share one lens layout across all frame metals, and frame highlights are brighter
    than the lens, so no colour threshold can separate them. Mark the four 4x4 lenses by position:
    glass instead of metal on every lamp, emissive on the lit ones."""
    root = os.path.join(output_dir, "assets/dndecor/textures/block")
    paths = [os.path.join(root, f) for f in ("lamp.png", "lamp_lit.png")]
    folder = os.path.join(root, "lamps")
    paths += [os.path.join(folder, f) for f in sorted(os.listdir(folder))
              if f.endswith(".png") and not f.endswith(("_n.png", "_s.png"))]
    for path in paths:
        with Image.open(path) as im:
            value = np.asarray(im.convert("RGB")).max(-1).astype(np.float32)
        with Image.open(path[:-4] + "_s.png") as im:
            spec = np.array(im.convert("RGBA"))
        h, w = value.shape
        yy, xx = np.mgrid[0:h, 0:w]
        px = w // 16  # output pixels per source pixel
        lens = np.isin((xx // px) % 8, range(2, 6)) & np.isin((yy // px) % 8, range(2, 6))
        spec[lens, 0] = 215
        spec[lens, 1] = 0
        if path.endswith("_lit.png"):
            glow = np.clip(np.rint((value - 150) / 105 * 150 + 90), 1, 240)
            spec[lens, 3] = glow[lens].astype(np.uint8)
        Image.fromarray(spec, "RGBA").save(path[:-4] + "_s.png", "PNG", compress_level=6)


def run(output_dir=STAGING, max_workers=3, contact_sheet_path=None):
    summary = engine.process_domain("create_factory", NAMESPACES, output_dir, classifier=classify,
                                    max_workers=max_workers, contact_sheet_path=contact_sheet_path,
                                    contact_sheet_rows=40)
    if os.path.isdir(os.path.join(output_dir, "assets/dndecor/textures/block/lamps")):
        _light_lenses(output_dir)
    return summary


if __name__ == "__main__":
    summary = run(contact_sheet_path=os.path.expanduser("~/.cache/vyx-pixlli/try_create_factory/sheet_all.png"))
    sys.exit(1 if summary["errors"] else 0)
