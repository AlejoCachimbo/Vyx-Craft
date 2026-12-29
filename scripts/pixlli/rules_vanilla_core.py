"""Material rules for the ``vanilla_core`` domain: missing vanilla 1.21.1, vyx, core and QoL mods.

``classify(namespace, rel_path, kind)`` follows the ``pixlli_engine.process_domain`` contract.
Rules were written against the actual textures of the 29 namespaces. ``None`` skips GUI
ghosts, masks and markers. Anything no rule knows about returns "auto" (engine heuristics).

Run: /tmp/vyx-pbr-venv/bin/python rules_vanilla_core.py
"""

from __future__ import annotations

import collections
import io
import os
import re
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import ALUMINUM, COPPER, GOLD, IRON, SILVER, _emit  # noqa: E402,F401

NAMESPACES = ["minecraft", "vyx", "farmersdelight", "sophisticatedstorage", "sophisticatedbackpacks",
              "sophisticatedcore", "waystones", "lootr", "endrem", "bountiful", "amendments", "ftbquests",
              "ftblibrary", "fieldguide", "guideme", "gravestone", "dummmmmmy", "explorerscompass",
              "naturescompass", "patchouli", "modonomicon", "moonlight", "foundation", "kubejs",
              "easy_mob_farm", "parcool", "cyclopscore", "irons_lib", "aces_spell_utils"]


# ------------------------------------------------------------------- spec helpers

def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def metal_item(f0, **over):
    return S("item_ingot_metal", f0=f0, **over)


def trim(base, f0=IRON, mode="neutral", **over):
    """Mostly matte material with metal fittings picked out by colour."""
    return S(base, f0=f0, metal_mask=mode, **over)


def glow(base, v=150, s=0.3, white=236, q=0, floor=80, mx=220, **over):
    return S(base, emit=_emit(v=v, s=s, white=white, q=q, floor=floor, mx=mx), **over)


# Shared looks
WAX = S("item_food", blue=150, grain_normal=0.10, grain_color=0.035, smooth=(100, 165))
PAPER = S("item_fabric", grain="fine", grain_normal=0.16, grain_color=0.045, smooth=(45, 85), blue=40)
SILK = S("fabric_wool", blue=120, smooth=(90, 150))
PLASTIC = S("terracotta", smooth=(165, 220), blue=0, grain_normal=0.04, grain_color=0.015, crevice=0.10)
CARDBOARD = S("fabric_wool", grain="fine", grain_normal=0.22, grain_color=0.05, smooth=(45, 80))
WICKER = S("wood_planks", grain="woven", seams=False, merge=14, grain_normal=0.45, corner=0.20)
STRAW = S("fabric_wool", grain="wood_h", grain_normal=0.50, grain_color=0.10, blue=70, smooth=(55, 105))
CARVED_WOOD = S("wood_planks", seams=False, merge=14)
SHELL = S("bone_fossil", smooth=(115, 185), blue=20)
STONE_ITEM = S("stone", smooth=(55, 125))
WET_PLANT = S("plant_cutout", smooth=(95, 165))
DRY_PLANT = S("plant_cutout", blue=40, smooth=(40, 80))
FOOD_PLANT = S("item_food", blue=150, smooth=(65, 120))
WET_FOOD = S("item_food", smooth=(110, 185), blue=110)

# Gold on fruit: warm bright pixels become metal, the rest stays organic.
GILDED_FOOD = S("item_food", f0=GOLD, metal_mask="brass", smooth=(125, 190), blue=0)

# Lit purple glyph plates (jigsaw, structure blocks)
TECH_SIGIL = glow("magic_stone_glow", v=150, s=0.08, white=215, floor=60, mx=160)
RUNES = glow("magic_stone_glow", v=110, s=0.0, white=180, floor=150, mx=225)

_DOOR_WOODS = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo",
               "crimson", "warped")


# -------------------------------------------------------------- minecraft blocks

def _mc_block(name):
    if name in ("debug", "debug2") or name.startswith("destroy_stage_"):
        return None
    if name.startswith("lava_"):
        return "fluid_lava"
    if name.startswith("water_"):
        return "fluid_water"
    if "shulker_box" in name:
        return S("terracotta", smooth=(80, 140), blue=15, grain="cells", grain_normal=0.18)
    if name.endswith("_fire") or name in ("fire_0", "fire_1", "soul_fire_0", "soul_fire_1"):
        return "emissive_fire"
    if name.startswith("cave_vines"):
        if name.endswith("_lit"):  # only the glow berries, not the leaves
            return glow("plant_cutout", v=185, s=0.55, white=250, floor=130, mx=235)
        return "foliage_leaves"
    if "azalea" in name or "leaves" in name or name in ("vine", "bamboo_singleleaf", "spore_blossom_base"):
        return "foliage_leaves"
    if name.startswith("big_dripleaf") and not name.endswith("stem"):
        return "foliage_leaves"
    if name.startswith("small_dripleaf") and not name.endswith(("stem_top", "stem_bottom")):
        return "foliage_leaves"
    if name.startswith("bell_"):
        return "metal_gold"
    if name == "bamboo_stalk":
        return S("wood_stripped", smooth=(100, 165), blue=60)
    if name.startswith("bamboo_fence"):
        return "wood_planks"
    if name.startswith(("lectern_", "fletching_table_")):
        return CARVED_WOOD if name != "lectern_base" else "wood_planks"
    if name == "lever":
        return "wood_stripped"
    if name == "brewing_stand":
        return trim("machine_metal")
    if name == "brewing_stand_base":
        return "stone"
    if name == "tripwire_hook":
        return "machine_metal"
    if name == "tripwire":
        return SILK
    if name == "cobweb":
        return SILK
    if name == "end_rod":
        return "emissive_lamp"
    if name == "conduit":
        return SHELL
    if name == "dragon_egg":  # faint purple specks
        return glow("obsidian", v=35, s=0.7, white=256, floor=45, mx=130)
    if name in ("brown_mushroom", "red_mushroom") or name.startswith("chorus_"):
        return "mushroom_organic"
    if name.startswith("cocoa_") or name in ("pitcher_crop_side", "pitcher_crop_top"):
        return "mushroom_organic"
    if name in ("pitcher_crop_bottom", "rooted_dirt"):
        return "soil_dirt"
    if name == "sea_pickle":  # pale caps glow underwater
        return glow("mushroom_organic", v=200, s=0.0, white=205, floor=60, mx=160)
    if name == "slime_block":
        return "slime_gel"
    if name == "redstone_dust_overlay":
        return None
    if name.startswith(("jigsaw_", "structure_block")):
        return TECH_SIGIL
    if name == "dead_bush":
        return DRY_PLANT
    if name.startswith(("kelp", "seagrass", "tall_seagrass", "lily_pad")):
        return WET_PLANT
    if name == "hanging_roots":
        return DRY_PLANT
    plant = re.search(
        r"sapling|propagule|tulip|stem|_stage|crop|bush|fern|allium|azure_bluet|blue_orchid|cornflower|"
        r"dandelion|lilac|lily_of|oxeye|peony|poppy|rose|sunflower|torchflower|spore_blossom|sugar_cane|"
        r"dripleaf", name)
    if plant:
        return "plant_cutout"
    return "auto"


