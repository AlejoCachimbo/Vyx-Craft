"""Pixlli LabPBR material rules for the ``realms_food`` domain.

DivineRPG, the Farmer's Delight add-ons (Twilight, Ars, Aether's, Undergarden,
Eternal Starlight), the pack's own medallions (vyx) and what is still missing of
twilightforest, species, silentgear and mod-added minecraft textures.

Rules are matched against the path below textures/ without ".png"; the first
match wins. A texture no rule claims goes to the engine's ``classify_default``.

Run:  VYX_MODS_DIR=... uv run --with pillow --with numpy --with scipy \
          python scripts/pixlli/rules_realms_food.py
"""

from __future__ import annotations

import os
import re
import sys

import numpy as np
from scipy import ndimage

try:
    from . import pixlli_engine as E
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as E

from pixlli_engine import ALUMINUM, COPPER, GOLD, IRON, PLATINUM, SILVER  # noqa: E402

NAMESPACES = ["divinerpg", "twilightdelight", "arsdelight", "aethersdelight", "undergardendelight",
              "eternal_starlight_delight", "vyx", "twilightforest", "species", "silentgear", "minecraft"]
DOMAIN = "realms_food"
DEFAULT_OUTPUT = os.path.expanduser("~/.cache/vyx-pixlli/staging/realms_food")
DEFAULT_SHEET = os.path.expanduser("~/.cache/vyx-pixlli/try_realms_food/sheet.png")

SKIP = object()

# "frame": the square border of an ascendant sigil (it sits inside a soft halo, so "rim" misses it).
# "rim": only the outer ring of a medallion (two native pixels from the silhouette) is metal;
# the icon on the dark disc stays enamel. Added here so the shared engine file stays as is.
if not getattr(E, "_realms_food_rim", False):
    _engine_metal_mask = E._metal_mask

    def _metal_mask(frame, mode):
        if mode == "frame":
            h, w = frame.shape[:2]
            ring = np.zeros((h, w), bool)
            y0, y1, x0, x1 = h // 8, h - h // 8, w // 8, w - w // 8
            ring[y0:y1, x0:x1] = True
            ring[y0 + 1:y1 - 1, x0 + 1:x1 - 1] = False
            _, _, val = E._hsv(frame[..., :3].astype(np.float32))
            return ring & (val > 70), None
        if mode != "rim":
            return _engine_metal_mask(frame, mode)
        solid = np.pad(frame[..., 3] > 200, 1)
        inner = ndimage.binary_erosion(solid, iterations=2)
        _, _, val = E._hsv(frame[..., :3].astype(np.float32))
        return (solid & ~inner)[1:-1, 1:-1] & (val > 70), None

    E._metal_mask = _metal_mask
    E._realms_food_rim = True


# ------------------------------------------------------------------ spec helpers

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def glow(v=150, s=0.30, white=236, q=0, floor=60, mx=190):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


def lit(preset, v=150, s=0.30, white=236, q=0, floor=60, mx=190, **over):
    return S(preset, emit=glow(v, s, white, q, floor, mx), **over)


def ore(vein="ore_gem", f0=0, host=None, emit=None):
    spec = {"preset": vein}
    if f0:
        spec["f0"] = f0
    if host:
        spec["host"] = host
    if emit:
        spec["emit"] = emit
    return spec


# ground and rock: low bevel and crevice so large surfaces show no block grid
STONE = "stone"
POLISHED = S("stone", smooth=(90, 165), grain_normal=0.18, grain_color=0.055)
ICY_STONE = S("stone", smooth=(120, 195), grain_color=0.05, blue=30)
BRICK = "brick"
GLOSSY_BRICK = S("brick", mortar=False, merge=11, smooth=(80, 170), grain_color=0.05)
PALE_BRICK = S("brick", smooth=(70, 145), grain_color=0.05)
OBSIDIAN = S("obsidian", bevel=0.38)
DIRT = S("soil_dirt", bevel=0.36, crevice=0.10, level=0.16, ao=30, pom=20)
GRASS = S("grass_top", bevel=0.32, crevice=0.09, ao=26, pom=18)
SAND = S("sand_gravel", bevel=0.30, crevice=0.08)
GRAVEL = "sand_gravel"
SNOW = "snow"
ICE = "ice_packed"
# wood and plants
LOG = "wood_log"
LOG_TOP = S("wood_log", grain="mineral", grain_normal=0.30)
STRIPPED = "wood_stripped"
PLANKS = "wood_planks"
BOARDS = S("wood_planks", seams=False, merge=12)
LEAVES = S("foliage_leaves", bevel=0.36, crevice=0.11)
PLANT = "plant_cutout"
GLOW_PLANT = lit("plant_cutout", v=200, s=0.25, white=240, floor=40, mx=130)
FUNGUS = "mushroom_organic"
WOOL = "fabric_wool"
STRAW = S("fabric_wool", grain="wood_v", grain_normal=0.35, smooth=(35, 80))
BONE = "bone_fossil"
FLESH = S("mushroom_organic", smooth=(110, 175), blue=110)
# food placed as a block
FOOD_BLOCK = S("mushroom_organic", grain_normal=0.24, grain_color=0.05, smooth=(70, 140), blue=80, crevice=0.10)
JELLY = S("slime_gel", smooth=(195, 240))
CANDY = S("terracotta", merge=10, grain_color=0.025, grain_normal=0.10, smooth=(175, 230), blue=40)
CHEESE = S("mushroom_organic", grain="cells", grain_normal=0.22, smooth=(80, 140))
# light and magic
FIRE = "emissive_fire"
DARK_FIRE = lit("emissive_fire", v=60, s=0.3, white=256, floor=70, mx=170)
LAMP = lit("emissive_lamp", v=170, s=0.22, white=232, floor=80, mx=235)
MAGIC_STONE = lit("magic_stone_glow", v=170, s=0.45, white=240, floor=55, mx=170, q=65)
CRYSTAL = "crystal_gem"
CRYSTAL_BLOCK = S("crystal_gem", facet=0.28, smooth=(150, 215))
PORTAL = lit("magic_stone_glow", v=90, s=0.20, white=200, q=30, floor=90, mx=225, smooth=(170, 235), blue=200)
BEAM = lit("emissive_fire", v=150, s=0.30, white=250, floor=130, mx=240, grain="none")
GLASS = "glass"
STAINED = "stained_glass"
FLUID = "fluid_water"
# furniture and machines
MACHINE = "machine_metal"
GOLD_MACHINE = S("machine_brass", f0=GOLD)
CARD = S("item_potion", merge=8, bevel=0.22, crevice=0.06, highlight=0.025, grain_color=0.015, smooth=(120, 175),
         blue=0)