# --------------------------------------------------------------- minecraft items

_MC_SKIP_ITEMS = {"filled_map_markings", "potion_overlay", "spawn_egg_overlay", "firework_star_overlay",
                  "wolf_armor_overlay"}

_MC_EXACT = {
    # gems and magic
    "amethyst_shard": "item_gem", "diamond": "item_gem", "emerald": "item_gem", "quartz": "item_gem",
    "lapis_lazuli": S("item_gem", smooth=(130, 195), blue=40), "prismarine_shard": "item_gem",
    "prismarine_crystals": glow("item_gem", v=200, s=0.0, white=225, floor=45, mx=120),
    "ghast_tear": S("item_gem", blue=235),
    "echo_shard": glow("item_magic_glow", v=90, s=0.55, white=236, floor=70, mx=180, facet=0.45,
                       smooth=(170, 230)),
    "heart_of_the_sea": glow("item_magic_glow", v=130, s=0.4, floor=60, mx=170, smooth=(175, 235)),
    "nether_star": glow("item_magic_glow", v=150, s=0.0, white=200, floor=140, mx=245, facet=0.45,
                        smooth=(180, 235)),
    "end_crystal": glow("item_magic_glow", v=150, s=0.25, white=225, floor=90, mx=220, facet=0.4,
                        smooth=(170, 235)),
    "totem_of_undying": trim("item_ingot_metal", GOLD, "brass", smooth=(140, 200)),
    "experience_bottle": glow("item_potion", v=170, s=0.35, floor=80, mx=200),
    "dragon_breath": glow("item_potion", v=200, s=0.25, floor=50, mx=160),
    "blaze_rod": glow("item_magic_glow", v=200, s=0.5, floor=110, mx=220),
    "blaze_powder": glow("item_magic_glow", v=190, s=0.5, floor=90, mx=210),
    "breeze_rod": glow("item_magic_glow", v=180, s=0.2, floor=60, mx=170, smooth=(140, 210)),
    "wind_charge": glow("item_magic_glow", v=200, s=0.0, white=220, floor=45, mx=130, smooth=(130, 200)),
    "magma_cream": glow("slime_gel", v=200, s=0.6, white=256, floor=70, mx=190),
    "fire_charge": glow("item_generic", v=160, s=0.6, white=256, floor=90, mx=210),
    "enchanted_book": glow("item_armor_leather", v=200, s=0.45, floor=50, mx=140, f0=GOLD, metal_mask="brass"),
    "glow_berries": glow("item_food", v=200, s=0.55, white=250, floor=90, mx=210),
    "glow_ink_sac": glow("item_food", v=150, s=0.4, floor=70, mx=190, smooth=(140, 205)),
    "spectral_arrow": glow("item_wood", v=200, s=0.45, floor=80, mx=200),
    # metals
    "iron_ingot": metal_item(IRON), "iron_nugget": metal_item(IRON),
    "gold_ingot": metal_item(GOLD), "gold_nugget": metal_item(GOLD),
    "copper_ingot": metal_item(COPPER),
    "netherite_ingot": metal_item(IRON, smooth=(120, 180), grain_color=0.09),
    "netherite_scrap": metal_item(IRON, grain="mineral", grain_normal=0.35, smooth=(90, 150)),
    "raw_iron": metal_item(IRON, grain="mineral", grain_normal=0.40, smooth=(90, 150)),
    "raw_gold": metal_item(GOLD, grain="mineral", grain_normal=0.40, smooth=(105, 170)),
    "raw_copper": metal_item(COPPER, grain="mineral", grain_normal=0.40, smooth=(90, 150)),
    "shears": "item_tool_metal",
    "flint_and_steel": trim("item_tool_metal", IRON, "neutral", segment=None),
    "mace": S("item_tool_metal", f0=IRON, grain_color=0.085),
    "trident": S("item_tool_metal", f0=IRON, smooth=(140, 205)),
    "trial_key": metal_item(COPPER),
    "ominous_trial_key": glow("item_ingot_metal", v=130, s=0.65, white=256, floor=110, mx=210, f0=IRON),
    "bell": "metal_gold", "cauldron": "metal_dark", "chain": "metal_dark", "hopper": "metal_iron",
    "brewing_stand": trim("machine_metal"),
    "lantern": "emissive_lamp", "soul_lantern": "emissive_lamp",
    "campfire": glow("item_wood", v=190, s=0.4, floor=110, mx=235),
    "soul_campfire": glow("item_wood", v=180, s=0.4, floor=110, mx=235),
    "spyglass": trim("item_ingot_metal", COPPER, "brass"),
    "spyglass_model": trim("item_ingot_metal", COPPER, "brass"),
    "comparator": glow("stone", v=170, s=0.75, white=256, floor=90, mx=190),
    "repeater": glow("stone", v=170, s=0.75, white=256, floor=90, mx=190),
    # buckets and carts: grey pixels are iron, contents stay dielectric
    "lava_bucket": glow("item_ingot_metal", v=180, s=0.55, white=256, floor=130, mx=235, f0=IRON,
                        metal_mask="neutral"),
    "tnt_minecart": trim("item_ingot_metal"), "chest_minecart": trim("item_ingot_metal"),
    "furnace_minecart": trim("item_ingot_metal"), "hopper_minecart": "metal_iron", "minecart": "metal_iron",
    "command_block_minecart": trim("item_ingot_metal"),
    # armour
    "diamond_horse_armor": "item_gem",
    "golden_horse_armor": trim("item_armor_metal", GOLD, "brass"),
    "iron_horse_armor": trim("item_armor_metal"),
    "leather_horse_armor": "item_armor_leather",
    "wolf_armor": S("item_armor_leather", smooth=(90, 160)),
    "turtle_helmet": S("item_armor_leather", smooth=(110, 180)),
    "elytra": S("item_armor_leather", smooth=(55, 110), blue=130),
    "broken_elytra": S("item_armor_leather", smooth=(50, 90), blue=110),
    # leather, cloth, paper
    "leather": "item_armor_leather", "rabbit_hide": "item_armor_leather", "saddle": "item_armor_leather",
    "bundle": "item_armor_leather", "bundle_filled": "item_armor_leather",
    "phantom_membrane": S("item_armor_leather", blue=170, smooth=(70, 125)),
    "book": "item_armor_leather", "knowledge_book": "item_armor_leather",
    "writable_book": "item_armor_leather", "written_book": "item_armor_leather",
    "lead": "item_fabric", "string": S("item_fabric", blue=120, smooth=(90, 150)),
    "feather": S("item_fabric", blue=130), "rabbit_foot": "item_fabric",
    "paper": PAPER, "map": PAPER, "filled_map": PAPER, "name_tag": PAPER,
    # wood
    "bow": "item_wood", "bowl": "item_wood", "stick": "item_wood", "armor_stand": "item_wood",
    "arrow": "item_wood", "tipped_arrow_base": "item_wood", "tipped_arrow_head": "item_potion",
    "painting": "item_wood", "item_frame": "item_wood",
    "glow_item_frame": glow("item_wood", v=230, s=0.0, white=236, floor=60, mx=130),
    "brush": "item_wood",
    "carrot_on_a_stick": "item_wood", "warped_fungus_on_a_stick": "item_wood",
    # minerals, shells, bone
    "brick": "terracotta", "nether_brick": "terracotta", "flower_pot": "terracotta",
    "clay_ball": S("soil_dirt", smooth=(90, 150)),
    "coal": S("obsidian", smooth=(75, 150), facet=0.35),
    "charcoal": S("obsidian", smooth=(55, 120), facet=0.20, grain="wood_h", grain_normal=0.30),
    "flint": S("obsidian", smooth=(110, 175), facet=0.35),
    "pointed_dripstone": STONE_ITEM,
    "firework_star": "sand_gravel",
    "bone": "bone_fossil", "bone_meal": "bone_fossil", "goat_horn": SHELL, "nautilus_shell": SHELL,
    "shulker_shell": SHELL, "turtle_scute": SHELL, "armadillo_scute": SHELL, "turtle_egg": SHELL,
    "sniffer_egg": SHELL, "spawn_egg": SHELL,
    "netherite_upgrade_smithing_template": glow("stone", v=170, s=0.55, white=256, floor=60, mx=150),
    # drinks and glass
    "potion": "item_potion", "splash_potion": "item_potion", "lingering_potion": "item_potion",
    "glass_bottle": "item_potion", "honey_bottle": "item_potion",
    "ominous_bottle": glow("item_potion", v=150, s=0.6, white=256, floor=60, mx=150),
    # organics
    "honeycomb": S("item_food", smooth=(120, 185), blue=150),
    "slime_ball": "slime_gel", "ink_sac": WET_FOOD,
    "golden_apple": GILDED_FOOD, "golden_carrot": GILDED_FOOD, "glistering_melon_slice": GILDED_FOOD,
    "light": glow("item_magic_glow", v=180, s=0.2, floor=120, mx=230),
    "barrier": "terracotta", "structure_void": "terracotta",
}