def metal_block(f0, **over):
    return S("metal_iron" if f0 == IRON else "metal_gold", f0=f0, **over)


RAW_METAL = S("metal_iron", grain="mineral", grain_normal=0.45, grain_color=0.08, merge=8, smooth=(90, 150))


# --------------------------------------------------------------------- items

I_WOOD = "item_wood"
I_FOOD = "item_food"
I_GLAZE = S("item_food", smooth=(160, 220), grain_color=0.035, grain_normal=0.10, blue=60)
I_RAW = S("item_food", smooth=(110, 180), blue=110)
I_DRINK = "item_potion"
I_FABRIC = "item_fabric"
I_LEATHER = "item_armor_leather"
I_FUR = S("item_fabric", grain="organic", grain_normal=0.55, grain_color=0.09, merge=7, smooth=(35, 85))
I_GEM = S("item_gem", facet=0.40)
I_PEARL = S("item_potion", smooth=(190, 240), blue=60)
I_MAGIC = lit("item_magic_glow", v=180, s=0.35, white=240, q=60, floor=45, mx=160)
I_DUST = S("item_generic", grain="fine", grain_normal=0.55, grain_color=0.09)
I_BONE = S("item_generic", grain="mineral", merge=12, smooth=(85, 150), blue=12)
I_STONE = S("item_generic", grain="mineral", grain_normal=0.30, smooth=(60, 125))
I_EGG = S("item_food", grain_normal=0.18, smooth=(95, 150), blue=60)
I_PAPER = S("item_fabric", grain="fine", grain_normal=0.18, grain_color=0.04)


def i_metal(f0=IRON, **over):
    return S("item_ingot_metal", f0=f0, **over)


def i_raw_metal(f0=IRON):
    return S("item_ingot_metal", f0=f0, grain="mineral", grain_normal=0.40, grain_color=0.08, smooth=(95, 160))


# -------------------------------------------------------------- gear materials
CLEAR_GEM = dict(facet=0.16, grain="none", grain_normal=0.0, grain_color=0.0, merge=13)
# kind "metal": ingot gear; "gem": crystal gear; others have their own look.

_METAL = {
    "arlemite": IRON, "realmite": GOLD, "elite_realmite": GOLD, "rupee": IRON, "blue_rupee": IRON,
    "gray_rupee": IRON, "green_rupee": IRON, "red_rupee": IRON, "yellow_rupee": GOLD, "torridite": IRON,
    "oxdrite": COPPER, "shadow": IRON, "corrupted": IRON, "terran": IRON, "aquastrive": IRON, "aquatic": IRON,
    "divine": GOLD, "ender": IRON, "blue_ender": IRON, "gray_ender": IRON, "green_ender": IRON,
    "red_ender": IRON, "yellow_ender": IRON, "angelic": SILVER, "korma": IRON, "vemos": IRON, "inferno": IRON,
    "demonized": IRON, "tormented": IRON, "finished": IRON, "glistening": IRON, "skythern": SILVER,
    "mortum": IRON, "bedrock": IRON, "black_ender": IRON,
}
_GEM = {"apalachia", "eden", "wildwood", "halite", "awakened_halite", "bloodgem", "frozen", "diamond"}
_SOFT = {
    "santa": I_FABRIC, "seng_fur": I_FUR, "seng_fur_alt": I_FUR, "degraded": I_LEATHER,
    "kraken": S("item_armor_leather", grain_normal=0.42, smooth=(130, 195), blue=40),
    "skeleman": I_BONE, "wither_reaper": S("item_generic", grain="mineral", smooth=(70, 130), blue=0),
    "jack_o_man": S("item_food", smooth=(75, 140), blue=50),
    "jungle": S("item_generic", grain="organic", grain_normal=0.35, smooth=(70, 135), blue=30),
}
_DREAM = "amthirmis|arksiane|cermile|darven|heliosis|karos|pardimal|quadrotic|teaker"

_SWORDISH = (r"sword|blade|saber|sabre|sabore|rapier|knife|dagger|claw|backsword|slicer|trident|anchor|disk|"
             r"dissipator|shuriken|snowslash|sandslash")
_TOOLISH = (r"pickaxe|shickaxe|axe|shovel|hoe|maul|hammer|rockmaul|scythe|bow_[0-3]|bow|cannon|phaser|blitz|"
            r"blaster|staff|hook|hook_extended|reflector|attractor")
_ARMOR_PIECE = r"helmet|chestplate|leggings|boots|hood|mask"

# guns, bows and staves of DivineRPG that carry no gear word
_NAMED_WEAPONS = {
    "la_vekor": IRON, "livicia_sword": GOLD, "maelstrom": None, "massivence": IRON, "meteor_mash": IRON,
    "vile_storm": IRON, "death_bringer": IRON, "ghostbane": IRON, "everbright": IRON, "everlight": GOLD,
    "evernight": IRON, "eversight": IRON, "flaming_fury": IRON, "golden_fury": GOLD, "frossivence": IRON,
    "palavence": GOLD, "icicle_bane": IRON, "limiter": IRON, "booster": IRON, "horde_horn": None,
    "aquaton": IRON, "captains_sparkler": IRON, "arlemite_stabber": IRON, "ender_scepter": IRON,
    "divine_accumulator": GOLD, "terran_shifter": IRON, "everfright_0": IRON, "everfright_1": IRON,
    "everfright_2": IRON, "everfright_3": IRON,
}


def _gear_set(name):
    """Longest gear-material prefix of an item or armor name."""
    best = ""
    for key in list(_METAL) + list(_GEM) + list(_SOFT):
        if (name == key or name.startswith(key + "_")) and len(key) > len(best):
            best = key
    return best


def _gear(piece, mat):
    """piece: sword | tool | armor. mat: a gear-set name."""
    if mat in _GEM:
        if piece == "armor":
            return S("item_gem", facet=0.24, smooth=(160, 220), blue=0)
        return S("item_sword_gem", **CLEAR_GEM)
    if mat in _SOFT:
        return _SOFT[mat]
    preset = {"sword": "item_sword_metal", "tool": "item_tool_metal", "armor": "item_armor_metal"}[piece]
    f0 = _METAL.get(mat, IRON)
    spec = {"preset": preset, "f0": f0}
    if mat in ("bedrock", "shadow", "mortum", "gray_ender"):
        spec.update(smooth=(95, 165), grain_color=0.07)
    return spec