_MC_PLANT_ITEMS = {"bamboo", "kelp", "seagrass", "nether_sprouts", "nether_wart", "pink_petals",
                   "pitcher_plant", "pitcher_pod", "torchflower_seeds", "sugar_cane", "wheat", "sea_pickle",
                   "mangrove_propagule"}

_MC_FOOD = {
    "apple", "baked_potato", "beef", "beetroot", "beetroot_seeds", "beetroot_soup", "bread", "cake", "carrot",
    "chicken", "chorus_fruit", "popped_chorus_fruit", "cocoa_beans", "cooked_beef", "cooked_chicken",
    "cooked_cod", "cooked_mutton", "cooked_porkchop", "cooked_rabbit", "cooked_salmon", "dried_kelp",
    "fermented_spider_eye", "melon_seeds", "melon_slice", "mushroom_stew", "mutton", "poisonous_potato",
    "porkchop", "potato", "pumpkin_pie", "pumpkin_seeds", "rabbit", "rabbit_stew", "rotten_flesh",
    "spider_eye", "suspicious_stew", "sweet_berries", "wheat_seeds"}

_MC_FISH = {"cod", "salmon", "pufferfish", "tropical_fish"}


def _mc_item(name):
    if name in _MC_SKIP_ITEMS:
        return None
    if name in _MC_EXACT:
        return _MC_EXACT[name]
    if name in _MC_FOOD:
        return "item_food"
    if name in _MC_FISH:
        return WET_FOOD
    if name in _MC_PLANT_ITEMS:
        return FOOD_PLANT
    if name.startswith("light_") and name[6:].isdigit():
        return _MC_EXACT["light"]
    if name.startswith("clock_"):
        return trim("item_ingot_metal", GOLD, "brass", smooth=(140, 200))
    if name.startswith(("bow_pulling", "crossbow_", "fishing_rod")):
        return "item_wood"
    if name.endswith("_bucket") or name == "bucket":
        return trim("item_ingot_metal")
    if name.endswith("candle"):
        return WAX
    if name.endswith("_smithing_template"):
        return S("stone", smooth=(70, 140), facet=0.10)
    if name.endswith("_banner_pattern"):
        return PAPER
    if name.endswith("_door"):
        wood = name[:-5]
        if wood in _DOOR_WOODS:
            return "item_wood"
        if name == "iron_door":
            return metal_item(IRON)
        if name in ("copper_door", "exposed_copper_door"):
            return metal_item(COPPER)
        # weathered / oxidised patina is no longer metallic
        return S("item_ingot_metal", f0=0, grain="mineral", grain_normal=0.35, smooth=(70, 130))
    if name.endswith(("_boat", "_raft", "_sign")):
        return "item_wood"
    return "auto"