def _divine_item(name):
    m = re.fullmatch(r"(.+)_(" + _ARMOR_PIECE + r")", name)
    if m:
        return _gear("armor", _gear_set(name) or m.group(1))
    # dream weapon sets and dream gear
    m = re.fullmatch(r"(" + _DREAM + r")_(\w+)", name)
    if m:
        part = m.group(2)
        if part == "lump":
            return I_GEM
        if part == "staff":
            return S("item_sword_metal", f0=IRON, emit=glow(v=200, s=0.5, white=250, floor=40, mx=130))
        return S("item_sword_metal", f0=IRON)
    if name in _NAMED_WEAPONS:
        f0 = _NAMED_WEAPONS[name]
        if name == "maelstrom":
            return I_PAPER
        if f0 is None:
            return I_BONE
        return S("item_sword_metal", f0=f0)
    if re.fullmatch(r"staff_template|\w+_template", name):
        return I_STONE
    if re.search(r"spawn_egg$", name) or name.endswith("_egg"):
        return I_EGG
    if name.startswith("serenade") or name.startswith("sound_of"):
        return S("item_wood", grain="fine", grain_normal=0.10, smooth=(130, 195))
    if re.search(r"_arrow$", name):
        if re.match(r"(inferno|soulfire|fury|ender|snowstorm|icicle|ever)_", name):
            return S("item_tool_metal", f0=IRON, emit=glow(v=210, s=0.55, white=250, floor=40, mx=120))
        return S("item_tool_metal", f0=IRON)
    if re.search(r"(^|_)(bow_[0-3])$", name):
        mat = _gear_set(name)
        if name.startswith("hunter"):
            return I_WOOD
        return _gear("tool", mat) if mat else S("item_tool_metal", f0=IRON)
    if name.startswith("meriks_missile"):
        return i_metal(IRON, metal_mask="neutral")
    if name.startswith("frozen_clock") or name.endswith("_clock"):
        return GOLD_ITEM_CLOCK
    if re.search(r"(^|_)(" + _SWORDISH + r")$", name):
        mat = _gear_set(name)
        if mat:
            return _gear("sword", mat)
        if re.match(r"(glacier|glacial|icine|frost|icicle)", name):
            return S("item_sword_gem", **CLEAR_GEM)
        if re.match(r"(slime)", name):
            return S("item_sword_gem", facet=0.0, smooth=(190, 240), blue=200)
        if re.match(r"(sabear|shark|liopleurodon)", name):
            return S("item_sword_metal", f0=0, grain="mineral", smooth=(90, 155))
        if re.match(r"(molten|scorching|soulfire|inferno)", name):
            return S("item_sword_metal", f0=IRON, emit=glow(v=225, s=0.6, white=252, floor=40, mx=130))
        return S("item_sword_metal", f0=IRON)
    if re.search(r"(^|_)(" + _TOOLISH + r")$", name):
        mat = _gear_set(name)
        if mat:
            return _gear("tool", mat)
        return S("item_tool_metal", f0=IRON)
    if re.search(r"(sign|hanging_sign|door)$", name):
        if name in ("steel_door", "barred_door"):
            return i_metal(IRON, metal_mask="neutral")
        if name in ("soul_stone_door", "ancient_brick_door", "degraded_brick_door"):
            return I_STONE
        if name == "soul_sludge_door":
            return I_DUST
        return I_WOOD
    return None


GOLD_ITEM_CLOCK = S("item_ingot_metal", f0=GOLD, metal_mask="brass")

_DIVINE_ITEMS = [
    (r"^(acid|weak_arcana_potion|strong_arcana_potion|egg_nog|smoldering_tar_bucket)$", I_DRINK),
    (r"_bucket$", i_metal(IRON, metal_mask="neutral")),
    (r"^(inserter_minecart)$", i_metal(IRON, metal_mask="neutral")),
    (r"^(advanced_mushroom_stew|bacon|cooked_bacon|boiled_egg|chicken_dinner|chocolate_log|donut|dream_cake|"
     r"dream_carrot|dream_melon|dream_pie|dream_sweets|dream_sours|empowered_meat|enriched_magic_meat|"
     r"magic_meat|fruit_cake|hot_pumpkin_pie|honeychunk|seng_steak|wolpertinger_steak|forbidden_fruit|"
     r"experienced_cori_heart)$", I_FOOD),
    (r"^(raw_(empowered|seng|wolpertinger)_meat|cauldron_flesh|blubber)$", I_RAW),
    (r"^(peppermints|snow_cones)$", I_GLAZE),
    (r"^cheese$", S("item_food", grain="cells", grain_normal=0.22)),
    (r"(_seeds|^tomato|^pinfly|^lamona|^marsine|^moonbulb|^veilo|^firestock|^hitchak|^duncap|^white_mushroom|"
     r"^winterberry|^aquamarine_seeds|_glowbone|^firefly|^sky_flower|^honeysuckle|_sapling)$", I_FOOD),
    (r"(_pearls)$", I_PEARL),
    (r"^(aqua_ball|orb_of_light|snow_globe|call_of_the_watcher|legendary_ender_eye|cyclops_eye|purple_blaze)$",
     S("item_potion", smooth=(200, 245), emit=glow(v=225, s=0.4, white=252, floor=30, mx=110))),
    (r"^(oxdrite|arlemite|realmite|rupee|torridite)_(ingot|nugget)$", None),  # by F0 below
    (r"^(aquatic|hellstone)_ingot$", i_metal(IRON)),
    (r"^shadow_(bar|coins)$", i_metal(IRON, smooth=(100, 170))),
    (r"^dungeon_tokens$", I_GEM),
    (r"^raw_(rupee|arlemite|torridite)$|^crushed_raw_(rupee|arlemite|torridite)$", i_raw_metal(IRON)),
    (r"^(raw|crushed_raw)_realmite$", i_raw_metal(GOLD)),
    (r"^(raw|crushed_raw)_oxdrite$", i_raw_metal(COPPER)),
    (r"_dust$|^(anthracite|rock_chunks)$", I_DUST),
    (r"^(sludge|soul|degraded|ancient)_key$", i_metal(IRON)),
    (r"^(miners_amulet|band_of_lheiva_hunting)$", GOLD_ITEM_CLOCK),
    (r"(_pouch)$", I_LEATHER),
    (r"^(kraken_skin|kraken_scale)$", S("item_armor_leather", grain_normal=0.42, smooth=(120, 190))),
    (r"^(sabear_fur|seng_fur)$", I_FUR),
    (r"(_tooth|_teeth|_fin|_skull|_horn)$|^horde_horn$", I_BONE),
    (r"^(wizards_book|md_red_stains_on_the_bluest_snow|md_destiny)$", I_PAPER),
    (r"^(acceleron|collector|heat_pack|healing_stone|teleportation_star|snowflake|starlight)$", I_MAGIC),
    (r"^(dream_flint)$|_stone$", S("item_gem", facet=0.30, smooth=(120, 190), blue=0)),
    (r"_(soul|heart)$|^(infernal_flame|fury_fire|frostking_sword_core)$", I_MAGIC),
    (r"(crystal|_gem|_chunk|_fragments|_shards|_sparkles|fragments)$|^(arcanium|aquamarine|bloodgem|olivine|"
     r"pure_aquatic_pellets|aquatic_pellets|enderice|ice_shards|piece_of_raw_arcanium|densos_crystal)$", I_GEM),
    (r"^(base_spawn_crystal)$", I_GEM),
    (r"^aquatic_blaze_rod$", I_MAGIC),
    (r"^dungeon_air$", I_STONE),
    (r"^(corrupted_bullet|grenade)$", i_metal(IRON)),
    (r"^glacial_wall_totem$", I_GEM),
    (r"^watching_eye$", I_PEARL),
    (r"^nightmare_bed$", I_FABRIC),
]