# -------------------------------------------------------------------------- vyx

_CATALYST_RING = {"tier_1_catalyst": 222, "tier_2_catalyst": 240, "tier_3_catalyst": 200,
                  "tier_4_catalyst": 195, "tier_5_catalyst": 230}


def _vyx(name):
    if name == "twilight_key":  # gold shaft, emerald bow
        return glow("item_magic_glow", v=170, s=0.35, white=225, floor=60, mx=185, f0=GOLD,
                    metal_mask="brass", facet=0.30, smooth=(175, 235))
    if name in _CATALYST_RING:
        tier = int(re.search(r"\d", name).group())
        return glow("item_magic_glow", v=_CATALYST_RING[name], s=0.0, white=255, floor=55 + 6 * tier,
                    mx=200 + 10 * tier, facet=0.45, smooth=(180, 235), blue=215)
    return "auto"


# --------------------------------------------------------------- farmersdelight

_FD_KNIVES = {"iron_knife": "item_sword_metal", "golden_knife": S("item_sword_metal", f0=GOLD),
              "netherite_knife": S("item_sword_metal", f0=IRON, grain_color=0.09),
              "diamond_knife": "item_sword_gem",
              "flint_knife": S("item_sword_metal", f0=0, grain="mineral", smooth=(100, 170), facet=0.25)}


def _fd_block(name):
    if name in ("stove_front_on", "stove_top_on"):
        base = "brick" if name == "stove_front_on" else "metal_dark"
        return glow(base, v=185, s=0.65, white=245, floor=120, mx=245)
    if name.startswith("stove_"):
        return "metal_dark" if name == "stove_top" else "brick"
    if name.startswith("cooking_pot_"):
        return trim("metal_dark", mode="rust") if name == "cooking_pot_parts" else "metal_dark"
    if name.startswith("skillet_"):
        return trim("metal_dark", mode="rust") if name == "skillet_side" else "metal_dark"
    if name.startswith("heating_tray"):
        return "metal_iron"
    if "basket" in name:
        return WICKER
    if "_cabinet_" in name:
        return CARVED_WOOD
    if name.endswith("_crate_top"):
        return S("wood_planks", seams=False, merge=12, blue=60)
    if "_crate_" in name or name in ("crate_bottom", "cutting_board", "platter", "tray", "tray_bottom", "bowl"):
        return "wood_planks"
    if re.search(r"pie|cheesecake|salad|_ham|roast_chicken|stuffed_pumpkin|rice_roll", name):
        return "item_food"
    if name.startswith(("straw_bale", "rice_bale")):
        return STRAW
    if re.search(r"^rope|canvas|safety_net|tatami|rice_bag|coiled_rope", name):
        return "fabric_wool"
    if "mushroom_colony" in name:
        return "mushroom_organic"
    if name.startswith(("rich_soil", "organic_compost")):
        return S("soil_dirt", smooth=(75, 140)) if name.endswith(("moist", "moist_side")) else "soil_dirt"
    if re.search(r"tomato|cabbage|onion|rice|^wild_|shrub", name):
        return "plant_cutout"
    return "auto"


def _fd_item(name):
    if name == "empty_container_slot_bowl":
        return None
    if name in _FD_KNIVES:
        return _FD_KNIVES[name]
    if name == "cooking_pot":
        return "metal_dark"
    if name.endswith("canvas_sign"):
        return "item_fabric"
    if name in ("canvas", "straw", "rope", "full_tatami_mat", "half_tatami_mat"):
        return "item_fabric"
    if name == "tree_bark":
        return "item_wood"
    if name in ("apple_cider", "melon_juice", "hot_cocoa", "milk_bottle"):
        return "item_potion"
    if name == "glow_berry_custard":
        return glow("item_food", v=215, s=0.55, white=256, floor=60, mx=150)
    if name in ("cabbage", "cabbage_leaf", "rice_panicle", "onion", "tomato", "rotten_tomato"):
        return FOOD_PLANT
    return "item_food"


# -------------------------------------------------------- sophisticated storage