_DIVINE_INGOT_F0 = {"oxdrite": COPPER, "arlemite": IRON, "realmite": GOLD, "rupee": IRON, "torridite": IRON}


# -------------------------------------------------------------- divinerpg blocks

_DIVINE_BLOCKS = [
    (r"^ayeraco_spawn$", CARD),
    # ores (before the word rules)
    (r"^(andesite_)?realmite_ore(_deepslate)?$", "REALMITE_ORE"),
    (r"^arlemite_ore(_deepslate)?$", "ARLEMITE_ORE"),
    (r"^fire_crystal$|^firelight$", lit("crystal_gem", v=200, s=0.4, white=245, floor=35, mx=110, facet=0.25)),
    (r"^evergrass_top$", GRASS),
    (r"^evergrass_side$", DIRT),
    (r"^thermal_vent$", STONE),
    (r"^(dark|light)_degraded_brick$", GLOSSY_BRICK),
    (r"^rupee_ore(_deepslate)?$", "RUPEE_ORE"),
    (r"^oxdrite_ore$", ore("ore_metal", COPPER)),
    (r"^torridite_ore$", ore("ore_metal", IRON, emit=glow(v=230, s=0.4, white=250, floor=40, mx=110))),
    (r"^mortum_ore$", ore("ore_metal", IRON)),
    (r"^anthracite_ore$", ore("ore_gem")),
    (r"^(scorchalt_eden_ore|twilight_eden_ore)$|_ore$", ore("ore_gem")),
    # doors and trapdoors
    (r"^(steel|barred)_door", MACHINE),
    (r"^(ancient_brick|degraded_brick)_door", BRICK),
    (r"^soul_stone_door", STONE),
    (r"^soul_sludge_door", DIRT),
    (r"_(door_top|door_bottom|trapdoor)$", BOARDS),
    # wood families
    (r"^stripped_\w+_log_top$", LOG_TOP),
    (r"^stripped_\w+_log_side$", STRIPPED),
    (r"_log_top$", LOG_TOP),
    (r"_log_side$", LOG),
    (r"_planks$|^plank_design$", PLANKS),
    (r"^(snowy_cozybark_leaves)$|_leaves$", LEAVES),
    (r"_sapling$", PLANT),
    (r"^shiverspine_ladder$", BOARDS),
    (r"^arcanite_ladder$", S("machine_metal", f0=IRON, metal_mask="all")),
    (r"^dungeon_bookshelf\d?$|^workshop_bookcase$", BOARDS),
    (r"^(crate)$", BOARDS),
    (r"^oxcrate$", S("machine_metal", f0=COPPER, metal_mask="all", smooth=(80, 150))),
    # ground
    (r"_grass_top_overlay$|_grass_side_overlay$", S("grass_top", force=True, bevel=0.30, crevice=0.08)),
    (r"_grass_top$|^ray_grass$|^brittle_moss$|_moss$", GRASS),
    (r"_grass_side$|^scorchgrass$", DIRT),
    (r"_dirt$|^scorchdirt$|^soul_sludge$", DIRT),
    (r"^arcanium_rich_sand$", lit("sand_gravel", v=170, s=0.4, white=235, floor=40, mx=120, bevel=0.30)),
    (r"_sand$", SAND),
    (r"_gravel$|^raked_frozen_gravel\w*$", GRAVEL),
    (r"^suspicious_frozen_gravel_bricks$|^frozen_gravel_bricks$", ICY_STONE),
    # metal and gem storage blocks
    (r"^raw_arlemite_block$|^raw_torridite_block$|^raw_rupee_block$", RAW_METAL),
    (r"^raw_realmite_block$", S("metal_gold", grain="mineral", grain_normal=0.45, merge=8, smooth=(90, 150))),
    (r"^raw_oxdrite_block$", S("metal_copper", grain="mineral", grain_normal=0.45, merge=8, smooth=(80, 150))),
    (r"^raw_arcanium$", CRYSTAL_BLOCK),
    (r"^(arlemite|rupee|torridite)_block$", metal_block(IRON)),
    (r"^realmite_block$", metal_block(GOLD)),
    (r"^oxdrite_block$", S("metal_copper")),
    (r"^cut_oxdrite$", S("metal_copper", grain_color=0.06)),
    (r"^arcanium_block$|^arcanium_metal(_top)?$", metal_block(IRON)),
    (r"^(apalachia|eden|wildwood|skythern|mortum|bloodgem|olivine)_block$", CRYSTAL_BLOCK),
    (r"^budding_\w+$|^olivine_cluster$", CRYSTAL),
    (r"^(black|blue|cyan|green|magenta|orange|purple|red|yellow)_steel$|^steel$", metal_block(IRON)),
    (r"^shadow_block$", metal_block(IRON, smooth=(90, 150))),
    (r"^metal_caging$", MACHINE),
    (r"^iron_bricks$", S("metal_iron", mortar=False, smooth=(100, 160))),
    (r"^gold_bricks$", S("metal_gold", smooth=(120, 175))),
    (r"^diamond_bricks$", GLOSSY_BRICK),
    (r"^gilded_bricks$", S("machine_brass", f0=GOLD)),
    # light
    (r"^dream_lamp$", STONE),
    (r"^dream_lamp_on$", lit("emissive_lamp", v=180, s=0.35, white=240, floor=90, mx=240)),
    (r"^oxdrite_lamp0$", S("metal_copper")),
    (r"^oxdrite_lamp\d+$", lit("emissive_lamp", v=232, s=0.0, white=232, floor=110, mx=235, f0=COPPER)),
    (r"^capacitor0$", S("machine_metal", f0=COPPER, metal_mask="rust")),
    (r"^capacitor\d$", lit("emissive_lamp", v=190, s=0.55, white=256, floor=70, mx=200)),
    (r"^(milky_lamp|dungeon_lamp|heliotic_beam)$", lit("emissive_lamp", v=220, s=0.0, white=225, floor=80, mx=220)),
    (r"_lamp$|^cell_lamp$|^elevantium$", LAMP),
    (r"^slime_light$", "slime_gel"),
    (r"^slime_light_on$", lit("slime_gel", v=150, s=0.4, floor=90, mx=220)),
    (r"_fairy_lights$", lit("emissive_lamp", v=190, s=0.4, white=235, floor=90, mx=235)),
    (r"_fence_on$", lit("magic_stone_glow", v=150, s=0.35, white=235, floor=70, mx=190, smooth=(150, 210))),
    (r"_fence$", S("machine_metal", smooth=(110, 170))),
    (r"^(dark|star)_bridge_on$", lit("magic_stone_glow", v=170, s=0.3, white=235, floor=60, mx=170)),
    (r"^(dark|star)_bridge$", STONE),
    (r"^beam_\w+$", BEAM),
    (r"_torch$", lit("item_wood", v=190, s=0.25, white=215, floor=110, mx=245)),
    (r"^mortum_embers_\d$", DARK_FIRE),
    (r"(flame|fire)_\d$|^hellfire_\d$", FIRE),
    (r"_furnace_front_on$", "FURNACE_ON"),
    (r"^whitefire_furnace|^milk_stone$", S("stone", smooth=(95, 165))),
    (r"_furnace_(front_off|side|top)$", STONE),
    # portals, rifts, glass
    (r"_portal$|^gateway$|_rift_full$", PORTAL),
    (r"^arcana_portal_frame", MAGIC_STONE),
    (r"^stained_glass\d?$", STAINED),
    (r"^(smooth|frosted)_glass$", GLASS),
    (r"^frosted_allure", S("stained_glass", smooth=(190, 235))),
    (r"_candy_cane$", CANDY),
    # ice and snow
    (r"^icicle_", S("ice_packed", facet=0.10, merge=16)),
    (r"^(snow_bricks|frozen_bricks|icy_bricks)$", ICY_STONE),
    (r"^runic_icy_bricks\d?$", lit("magic_stone_glow", v=245, s=0.0, white=250, floor=40, mx=110, smooth=(130, 200))),
    (r"^(frozen_stone|cobbled_frozen_stone|icy_stone|glaciline)$", ICY_STONE),
    (r"^snowy_moss$", SNOW),
    # liquids
    (r"^liquid_tar_", S("fluid_water", smooth=(230, 250))),
    (r"^lunic_acid$", lit("fluid_water", v=170, s=0.4, white=235, floor=40, mx=120)),
    (r"^bacterial_acid$", "slime_gel"),
    # pumpkins
    (r"^(ender|ender_watcher)_pumpkin_front$", lit("mushroom_organic", v=180, s=0.4, white=240, floor=80, mx=200)),
    (r"_pumpkin_(front|side|top)$", S("mushroom_organic", smooth=(75, 135))),
    # plants
    (r"_plant_(\d|bottom|top)$|^brittle_grass\d$|_brush$|_bush$|_tallgrass(_bottom|_top)?$|_vine(s)?(_body|_head|_bottom|_stem)?$|"
     r"_brambles_(bottom|top)$|^(cracklespike|crimpetal|dusk_bloom|dusk_flower_\w+|dust_lily|eye_plant|fernite|"
     r"gem_of_the_dunes|green_dulah|yellow_dulah|green_gemtop|purple_gemtop|potion_leaf|ripe_winterberry_\w+|"
     r"shine_grass|sun_blossom|sunbloom|thermoliage_\w+|wisp_leaf|cauldron_petal|shimmer|bulbatobe|"
     r"blossomed_weedwood_vine|weedwood_vine|land_vine\w*|robbin_nest)$", PLANT),
    (r"^(moon_bud|moonlight_fern|winterbloom|dreamglow)$", GLOW_PLANT),
    (r"^(glowsprout)(_bulb)?$", GLOW_PLANT),
    (r"^(low|slow|glow)sprout_stem_\w+$", STRIPPED),
    (r"^(low|slow)sprout(_bulb)?$|^globebrush_\w+$", PLANT),
    (r"^(duncap|lushroom|roofbell|truffle)$", FUNGUS),
    # obsidian
    (r"^(glittering|seeping|shining|vwooping)_obsidian$", lit("obsidian", v=150, s=0.5, white=240, floor=30, mx=100)),
    (r"obsidian$", OBSIDIAN),
    # organic oddities
    (r"^(hive_egg)$", S("slime_gel", smooth=(140, 205))),
    (r"^(hive_wall)$", FUNGUS),
    (r"^calcified_brain$", BONE),
    (r"^(hellfire_sponge|cold_hellfire_sponge)$", S("mushroom_organic", grain="cells", smooth=(45, 100))),
    (r"wool$|^workshop_carpet$|^nightmare_bed$", WOOL),
    # apparatus
    (r"^(eden|divine|frosted|bone|present_box|demon_furnace)_(chest_)?break$", None),
    (r"_spawner$|^proximity_spawner$", S("machine_metal", smooth=(90, 150))),
    (r"^proximity_spawner_on$", lit("machine_metal", v=110, s=0.6, white=256, floor=50, mx=150)),
    (r"^encaged_", lit("machine_metal", v=200, s=0.6, white=250, floor=50, mx=150)),
    (r"^(booster|heat_trap)$", MACHINE),
    (r"^(booster_on)$", lit("machine_metal", v=200, s=0.7, white=256, floor=60, mx=160)),
    (r"^heat_trap_on$", lit("machine_metal", v=130, s=0.6, white=256, floor=40, mx=140)),
    (r"^(miner|soft_miner|placer|inserter)_(front|side)$|^random_item_dropper_front\w*$", MACHINE),
    (r"^oxdrite_rail$", S("machine_metal", f0=COPPER, metal_mask="all")),
    (r"^oxdrite_rail_on$", lit("machine_metal", v=170, s=0.8, white=256, floor=60, mx=160, f0=COPPER,
                              metal_mask="all")),
    (r"^arcanite_tubes$", lit("glass", v=200, s=0.0, white=215, floor=50, mx=150)),
    (r"^arcanium_power$", lit("machine_metal", v=110, s=0.5, white=240, floor=50, mx=140)),
    (r"^(acceleron|acceleron_top)$", lit("machine_metal", v=215, s=0.3, white=238, floor=40, mx=130)),
    (r"^(karos_heat_tile_on)$", lit("brick", v=190, s=0.7, white=256, floor=50, mx=130)),
    (r"^karos_heat_tile$", GLOSSY_BRICK),
    (r"(altar|infusion_table)", MAGIC_STONE),
    (r"^(karos_dispenser|soul_trap_\w+)$", MAGIC_STONE),
    (r"^robbin_hut_bell$", metal_block(GOLD)),
    (r"^robbin_hut_(feeder|front|nest)$", BOARDS),
    (r"^kobblin_burrow$", DIRT),
    # rock and brick
    (r"^(ancient_tile|arcanite_tiles|crypt_floor|checker)$", POLISHED),
    (r"(mini)?bricks$|_wall$|^stacked_chamber_wall$", GLOSSY_BRICK),
    (r"^(chiseled|polished)_", POLISHED),
    (r"^ray_stone$|^ray_dirt$", S("stone", blue=40, grain="fine", smooth=(45, 105))),
    (r"(stone|scorchalt|cobaltite|gelidite|everstone|rock|asphalt|arcanite_stone)$", STONE),
    (r"^(spike_block)$", metal_block(IRON)),
    (r"^(hot_spike_block)$", lit("metal_iron", v=235, s=0.4, white=256, floor=40, mx=110)),
]

_HOST = {"REALMITE_ORE": ("ore_metal", GOLD), "ARLEMITE_ORE": ("ore_metal", IRON), "RUPEE_ORE": ("ore_metal", IRON)}


def _divine_block(name):
    for pattern, spec in _RX_DIVINE_BLOCKS:
        if pattern.search(name):
            if spec == "FURNACE_ON":
                if name.startswith("whitefire"):
                    return lit("stone", v=190, s=0.45, white=256, floor=80, mx=230)
                if name.startswith("oceanfire"):
                    return lit("stone", v=215, s=0.0, white=225, floor=80, mx=230)
                return lit("stone", v=200, s=0.40, white=240, floor=80, mx=230)
            if isinstance(spec, str) and spec in _HOST:
                vein, f0 = _HOST[spec]
                host = "deepslate" if name.endswith("_deepslate") else None
                return ore(vein, f0, host)
            return spec
    return None


# ----------------------------------------------------------------- UV sheets

def _armor_sheet(ns, name):
    """models/armor/<set>_layer_N[_overlay|_dyed]."""
    base = re.sub(r"_(layer_\d|alt_helmet_\d)(_overlay|_dyed|_down)?$", "", name)
    if ns == "divinerpg":
        mat = _gear_set(base) or base
        spec = _gear("armor", mat)
        return dict(spec) if isinstance(spec, dict) else spec
    wood = S("item_wood", smooth=(70, 135))
    table = {
        # minecraft-namespace armor added by mods
        "bone": I_BONE, "divine": S("item_armor_metal", f0=GOLD), "exosuit": S("item_armor_metal", f0=IRON),
        "heavy": S("item_armor_metal", f0=IRON), "prismarine": S("item_gem", facet=0.2, smooth=(150, 210), blue=0),
        "robe": I_FABRIC, "slime": S("item_potion", grain="organic", smooth=(180, 230), blue=200),
        "steampunk": S("item_armor_leather", f0=GOLD, metal_mask="brass"), "turtle": I_LEATHER,
        "warrior": S("item_armor_metal", f0=IRON, metal_mask="neutral"), "wither": I_BONE, "wooden": wood,
        # silentgear
        "all": S("item_armor_metal", f0=IRON), "main_generic_hc": S("item_armor_metal", f0=IRON),
        "main_generic_lc": S("item_armor_metal", f0=IRON), "crimson_iron": S("item_armor_metal", f0=IRON),
        "crimson_steel": S("item_armor_metal", f0=IRON), "iron": S("item_armor_metal", f0=IRON),
        "gold": S("item_armor_metal", f0=GOLD), "diamond": S("item_gem", facet=0.24, blue=0),
        "emerald": S("item_gem", facet=0.24, blue=0), "flint": I_STONE, "stone": I_STONE,
        "netherrack": S("item_generic", grain="cells", grain_normal=0.45), "obsidian": S("item_gem", facet=0.08,
        smooth=(130, 200), blue=0), "terracotta": S("item_generic", grain="fine", smooth=(55, 110)), "wood": wood,
        # twilight forest
        "arctic": I_FUR, "fiery": S("item_armor_metal", f0=IRON, emit=glow(v=150, s=0.6, white=250, floor=60, mx=160)),
        "ironwood": S("item_armor_metal", f0=IRON, metal_mask="neutral", grain="wood_h"),
        "knightmetal": S("item_armor_metal", f0=IRON), "naga_scale": S("item_armor_leather", smooth=(125, 190)),
        "phantom": S("item_armor_metal", f0=IRON, smooth=(100, 165)),
        "steeleaf": S("item_armor_leather", grain="organic", smooth=(90, 160), blue=40),
        "travellers": I_LEATHER, "yeti": I_FUR,
    }
    spec = table.get(base, S("item_armor_metal", f0=IRON))
    spec = dict(spec) if isinstance(spec, dict) else {"preset": spec}
    if name.endswith("_overlay"):
        spec["force"] = True
    return spec