_WOODS = "acacia|bamboo|birch|cherry|crimson|dark_oak|jungle|mangrove|oak|spruce|warped|wood"
_CORNER_METAL = {"copper": "metal_copper", "gold": "metal_gold", "iron": "metal_iron",
                 "diamond": "crystal_gem", "netherite": "metal_dark"}


def _tier_upgrade(target):
    """Wooden tile with an arrow in the target material. The "rust" mask keeps the brown wood
    (hue 5-45, saturated) matte and lets the gold / white / dark arrow pixels be metal."""
    if target in ("gold", "iron", "netherite", "copper"):
        f0 = {"gold": GOLD, "iron": IRON, "netherite": IRON, "copper": COPPER}[target]
        return trim("item_wood", f0, "rust", smooth=(90, 170))
    if target == "diamond":  # teal arrow only: brighter than any wood pixel
        return glow("item_wood", v=180, s=0.35, white=250, floor=40, mx=120, smooth=(90, 185))
    return "item_wood"


def _storage_block(name, path):
    if path.startswith("block/break/"):
        return "terracotta" if "shulker" in name else "wood_planks"
    m = re.match(r"(copper|gold|iron|diamond|netherite)_barrel_", name)
    if m:
        return _CORNER_METAL[m.group(1)]
    if name == "barrel_metal_bands":
        return "metal_dark"
    if name in ("barrel_handle", "lock"):
        return "metal_iron"
    if name.endswith("_packed"):  # packing tape
        return S("fabric_wool", grain="fine", grain_normal=0.20, smooth=(110, 170), blue=20)
    if name.startswith("tank_glass"):
        return "glass"
    if name == "tank_inside":
        return "metal_dark"
    if name.startswith("tank_"):
        return "metal_iron"
    if name == "fill_indicators":
        return "emissive_lamp"
    if name == "decoration_table":
        return CARVED_WOOD
    if name.startswith(("controller_", "storage_input", "storage_io", "storage_output", "storage_link")):
        if name in ("controller_side", "storage_input_side", "storage_io_side", "storage_output_side",
                    "storage_link_top"):
            return trim("wood_planks", seams=False, merge=12)
        return "machine_metal"
    if "tintable" in name:
        return S("wood_planks", seams=False, merge=18, grain_color=0.07)
    if re.match(rf"(limited_)?({_WOODS})_(barrel|storage_connector)|limited_barrel", name):
        return "wood_planks"
    return "auto"


def _storage_item(name):
    if name.startswith("empty_"):
        return None
    if name.endswith("_tier_upgrade"):
        target = name[:-len("_tier_upgrade")].rsplit("_", 1)[-1]
        return _tier_upgrade(target)
    if name == "paintbrush":
        return trim("item_wood")
    if name in ("storage_tool", "debug_tool"):
        return trim("item_wood")
    if name.endswith("packing_tape"):
        return S("item_fabric", grain="fine", grain_normal=0.15, smooth=(110, 175), blue=20)
    if name in ("infinity_upgrade", "stack_upgrade_omega_tier", "xp_pump_upgrade"):
        return glow("item_wood", v=215, s=0.8, white=256, floor=60, mx=160)
    if name.endswith("_upgrade") or "stack_" in name or name == "upgrade_base":
        return trim("item_wood")
    return "auto"


# ------------------------------------------------------ sophisticated backpacks

_CLIPS = {"copper_clips": "metal_copper", "gold_clips": "machine_brass", "iron_clips": "metal_iron",
          "diamond_clips": "machine_metal", "netherite_clips": "metal_dark", "leather_clips": "leather_hide"}


def _backpack_block(name):
    if name == "backpack_display_item_anchor":
        return None
    if name in _CLIPS:
        return _CLIPS[name]
    if name == "backpack_modules_glass":
        return "glass"
    if name == "backpack_modules":
        return trim("machine_metal")
    if name == "backpack_border":
        return "leather_hide"
    if name in ("backpack_cloth", "particle") or name.startswith("sleeping_bag"):
        return "fabric_wool"
    return "auto"


def _backpack_item(name):
    if name.startswith("empty_"):
        return None
    if name in ("infinity_upgrade", "stack_upgrade_omega_tier", "xp_pump_upgrade"):
        return glow("item_armor_leather", v=215, s=0.8, white=256, floor=60, mx=160)
    if name == "sleeping_upgrade_tint":
        return "item_fabric"
    gold_rim = name.startswith(("advanced_", "auto_", "stack_upgrade_"))
    if name.endswith("_upgrade") or name.startswith("stack_") or name == "upgrade_base":
        # leather is orange-red (hue 16), so the brass mask only catches gold corners and pale rivets
        return trim("item_armor_leather", GOLD if gold_rim else IRON, "brass" if gold_rim else "neutral")
    return "auto"


# -------------------------------------------------------------------- waystones

_WAYSTONE = {
    "andesite_waystone": "stone", "blackstone_waystone": "deepslate", "chiseled_sandstone_waystone": "stone",
    "deepslate_waystone": "deepslate", "end_stone_waystone": "endstone", "mud_bricks_waystone": "brick",
    "prismarine_waystone": S("stone", smooth=(90, 165)), "purpur_waystone": "brick",
    "red_nether_bricks_waystone": "brick", "mossy_andesite_waystone": "stone",
    "moss_template": "foliage_leaves", "fleeting_memorial": "deepslate",
    "warp_plate": "stone", "warp_plate_base": "stone", "warp_plate_lock": "deepslate",
    "warp_plate_inner": glow("magic_stone_glow", v=150, s=0.5, floor=80, mx=200),
    "warp_portal": glow("magic_stone_glow", v=120, s=0.2, floor=110, mx=235, smooth=(180, 230)),
    "warp_stone": glow("emissive_crystal", v=150, s=0.25, white=215, floor=80, mx=220),
}