_DIVINE_MODEL = [
    (r"^bone_chest$", BONE),
    (r"^(eden_chest)$", BOARDS),
    (r"^frosted_chest$", ICY_STONE),
    (r"^present_box$", WOOL),
    (r"^demon_furnace$", STONE),
    (r"^demon_furnace_on$", lit("stone", v=215, s=0.5, white=250, floor=80, mx=220)),
    (r"_ayeraco_symbol$", lit("emissive_crystal", v=110, s=0.4, white=235, floor=80, mx=200, facet=0.0)),
    (r"^altar_book$", I_PAPER),
    (r"^arcanium_extractor$", MACHINE),
    (r"_altar$", BOARDS),
    (r"devhats/", WOOL),
    (r"^sides$", STONE),
]


# ----------------------------------------------------------------- delights

_CAKE = r"(cake|pie)_(bottom|inner|side|top|light|side_light|deco|back|front|other|base)$"

_DELIGHT_BLOCKS = [
    (r"cabinet", BOARDS),
    (r"crate/crate_bottom$|crate_bottom$", BOARDS),
    (r"crate_side$|^twistytwig_bundle$|^blisterberry_crate$|^underbean_crate_side$", BOARDS),
    (r"crate/\w+_top$|_crate_top$|bundle_top$|_bag_top$", S("mushroom_organic", grain_normal=0.30, smooth=(55, 120))),
    (r"^jelly/", JELLY),
    (r"_colony\d?_(stage)?\d$|mushroom_colony|bouldershroom|marimold", "COLONY"),
    (r"mushgloom_colony", FUNGUS),
    (r"(stage|clump)\w*\d?(_head)?$|^wild_|^peppermint_bush|_sapling$", PLANT),
    (r"ironwood_leaves", LEAVES),
    (r"ironwood_log_top", LOG_TOP),
    (r"ironwood_log", LOG),
    (r"rich_soil|farmland", DIRT),
    (r"_bale_", STRAW),
    (r"_ore$", ore("ore_metal", IRON)),
    (r"raw_arkenium_block", RAW_METAL),
    (r"arkenium_block", metal_block(IRON)),
    (r"chain$", S("machine_metal", metal_mask="all", f0=IRON)),
    (r"lantern$", lit("machine_metal", v=200, s=0.2, white=230, floor=90, mx=235)),
    (r"arkenium_blast_furnace_front_on", lit("machine_metal", v=190, s=0.45, white=250, floor=80, mx=220)),
    (r"arkenium_blast_furnace", S("machine_metal", metal_mask="all", f0=IRON)),
    (r"holystone_(furnace|smoker|stove)\w*_on\w*$", lit("stone", v=190, s=0.45, white=256, floor=80, mx=220)),
    (r"holystone_(furnace|smoker|stove)", S("stone", smooth=(75, 150))),
    (r"(maze|starlight)_stove_\w*_on\w*", lit("brick", v=150, s=0.55, white=250, floor=70, mx=200)),
    (r"(maze|starlight)_stove", BRICK),
    (r"hot_cooking_pot_tray", MACHINE),
    (r"hot_cooking_pot", S("machine_brass", f0=GOLD)),
    (r"deepsilver_", S("machine_metal", f0=SILVER, metal_mask="all", smooth=(105, 170))),
    (r"snake\d", FLESH),
    (r"torchberry$", lit("plant_cutout", v=210, s=0.25, white=235, floor=60, mx=160)),
    (r"chop(_light)?$|lily_petal", FOOD_BLOCK),
    (r"tray(_rice_berry\w*|_top\w*)$|_tray(_leftover|_light)?$|_tray_top$", BOARDS),
    (r"tray_bottom$", BOARDS),
    (r"cheese", CHEESE),
    (r".", FOOD_BLOCK),
]