_WAYSTONE_ITEM = {
    "warp_stone": glow("item_magic_glow", v=150, s=0.25, white=215, floor=80, mx=220, facet=0.45,
                       smooth=(180, 235), blue=215),
    "attuned_shard": glow("item_magic_glow", v=130, s=0.6, floor=70, mx=200, facet=0.45, smooth=(170, 230)),
    "crumbling_attuned_shard": glow("item_magic_glow", v=130, s=0.6, floor=50, mx=160, facet=0.35),
    "warp_dust": glow("item_magic_glow", v=170, s=0.5, floor=80, mx=200),
    "deepslate_shard": S("item_gem", smooth=(90, 160), blue=0),
    "dormant_shard": S("item_gem", smooth=(150, 215), blue=60),
    "epitaph": STONE_ITEM,
    "twinbound_feather": glow("item_magic_glow", v=130, s=0.55, floor=60, mx=170),
}


def _waystones(name, kind):
    if kind == "block":
        if name.endswith("_runes"):
            return RUNES
        return _WAYSTONE.get(name, "auto")
    if name.endswith("_scroll"):
        return PAPER
    return _WAYSTONE_ITEM.get(name, "auto")


# ------------------------------------------------------------------------ lootr

def _lootr(name):
    if name.startswith("suspicious_"):
        return "sand_gravel"
    wood = dict(grain="wood_h", grain_normal=0.30, grain_color=0.09, blue=8)
    if name == "gold_planks":
        return S("metal_gold", seams=True, merge=20, **wood)
    if name == "silver_planks":
        return S("metal_silver", seams=True, merge=20, **wood)
    if name.startswith("old_opened_"):
        return S("machine_metal", f0=SILVER, **wood)
    if name.startswith("opened_"):
        return S("machine_metal", **wood)
    if "barrel" in name:  # unopened: gilded trim is metal and its highlights glow
        return glow("machine_brass", v=228, s=0.35, white=248, floor=80, mx=170, **wood)
    return "auto"


# ----------------------------------------------------------------------- endrem

def _endrem(name, kind):
    # s=0: the brightest ~45 % of every eye glows, whatever its hue
    if kind == "block":
        return glow("emissive_crystal", v=120, s=0.0, white=225, q=55, floor=65, mx=200)
    if name in ("undead_soul", "witch_pupil"):
        return glow("item_magic_glow", v=90, s=0.0, white=225, q=45, floor=70, mx=190)
    return glow("item_magic_glow", v=110, s=0.0, white=230, q=55, floor=70, mx=215, facet=0.40,
                smooth=(180, 235), blue=215)


# ------------------------------------------------------------------ small mods

def _bountiful(name, kind):
    if kind == "block":
        return S("wood_planks", merge=14)
    if name == "wax_seal":
        return S("item_food", smooth=(120, 180), blue=120, grain_color=0.04)
    if name.startswith("decree-unknown"):
        return glow("item_fabric", v=230, s=0.35, white=256, floor=60, mx=150, grain="fine")
    return PAPER


def _amendments(name):
    if name == "music_disc_fractured":
        return glow("terracotta", v=150, s=0.6, floor=90, mx=210, smooth=(150, 210))
    if name == "music_disk_spawner":
        return trim("wood_planks", seams=False)
    return PLASTIC


def _ftbquests(name, kind, path):
    if kind == "block":
        if name.startswith("barrier"):
            return glow("magic_stone_glow", v=120, s=0.4, floor=90, mx=200)
        if name in ("detector", "detector_on", "energy_input", "item_input"):
            return glow("machine_tech_glow", v=150, s=0.55, floor=90, mx=225, metal_mask="all")
        if name == "screen_front":
            return S("glass", smooth=(200, 235))
        if name in ("screen_side", "base_input", "fluid_input"):
            return "metal_dark"
        if name == "loot_crate_opener":
            return trim("wood_planks", seams=False)
        return "auto"
    if path.startswith("item/lootcrate/"):
        return "metal_dark" if name.endswith("_outline") else S("item_wood", smooth=(80, 150))
    if name == "book":
        return trim("item_armor_leather", GOLD, "brass")
    if name == "task_screen_configurator":
        return glow("item_magic_glow", v=170, s=0.4, floor=70, mx=170)
    return "auto"


def _books(name):
    if name in ("leaflet", "page", "obituary"):
        return PAPER
    return trim("item_armor_leather", GOLD, "brass")


def _moonlight(name, kind, path):
    if kind == "item":
        return None  # GUI slot ghosts
    if path.startswith("block/soft_fluids/"):
        if name.startswith("magma"):
            return "fluid_lava"
        if name.startswith("honey"):
            return S("slime_gel", smooth=(180, 230))
        if name.startswith(("xp", "dragon_breath")):
            return glow("fluid_water", v=120, s=0.0, white=256, floor=60, mx=150)
        return "fluid_water"
    if name == "spawn_box_block_on":
        return glow("machine_tech_glow", v=150, s=0.15, white=200, floor=70, mx=180)
    return "machine_metal"


def _foundation(name, kind):
    if name.startswith("toy_brick_box"):
        return CARDBOARD if kind == "block" else "item_fabric"
    if name == "toy_brick":
        return PLASTIC
    if name.startswith("creeper_plushie"):
        return "fabric_wool" if kind == "block" else "item_fabric"
    if name == "lamroc_wine":
        return "stained_glass"
    if name == "sink_faucet":
        return "metal_chrome"
    if name.startswith("wine_cooler"):
        if kind == "item":
            return trim("item_ingot_metal", GOLD, "brass", smooth=(150, 205))
        return "machine_brass"
    if name in ("hot_chocolate", "mulled_wine"):
        return S("terracotta", smooth=(150, 205), blue=0) if kind == "block" else "item_potion"
    if name.endswith("_present"):
        return trim("item_fabric", GOLD, "brass")
    return "auto"