_KNIFE_METAL = {
    "arkenium": IRON, "cloggrum": IRON, "forgotten": IRON, "frosteel": ALUMINUM, "regalium": GOLD,
    "rogdorium": IRON, "utherium": IRON, "deepsilver": SILVER, "unrealium": PLATINUM, "malarite": IRON,
    "knightmetal": IRON, "steeleaf": IRON, "thermal_springstone": IRON, "flowglaze": IRON, "enchanters": GOLD,
}
_KNIFE_GEM = r"(gravitite|zanite|amaramber|glacite|glistering|starlit_diamond|ice_knife|aethersent)"


def _delight_item(name):
    base = name.rsplit("/", 1)[-1]
    if re.search(r"(knife|sword|longknife|long_knife)(_clear|_solid|_large|_hungry|_saturated)?$|knife_of_hunger|"
                 r"filleting_of_stars|springblade", base):
        if re.search(_KNIFE_GEM, base) or base.startswith(("teardrop", "ice_knife")):
            return S("item_sword_gem", facet=0.30)
        if re.match(r"(holystone|depthrock)", base):
            return S("item_tool_metal", f0=0, grain="mineral", smooth=(60, 130))
        if re.match(r"brute_tusk", base):
            return I_BONE
        if re.match(r"ironwood", base):
            return S("item_sword_metal", f0=IRON, metal_mask="neutral")
        if re.match(r"fiery|starfire", base):
            return S("item_sword_metal", f0=IRON, emit=glow(v=190, s=0.6, white=250, floor=50, mx=150))
        f0 = next((v for k, v in _KNIFE_METAL.items() if base.startswith(k)), IRON)
        return S("item_sword_metal", f0=f0)
    if base == "antler":
        return I_BONE
    if base.startswith("antler_bow"):
        return S("item_wood", grain="mineral", smooth=(85, 150))
    if re.search(r"^cookie_cutter|_chain$|^arkenium_(ingot|nugget)$", base):
        return i_metal(IRON)
    if base == "raw_arkenium":
        return i_raw_metal(IRON)
    if base == "arkenium_lantern":
        return lit("item_ingot_metal", v=200, s=0.2, white=230, floor=80, mx=220, f0=IRON, metal_mask="neutral")
    if re.search(r"(_jam|_tea|_juice|_ale|_brew|_extract|_bottle|_drink|_spring|_wine|milkshake|cocktail|"
                 r"_sauce_113|_113|experiment_110|_stage\d)(_stage\d)?$|^drink/", base if "drink/" not in name
                 else name):
        if "hornbeer" in name:
            return S("item_wood", grain="mineral", smooth=(100, 170))
        return I_DRINK
    if re.search(r"(chimera_horn|_horn$|phantom_bone$|witchcraft_bone$|witchcraft_bone_meal)", base):
        return I_BONE
    if re.search(r"_bark$", base):
        return I_WOOD
    if re.search(r"_powder$|_spice$|bone_meal", base):
        return I_DUST
    if base in ("book", "magic_cake_scroll"):
        return I_PAPER
    if base in ("omazeo", "redcanp", "jack_phantom", "tomb_of_the_phantom", "fragile_snowflake"):
        return I_GLAZE
    if base.endswith(("_strap", "_headdress")):
        return lit("item_magic_glow", v=215, s=0.4, white=245, floor=40, mx=130)
    if re.search(r"jelly", base):
        return S("item_potion", grain="organic", smooth=(195, 240), blue=200)
    if re.search(r"(candy|popsicle|ice_cream|sherbet|glaze|curd|custard)", base):
        return I_GLAZE
    if re.match(r"raw_|chimera_meat|wilden_meat|luminaris_slice|luminofish_slice|ratlin_meat|shadow_snail_meat|"
                r"seeker_tentacle_cuts|gwibfillet_sashimi", base):
        return I_RAW
    if "egg_omelette" in base:
        return I_FOOD
    return I_FOOD