def _kubejs(name, kind):
    if kind == "item":
        if name == "bucket_mask":
            return None
        if name == "bucket":
            return trim("item_ingot_metal")
        return "item_potion" if name == "bucket_fluid" else "item_gem"
    if "fluid" in name:
        return "fluid_water"
    if name.startswith("detector"):
        return glow("machine_tech_glow", v=150, s=0.55, floor=90, mx=220, metal_mask="all")
    return "metal_dark" if name == "base" else "terracotta"


# ---------------------------------------------------------------- easy_mob_farm

_RODS = {"copper_rod": "metal_copper", "gold_rod": "metal_gold", "iron_rod": "metal_iron",
         "netherite_rod": "metal_dark", "light_rod": "emissive_lamp", "skeleton_heads": "bone_fossil"}


def _mob_farm(name, kind, path):
    if kind == "block":
        if path.startswith("block/background/"):
            return {"grass": "grass_top", "sand": "sand_gravel", "water_still": "fluid_water"}.get(name, "auto")
        return _RODS.get(name, "auto")

    gold_frame = trim("item_ingot_metal", GOLD, "brass")
    if path.startswith("item/mob_capture_card/"):
        if name.startswith("creative"):
            return glow("item_magic_glow", v=220, s=0.4, floor=50, mx=140, f0=GOLD, metal_mask="brass")
        if name == "blank":
            return trim("item_wood", GOLD, "brass")
        return S("item_gem", facet=0.15, smooth=(130, 200), blue=40)
    if path.startswith("item/mob_catcher/"):
        if name.endswith("_active"):
            return glow("item_magic_glow", v=170, s=0.45, floor=90, mx=220, smooth=(150, 220))
        if name == "mystic_binding_crystal":
            return "item_gem"
        if name in ("ironbound_containment_cage", "void_binding_chain"):
            return "metal_dark"
        return gold_frame
    if path.startswith("item/upgrade/enhancement/"):
        if name.startswith("frog_catalyst_"):
            colour = name[len("frog_catalyst_"):-len("_enhancement")]
            if colour in ("yellow", "orange", "warm"):  # don't turn the frog itself into gold
                return "item_potion"
            return trim("item_potion", GOLD, "brass")
        if name == "experience_enhancement":
            return glow("item_potion", v=170, s=0.45, floor=70, mx=180)
        if name == "luck_enhancement":
            return glow("item_magic_glow", v=200, s=0.3, floor=50, mx=150)
        if name in ("egg_collector_enhancement", "pollen_trap_enhancement", "honey_harvester_frame_enhancement"):
            return "item_wood"
        if name in ("sheep_enhancement", "loot_enhancement"):
            return "item_fabric"
        if name == "honey_extractor_enhancement":
            return gold_frame
        return trim("item_ingot_metal")
    if path.startswith("item/upgrade/"):
        return trim("item_ingot_metal")
    if path.startswith("item/consumable/"):
        return "item_potion"
    return "item_armor_leather"  # card binders


def _parcool(name, kind):
    if kind == "block":
        return trim("wood_planks", seams=False)
    if "hook" in name:
        return "item_tool_metal" if name != "hook" else "metal_iron"
    if name == "parcool_guide":
        return PAPER
    if name.startswith("traceur_"):
        return "item_armor_leather"
    return "item_fabric"


def _aces(name):
    if name.startswith(("awakened_night_edge", "darkpulse")):
        return glow("item_sword_metal", v=140, s=0.5, floor=70, mx=190, f0=IRON)
    if name.startswith("affinity_ring"):
        return glow("item_magic_glow", v=170, s=0.55, floor=80, mx=210, smooth=(150, 220))
    if name in ("dragon_priest_stave", "example_staff"):
        return "item_magic_glow"
    if name == "part_blaze_core":
        return glow("item_magic_glow", v=180, s=0.5, floor=110, mx=235, f0=IRON, metal_mask="neutral")
    if name.startswith("scroll_") or name.endswith("_scroll"):
        return glow("item_fabric", v=190, s=0.6, floor=50, mx=150, grain="fine")
    if "spellbook" in name:
        return glow("item_armor_leather", v=215, s=0.4, floor=50, mx=150, f0=GOLD, metal_mask="brass")
    if name == "example_loot_bag":
        return "item_armor_leather"
    if name.startswith(("example_sheath", "example_gun", "example_curio")):
        return "metal_dark"
    return "auto"


# ------------------------------------------------------------------- classifier