# -------------------------------------------------------------- vyx medallions

def _medallion(name):
    """Readable first: tight tiles, faint grain, metal rim, glossy enamel picture."""
    common = dict(merge=5.0, grain="fine", grain_normal=0.06, grain_color=0.022, bevel=0.40, crevice=0.09,
                  highlight=0.06, facet=0.0, ao=32.0)
    if name.startswith(("emblem_", "crest_")):
        return S("item_ingot_metal", f0=IRON, metal_mask="rim", smooth=(125, 190), **common)
    if name.startswith("seal_"):
        return S("item_ingot_metal", f0=GOLD, metal_mask="rim", smooth=(140, 200),
                 emit=glow(v=240, s=0.0, white=246, floor=35, mx=80), **common)
    if name.startswith("sigil_"):
        return S("item_ingot_metal", f0=IRON, metal_mask="frame", smooth=(125, 195),
                 emit=glow(v=238, s=0.25, white=248, floor=35, mx=90), **common)
    if name.startswith("remembrance_"):
        return S("item_gem", smooth=(160, 220), blue=0, emit=glow(v=220, s=0.20, white=240, floor=35, mx=100),
                 **common)
    # keystones: distinct little objects, mostly metalwork around a stone
    if name.endswith(("starbound", "spellsteel", "pressure")):
        return S("item_gem", smooth=(170, 230), blue=0, **common)
    if name.endswith(("coven", "beast")):
        return S("item_generic", smooth=(100, 165), **common)
    if name.endswith("thaumic"):
        return S("item_wood", smooth=(80, 145), **common)
    return S("item_ingot_metal", f0=IRON, metal_mask="neutral", smooth=(125, 190), **common)


# ------------------------------------------------------------------ classify

_RX_DIVINE_BLOCKS = [(re.compile(p), s) for p, s in _DIVINE_BLOCKS if s is not None]
_RX_DIVINE_ITEMS = [(re.compile(p), s) for p, s in _DIVINE_ITEMS]
_RX_DIVINE_MODEL = [(re.compile(p), s) for p, s in _DIVINE_MODEL]
_RX_DELIGHT_BLOCKS = [(re.compile(p), s) for p, s in _DELIGHT_BLOCKS]

_DELIGHTS = {"twilightdelight", "arsdelight", "aethersdelight", "undergardendelight", "eternal_starlight_delight"}

# Placeholders, GUI slot silhouettes, tint masks, empty files and debug art.
_SKIP_PATHS = re.compile(
    r"(^|/)empty_slot|(^|/)empty_armor_slot|empty_slot/|^block/destroy_stage|^block/debug|"
    r"^item/(filled_map_markings|potion_overlay|spawn_egg_overlay|firework_star_overlay|wolf_armor_overlay|"
    r"speclight_overlay|todo|blank|dummy_icon_main|part/dummy_icon_main|error|part_marker|temp_model_overlay|temp)$|"
    r"^block/(todo|water_overlay|redstone_dust_overlay|blank_break)$|"
    r"^models/armor/(empty|all_layer_\d_overlay|main_generic_\w+_overlay|turtle_layer_1_overlay)$")


def _other(ns, rel, name):
    if ns == "twilightforest":
        if name == "carminite_block_overlay":
            return lit("magic_stone_glow", v=200, s=0.6, white=250, floor=40, mx=110, force=True)
        if rel.startswith("block/track/"):
            return S("machine_metal", metal_mask="neutral", grain="wood_h", grain_normal=0.22)
        if rel.startswith("item/track"):
            return S("item_wood", smooth=(80, 150))
    if ns == "minecraft":
        if rel.startswith("item/easy_mob_farm/"):
            return CARD
        if rel.startswith("item/bucket_content/"):
            if name.endswith("powder_snow"):
                return S("item_generic", grain="fine", smooth=(90, 135), blue=90)
            if name.endswith("milk"):
                return I_DRINK
            return I_RAW
    if ns == "silentgear":
        return I_STONE
    return None


def _match(table, name):
    for pattern, spec in table:
        if pattern.search(name):
            return True, spec
    return False, None


def _spec(ns, rel, kind):
    path = rel.rsplit(".", 1)[0]
    if _SKIP_PATHS.search(path):
        return SKIP
    top, name = path.split("/", 1)
    if top == "models" and name.startswith("armor/"):
        return _armor_sheet(ns, name[len("armor/"):])
    if ns == "vyx":
        return _medallion(name)
    if ns == "divinerpg":
        if top == "model":
            return _match(_RX_DIVINE_MODEL, name)[1]
        if top == "block":
            return _divine_block(name)
        if name in ("maelstrom",):
            return I_PAPER
        hit, spec = _match(_RX_DIVINE_ITEMS, name)
        if hit:
            if spec is None:  # ingots and nuggets
                return i_metal(_DIVINE_INGOT_F0[name.split("_")[0]])
            return spec
        return _divine_item(name)
    if ns in _DELIGHTS:
        if top == "item":
            return _delight_item(name)
        hit, spec = _match(_RX_DELIGHT_BLOCKS, name)
        if spec == "COLONY":
            if name.startswith(("glowing_", "shining_")):
                return lit("mushroom_organic", v=200, s=0.2, white=225, floor=45, mx=150)
            return FUNGUS
        return spec
    return _other(ns, rel, name)


def classify(namespace, rel_path, kind):
    spec = _spec(namespace, rel_path, kind)
    if spec is SKIP:
        return None
    if spec is None:
        spec = E.classify_default(namespace, rel_path, kind)
    spec = dict(spec) if isinstance(spec, dict) else spec
    return spec


def run(output_dir=DEFAULT_OUTPUT, max_workers=3, contact_sheet_path=DEFAULT_SHEET):
    return E.process_domain(DOMAIN, NAMESPACES, output_dir, classifier=classify, max_workers=max_workers,
                            contact_sheet_path=contact_sheet_path, contact_sheet_rows=36)


if __name__ == "__main__":
    result = run()
    sys.exit(1 if result["errors"] else 0)