def classify(namespace, rel_path, kind):
    """Preset name / override dict for one texture, or None to skip it."""
    name = rel_path.rsplit("/", 1)[-1][:-4]
    if "overlay" in name or name in ("missing_item", "empty"):
        return None

    if namespace == "minecraft":
        return _mc_block(name) if kind == "block" else _mc_item(name)
    if namespace == "vyx":
        return _vyx(name)
    if namespace == "farmersdelight":
        return _fd_block(name) if kind == "block" else _fd_item(name)
    if namespace == "sophisticatedstorage":
        return _storage_block(name, rel_path) if kind == "block" else _storage_item(name)
    if namespace == "sophisticatedbackpacks":
        return _backpack_block(name) if kind == "block" else _backpack_item(name)
    if namespace == "sophisticatedcore":
        if kind == "block":
            return glow("fluid_water", v=120, s=0.0, white=256, floor=60, mx=150)
        if name.startswith("ender_linker"):
            return glow("item_magic_glow", v=150, s=0.3, floor=60, mx=180 if name.endswith("bound") else 130,
                        smooth=(170, 230))
        return None  # GUI slot ghosts
    if namespace == "waystones":
        return _waystones(name, kind)
    if namespace == "lootr":
        return _lootr(name)
    if namespace == "endrem":
        return _endrem(name, kind)
    if namespace == "bountiful":
        return _bountiful(name, kind)
    if namespace == "amendments":
        return _amendments(name)
    if namespace == "ftbquests":
        return _ftbquests(name, kind, rel_path)
    if namespace == "ftblibrary":
        return "item_potion" if name == "fluid_container_base" else PLASTIC
    if namespace == "fieldguide" and name == "lens":
        return trim("item_gem", COPPER, "brass")
    if namespace == "guideme":
        return None if name == "noise" else _books(name)  # noise.png is a GUI shader input
    if namespace in ("fieldguide", "patchouli", "modonomicon"):
        if name.startswith("modonomicon_"):
            return glow("item_armor_leather", v=200, s=0.45, floor=50, mx=130, f0=GOLD, metal_mask="brass")
        return _books(name)
    if namespace == "gravestone":
        return PAPER if name == "obituary" else S("cobble", smooth=(55, 125))
    if namespace == "dummmmmmy":
        return "item_wood"
    if namespace == "explorerscompass":  # steel case
        return metal_item(IRON, smooth=(130, 195))
    if namespace == "naturescompass":  # carved wood and leaves, iron pin
        return trim("item_wood", smooth=(80, 160))
    if namespace == "moonlight":
        return _moonlight(name, kind, rel_path)
    if namespace == "foundation":
        return _foundation(name, kind)
    if namespace == "kubejs":
        return _kubejs(name, kind)
    if namespace == "easy_mob_farm":
        return _mob_farm(name, kind, rel_path)
    if namespace == "parcool":
        return _parcool(name, kind)
    if namespace == "cyclopscore":
        return None
    if namespace == "irons_lib":
        return "stone" if name == "statue_particle" else CARVED_WOOD
    if namespace == "aces_spell_utils":
        return _aces(name)
    return "auto"


# ----------------------------------------------------------------------- runner

_SHEET = [
    "minecraft:block/cave_vines_lit", "minecraft:block/flowering_azalea_top", "minecraft:block/poppy",
    "minecraft:block/lectern_front", "minecraft:item/gold_ingot", "minecraft:item/trial_key",
    "minecraft:item/nether_star", "minecraft:item/lava_bucket", "minecraft:item/golden_apple",
    "vyx:item/twilight_key", "vyx:item/tier_5_catalyst", "farmersdelight:block/stove_front_on",
    "farmersdelight:block/cooking_pot_side", "farmersdelight:block/tatami_even",
    "farmersdelight:item/diamond_knife", "farmersdelight:item/honey_glazed_ham",
    "sophisticatedstorage:block/oak_barrel_side", "sophisticatedstorage:item/iron_to_gold_tier_upgrade",
    "sophisticatedbackpacks:item/advanced_magnet_upgrade", "waystones:block/warp_stone",
    "waystones:block/andesite_waystone", "lootr:block/barrel_side", "lootr:block/old_opened_barrel_top",
    "endrem:item/cryptic_eye", "endrem:item/evil_eye", "naturescompass:item/naturescompass_00",
    "patchouli:item/book_blue", "easy_mob_farm:item/upgrade/enhancement/frog_catalyst_green_enhancement",
    "ftbquests:block/detector_on", "aces_spell_utils:item/awakened_night_edge",
]


def _contact_sheet(results, output_dir, path):
    by_name = {r["name"]: r for r in results if not r["error"]}
    wanted = []
    for short in _SHEET:
        ns, rel = short.split(":")
        full = f"assets/{ns}/textures/{rel}.png"
        if full in by_name:
            wanted.append(by_name[full])
    found = engine._collect_sources(["minecraft"], True)
    found.update(engine._collect_sources([n for n in NAMESPACES if n != "minecraft"], False))
    sources = {name: png for name, png, _ in engine._read_sources(found, [r["name"] for r in wanted])}
    entries = []
    for r in wanted:  # keep the curated order instead of the engine's per-preset sampling
        entries += engine._sheet_entries([r], sources, output_dir, 1)
    engine.make_contact_sheet(entries, path)
    print(f"  contact sheet: {path} ({len(entries)} rows)")


def run(output_dir="/tmp/vyx-pixlli-staging/vanilla_core",
        contact_sheet_path="/tmp/vyx-pbr-samples/sheet_vanilla_core.png"):
    """Render the whole domain and return the merged summary."""
    output_dir = os.path.abspath(output_dir)
    parts = [
        engine.process_domain("vanilla_core/minecraft", ["minecraft"], output_dir, classifier=classify,
                              vanilla_missing_only=True, max_workers=2),
        engine.process_domain("vanilla_core/mods", [n for n in NAMESPACES if n != "minecraft"], output_dir,
                              classifier=classify, max_workers=2),
    ]
    results = [r for p in parts for r in p["results"]]
    presets = collections.Counter()
    for p in parts:
        presets.update(p["presets"])
    summary = dict(
        domain="vanilla_core",
        count=sum(p["count"] for p in parts),
        skipped=sum(p["skipped"] for p in parts),
        errors=[e for p in parts for e in p["errors"]],
        mb=sum(p["mb"] for p in parts),
        animated=sum(p["animated"] for p in parts),
        presets=dict(presets.most_common()),
        results=results,
    )
    summary["generic_pct"] = 100.0 * presets["item_generic"] / max(1, summary["count"])
    print(f"[pixlli:vanilla_core] total {summary['count']} textures, {summary['skipped']} skipped, "
          f"{len(summary['errors'])} errors, {summary['mb']:.1f} MB, "
          f"item_generic {summary['generic_pct']:.2f}%")
    if contact_sheet_path:
        _contact_sheet(results, output_dir, contact_sheet_path)
    return summary


if __name__ == "__main__":
    sys.exit(1 if run()["errors"] else 0)
