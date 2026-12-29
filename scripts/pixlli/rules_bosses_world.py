"""Pixlli LabPBR material rules: bosses, dungeons, colonies and wildlife (23 namespaces).

``classify`` looks up, in order: the namespace's block/item table, the shared table for
that kind, then the engine's name heuristics. Patterns are searched in the path below
``block/`` or ``item/`` (without ".png"); the first match wins. Many names here are
opaque (Born in Chaos uses transliterated Russian) or name a UV-mapped model sheet, so
those rules were written from the texture art rather than from the word alone.

    /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_bosses_world.py
"""

from __future__ import annotations

import os
import re
import sys

from PIL import ImageFile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pixlli_engine import (  # noqa: E402
    CHROME, COPPER, GOLD, IRON, PLATINUM, SILVER, classify_default, process_domain,
)

NAMESPACES = [
    "minecolonies", "structurize", "domum_ornamentum", "cataclysm", "iceandfire", "graveyard",
    "born_in_chaos_v1", "legendary_monsters", "species", "friendsandfoes", "block_factorys_bosses",
    "wildernature", "naturalist", "mowziesmobs", "aquamirae", "bosses_of_mass_destruction",
    "illagerinvasion", "mobs_of_mythology", "crittersandcompanions", "creeperoverhaul",
    "endermanoverhaul", "mutantmonsters", "darkdoppelganger",
]

SKIP = object()  # rule result: leave the texture alone (GUI slot icons, blank placeholders)


def S(preset, **over):
    return {"preset": preset, **over} if over else preset


def E(v=150, s=0.4, white=240, q=50, floor=75, mx=220):
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


# emission shapes
EMBER = E(v=140, s=0.55, white=256, q=0, floor=100, mx=235)  # orange/red cracks in dark material
RUNE = E(v=130, s=0.40, white=245, q=45, floor=80, mx=220)  # saturated runes, eyes, gems
SOUL = E(v=150, s=0.30, white=235, q=40, floor=80, mx=225)  # cyan soul light, pale core included
GLINT = E(v=185, s=0.45, white=256, q=65, floor=45, mx=150)  # faint sheen on hot boss metal
FULL = E(v=0, s=0.0, white=0, q=0, floor=110, mx=235)  # dedicated emissive layers: every texel

# --------------------------------------------------------------------- materials

GLOSSY_SCALE = S("leather_hide", smooth=(115, 190), bevel=0.70, level=0.34, pom=40)
ITEM_SCALE = S("item_armor_leather", smooth=(125, 195), blue=12)
# rock and bone icons keep their material preset, with the flatter item-style tile edges
_ICON = dict(merge=10, crevice=0.17, highlight=0.065, ao=44)
ITEM_BONE = S("bone_fossil", smooth=(85, 150), grain_normal=0.26, **_ICON)
BONE_WEAPON = S("item_sword_metal", f0=0, grain="mineral", smooth=(80, 145), grain_normal=0.28)
STONE_WEAPON = S("item_tool_metal", f0=0, grain="mineral", smooth=(60, 125))
ITEM_STONE = S("stone", smooth=(55, 120), blue=15, **_ICON)
ITEM_PAPER = S("item_fabric", grain="fine", grain_normal=0.20, blue=60)
ITEM_WING = S("item_fabric", grain="organic", grain_normal=0.20, blue=185, smooth=(70, 130))
ITEM_CREATURE = S("item_armor_leather", smooth=(70, 140), blue=90)  # small animals: soft SSS
ITEM_DISC = S("item_potion", blue=0, smooth=(140, 205), grain="brushed")
ITEM_SLIME = S("item_potion", blue=215, grain="organic", grain_normal=0.14)


def ingot(f0, **kw):
    return S("item_ingot_metal", f0=f0, **kw)


def sword(f0=IRON, **kw):
    return S("item_sword_metal", f0=f0, **kw)


def tool(f0=IRON, **kw):
    return S("item_tool_metal", f0=f0, **kw)


def armor(f0=IRON, **kw):
    return S("item_armor_metal", f0=f0, **kw)


def mixed(f0=IRON, **kw):
    """Metal only where the art is grey: buckets with contents, clasps, gauges."""
    return S("item_ingot_metal", f0=f0, metal_mask="neutral", **kw)


PAPER = S("terracotta", grain_normal=0.16, grain_color=0.035, smooth=(50, 90), blue=60, pom=14, level=0.10)
SHOJI = S("fabric_wool", blue=200, grain_normal=0.20, grain_color=0.035, smooth=(60, 110))
THATCH = S("wood_stripped", grain_normal=0.55, grain_color=0.12, smooth=(45, 85), blue=40, pom=44, level=0.34)
SHINGLE_CLAY = S("brick", mortar=False, merge=11, level=0.42, bevel=0.72, pom=50, blue=28, smooth=(60, 130))
SLATE = S("deepslate", level=0.40, bevel=0.72, pom=48, smooth=(70, 145))
SANDSTONE = S("stone", grain="fine", blue=35, smooth=(45, 110))
SEASTONE = S("stone", smooth=(90, 165), blue=18, grain_color=0.07, merge=7)
PEARL = S("crystal_gem", facet=0.08, smooth=(165, 225), blue=90)
COIN_GOLD = S("metal_gold", merge=4.0, level=0.34, bevel=0.75, pom=38, grain="mineral")
COIN_SILVER = S("metal_silver", merge=4.0, level=0.34, bevel=0.75, pom=38, grain="mineral")
COIN_COPPER = S("metal_copper", merge=4.0, level=0.34, bevel=0.75, pom=38, grain="mineral")

# --------------------------------------------------------------- per-namespace

BLOCK: dict[str, list] = {}
ITEM: dict[str, list] = {}

# ---- colonies ---------------------------------------------------------------

BLOCK["minecolonies"] = [
    (r"^crops/", "plant_cutout"),
    (r"^liquid/", "fluid_water"),
    (r"^books/(paper|sketchbook|miners_hut_map)", PAPER),
    (r"^books/barrackstextures", "wood_planks"),
    (r"^books/|enchanting_table_book", "leather_hide"),
    (r"table_cloth|^cloth|construction_tape|sack|scarecrow", "fabric_wool"),
    (r"^coins", COIN_GOLD),
    (r"farmland", "soil_dirt"),
    (r"campfire", S("emissive_fire", emit=E(v=150, s=0.55, white=256, q=30, floor=110, mx=240))),
    (r"cartographer_globe", "wood_stripped"),
    (r"^mesh$|blockimplements|cook_utensils", "machine_metal"),
    (r"blockhutmixer|blockstonesmelter|blockalchemist|blockcook$|kitchen_restaurant", "stone"),
    (r"waypoints", "stone"),
    (r"block_|^block|table|postbox|stash|cartographer", "wood_planks"),
]
ITEM["minecolonies"] = [
    (r"^crops/|^food/|bread|dough|batter|pie$|compost", "item_food"),
    (r"large_.*bottle|magicpotion", "item_potion"),
    (r"^assistanthammer/diamond", "item_sword_gem"),
    (r"^assistanthammer/gold", tool(GOLD)),
    (r"^assistanthammer/iron", tool(IRON)),
    (r"magical_?arrow", S("item_magic_glow", emit=E(v=170, s=0.45, white=245, q=65, floor=55, mx=170))),
    (r"scrollmagic|scrollrune|mysticalsite", S("item_magic_glow", grain="woven")),
    (r"scroll|questlog|colonymap|clipboard|ancienttome|resourcescroll", ITEM_PAPER),
    (r"moneygold", ingot(GOLD)),
    (r"moneysilver", ingot(SILVER)),
    (r"moneybronze", ingot(COPPER)),
    (r"sceptergold", tool(GOLD)),
    (r"sceptersteel", tool(IRON)),
    (r"scepter|caliper", "item_tool_wood"),
    (r"sifter_mesh_diamond", "item_gem"),
    (r"sifter_mesh_iron", ingot(IRON)),
    (r"sifter_mesh_flint", ITEM_STONE),
    (r"sifter_mesh_string|mistletoe|hat$|shoes|leggins|legs|top$|pirate_(boots|cap|chest)|banner", "item_fabric"),
    (r"plate_armor", armor(IRON)),
    (r"iron_scimitar|spear", sword(IRON)),
    (r"chiefsword", sword(IRON)),
    (r"goggles", mixed(GOLD)),
    (r"scan_analyzer", mixed(IRON)),
    (r"deployer|scarecrow", "item_wood"),
]

BLOCK["structurize"] = [
    (r"^barrel_dec/", "wood_planks"),
    (r"substitution", PAPER),
    (r"timber_frame_paper", PAPER),
    (r"^bricks/", "brick"),
    (r"^cactus/", "wood_planks"),
    (r"^paperwall/.*_edge$", "wood_planks"),
    (r"^paperwall/", SHOJI),
    (r"gilded_blackstone_shingle", S("ore_metal", f0=GOLD)),
    (r"thatched_shingle", THATCH),
    (r"(slate|blackstone)_shingle", SLATE),
    (r"shingle", SHINGLE_CLAY),
    (r"^timberframe/", "wood_planks"),
]
ITEM["structurize"] = [
    (r"sceptergold|buildtool", tool(GOLD)),
    (r"sceptersteel|caliper|shapetool", tool(IRON)),
    (r"sceptertag", "item_tool_wood"),
    (r"barreldeco|door", "item_wood"),
]

BLOCK["domum_ornamentum"] = [
    (r"brick_extra|^brick/|^allbrick/", "brick"),
    (r"cobblestone", "cobble"),
    (r"paper", PAPER),
    (r"wheat", THATCH),
    (r"cactus|^door/|^trapdoor/|barrel", "wood_planks"),
]
ITEM["domum_ornamentum"] = [(r".", "item_wood")]

# ---- Cataclysm --------------------------------------------------------------

BLOCK["cataclysm"] = [
    (r"^altar_of_fire/altar_?fire_\d", "emissive_fire"),
    (r"altar_of_fire", S("magic_stone_glow", emit=EMBER)),
    (r"altar_of_(abyss|amethyst|void)|boss_respawner|void_stone|door_of_seal",
     S("magic_stone_glow", emit=RUNE)),
    (r"mechanical_fusion_anvil_layer", S("machine_tech_glow", emit=EMBER)),
    (r"mechanical_fusion_anvil|^emp$", "machine_tech_glow"),
    (r"abyssal_egg_layer", S("emissive_crystal", emit=FULL)),
    (r"abyssal_egg", GLOSSY_SCALE),
    (r"ancient_metal_block", S("metal_copper", level=0.30, bevel=0.75)),
    (r"black_steel_block", "metal_dark"),
    (r"ignitium_block", S("metal_gold", f0=IRON, emit=E(v=170, s=0.6, white=245, q=40, floor=90, mx=240))),
    (r"cursium_block", S("metal_iron", emit=E(v=170, s=0.55, white=240, q=55, floor=50, mx=170))),
    (r"witherite_block", S("metal_dark", emit=EMBER)),
    (r"enderite_block", S("obsidian", emit=RUNE)),
    (r"void_lantern", "emissive_lamp"),
    (r"void_crystal", "emissive_crystal"),
    (r"void_(infused|purpur)", S("brick", mortar=False, emit=E(v=170, s=0.65, white=256, q=55, floor=60, mx=180))),
    (r"(teleport|explosion|rune)_trap.*_on$", S("brick", mortar=False, emit=E(v=170, s=0.6, white=256, q=0, floor=110, mx=220))),
    (r"ignite_trap_top_on", S("stone", emit=EMBER)),
    (r"melting_netherrack", S("netherrack", emit=E(v=170, s=0.7, white=256, q=40, floor=110, mx=245))),
    (r"cursed_tombstone_on", S("magic_stone_glow", emit=SOUL)),
    (r"cursed_tombstone", "stone"),
    (r"frosted_stone|pointed_icicle", "ice_packed"),
    (r"obsidian", "obsidian"),
    (r"seastone.*(bricks|tiles)", S("brick", mortar=False, smooth=(90, 165), blue=18)),
    (r"seastone|goddess_statue", SEASTONE),
    (r"sandstone|poison_(dart|spear)", SANDSTONE),
    (r"chorus_stem", "wood_log"),
    (r"chorus_(planks|trapdoor)", "wood_planks"),
    (r"purpur", S("brick", mortar=False, blue=22, smooth=(60, 130))),
    (r"(end_stone|stone|stone_brick|blackstone)_pillar|polished_end_stone", "stone"),
    (r"end_stone|dungeon_block|stone_tiles", "brick"),
]
ITEM["cataclysm"] = [
    (r"^empty_.*slot$", SKIP),
    # glow layers and spectral doubles drawn over the model sheets
    (r"_layer$", S("item_magic_glow", emit=FULL)),
    (r"_ghost$", S("item_magic_glow", emit=FULL, blue=200)),
    (r"music_disc", ITEM_DISC),
    (r"bucket", mixed(IRON)),
    (r"ignitium_upgrade|cursium_upgrade", mixed(IRON, blue=0)),
    (r"ignitium_ingot", ingot(IRON, emit=E(v=180, s=0.55, white=250, q=55, floor=70, mx=190))),
    (r"cursium_ingot", ingot(IRON, emit=GLINT)),
    (r"ancient_metal_(ingot|nugget)", ingot(COPPER)),
    (r"(black_steel|enderite|witherite)_(ingot|nugget)", ingot(IRON)),
    (r"black_steel_(sword|targe)", sword(IRON)),
    (r"black_steel_", tool(IRON)),
    (r"ignitium_(boots|chestplate|elytra|helmet|leggings)", armor(IRON, emit=GLINT)),
    (r"cursium_(boots|chestplate|helmet|leggings)", armor(IRON, emit=GLINT)),
    (r"bone_reptile_", ITEM_BONE),
    (r"monstrous_helm", armor(IRON, emit=EMBER)),
    (r"bloom_stone|sturdy_boots|grips|gloves|belt_of", "item_armor_leather"),
    (r"incinerator|immolator", S("item_magic_glow", f0=IRON, grain="brushed", emit=E(v=170, s=0.55, white=245, q=60, floor=70, mx=200))),
    (r"final_fractal|zweiender|athame|annihilator", S("item_sword_gem", emit=E(v=165, s=0.45, white=245, q=60, floor=50, mx=160))),
    (r"soul_render|astrape|ceraunus(?!_)|brontes|wrath_of_desert", sword(IRON, emit=E(v=185, s=0.4, white=250, q=75, floor=50, mx=160))),
    (r"(void|infernal|nether)_?forge", S("item_tool_metal", f0=IRON, emit=E(v=170, s=0.6, white=256, q=65, floor=60, mx=180))),
    (r"ceraunus_chain|ancient_spear|khopesh|tidal_claws|meat_shredder|gauntlet|assu?a?lt_shoulder|laser_gatling|bulwark|azure_sea_shield",
     sword(IRON)),
    (r"coral_spear", "item_sword_gem"),
    (r"cursed_bow", "item_wood"),
    (r"void_scatter_arrow", "item_magic_glow"),
    (r"(abyss|cursed|desert|flame|mech|monstrous|storm|void)_eye", S("item_magic_glow", emit=RUNE)),
    (r"essence_of|void_core|soul_amulet|abyssal_sacrifice|sandstorm_in|lava_power|dying_ember|burning_ashes",
     "item_magic_glow"),
    (r"necklace|ring_of|chain_of|vitality_ankh|strange_key", mixed(GOLD)),
    (r"lacrima|void_shard|overgrown_geode|crystallized_coral", "item_gem"),
    (r"meat|lionfish$", "item_food"),
    (r"blood_clot", ITEM_SLIME),
    (r"tombstone|door_of_seal", ITEM_STONE),
    (r"bone|skull|horn|claw|spike|icicle|jaw|shell|coral", ITEM_BONE),
]

# ---- Ice and Fire ------------------------------------------------------------

BLOCK["iceandfire"] = [
    (r"(deepslate_)?silver_ore", None),  # filled in below: needs the deepslate host
    (r"sapphire_ore", "ore_gem"),
    (r"(amethyst|sapphire)_block", "crystal_gem"),
    (r"raw_silver_block", S("metal_silver", grain="mineral", grain_normal=0.45, smooth=(100, 165), level=0.34)),
    (r"silver_block", "metal_silver"),
    (r"goldpile", COIN_GOLD),
    (r"silverpile", COIN_SILVER),
    (r"copper_pile", COIN_COPPER),
    (r"dragonsteel_fire", S("metal_chrome", emit=E(v=235, s=0.0, white=250, q=60, floor=50, mx=130))),
    (r"dragonsteel_lightning", S("metal_chrome", emit=E(v=225, s=0.15, white=250, q=60, floor=45, mx=120))),
    (r"dragonsteel", "metal_chrome"),
    (r"(dragon|serpent)scale", GLOSSY_SCALE),
    (r"dragon_bone_block", "bone_fossil"),
    (r"dragonforge_fire_core$", "emissive_fire"),
    (r"dragonforge_(ice|lightning)_core$", "emissive_crystal"),
    (r"dragonforge_fire_input_active", S("brick", mortar=False, emit=E(v=160, s=0.55, white=256, q=60, floor=100, mx=230))),
    (r"dragonforge_(ice|lightning)_input_active", S("brick", mortar=False, emit=E(v=160, s=0.6, white=256, q=60, floor=100, mx=230))),
    (r"dragonforge", "brick"),
    (r"lightning_stone", S("magic_stone_glow", emit=E(v=150, s=0.45, white=256, q=55, floor=60, mx=180))),
    (r"dread_spawner", S("magic_stone_glow", emit=SOUL)),
    (r"dread_torch", S("emissive_fire", emit=E(v=150, s=0.5, white=240, q=0, floor=130, mx=245))),
    (r"burnt_torch", "wood_log"),
    (r"dread_stone_(bricks|tile)|dread_skull", "brick"),
    (r"dread_stone", "stone"),
    (r"leaves", "foliage_leaves"),
    (r"(sapling|lily)$", "plant_cutout"),
    (r"(planks|lectern)", "wood_planks"),
    (r"log", "wood_log"),
    (r"^(dragon_ice|frozen)", "ice_packed"),
    (r"^ash$", "sand_gravel"),
    (r"(chared|crackled)_cobblestone", "cobble"),
    (r"(chared|crackled)_(gravel)", "sand_gravel"),
    (r"(chared|crackled)_(dirt|grass)", "soil_dirt"),
    (r"^(chared_stone|crackled|crackled_stone)$", "stone"),
    (r"graveyard_soil", "soil_dirt"),
    (r"^jar", "glass"),
    (r"^nest", THATCH),
]
BLOCK["iceandfire"][0] = (r"^silver_ore", S("ore_metal", f0=SILVER))
BLOCK["iceandfire"].insert(0, (r"^deepslate_silver_ore", S("ore_metal", f0=SILVER, host="deepslate")))

_DRAGONSTEEL = {"fire": E(v=215, s=0.25, white=250, q=70, floor=45, mx=130),
                "lightning": E(v=200, s=0.25, white=250, q=70, floor=45, mx=130)}
ITEM["iceandfire"] = [
    (r"easy_mob_farm/", ITEM_PAPER),
    # dragon armour (worn by the dragon), by material
    (r"dragonarmor_copper", armor(COPPER)),
    (r"dragonarmor_gold", armor(GOLD)),
    (r"dragonarmor_silver", armor(SILVER)),
    (r"dragonarmor_iron", armor(IRON)),
    (r"dragonarmor_netherite", armor(IRON, smooth=(110, 165))),
    (r"dragonarmor_diamond", "item_gem"),
    *((rf"dragonarmor_dragonsteel_{k}", armor(CHROME, emit=v)) for k, v in _DRAGONSTEEL.items()),
    (r"dragonarmor_dragonsteel", armor(CHROME)),
    # hippogryph armour
    (r"diamond_hippogryph", "item_gem"),
    (r"gold_hippogryph", armor(GOLD)),
    (r"(iron|netherite)_hippogryph", armor(IRON)),
    (r"leather_hippogryph", "item_armor_leather"),
    # dragonsteel gear
    *((rf"dragonsteel_{k}_(sword)", sword(CHROME, emit=v)) for k, v in _DRAGONSTEEL.items()),
    *((rf"dragonsteel_{k}_(axe|hoe|pickaxe|shovel)", tool(CHROME, emit=v)) for k, v in _DRAGONSTEEL.items()),
    *((rf"dragonsteel_{k}_ingot", ingot(CHROME, emit=v)) for k, v in _DRAGONSTEEL.items()),
    *((rf"dragonsteel_{k}_(boots|chestplate|helmet|leggings)", armor(CHROME, emit=v)) for k, v in _DRAGONSTEEL.items()),
    (r"dragonsteel_.*sword", sword(CHROME)),
    (r"dragonsteel_.*(axe|hoe|pickaxe|shovel)", tool(CHROME)),
    (r"dragonsteel_.*ingot", ingot(CHROME)),
    (r"dragonsteel_", armor(CHROME)),
    # silver / copper
    (r"armor_silver_metal", armor(SILVER)),
    (r"armor_copper_metal", armor(COPPER)),
    (r"silver_sword", sword(SILVER)),
    (r"silver_(axe|hoe|pickaxe|shovel)", tool(SILVER)),
    (r"silver_(ingot|nugget)", ingot(SILVER)),
    (r"raw_silver", ingot(SILVER, smooth=(100, 165), grain="mineral")),
    (r"copper_sword", sword(COPPER)),
    (r"copper_(axe|hoe|pickaxe|shovel)", tool(COPPER)),
    (r"copper_(ingot|nugget)", ingot(COPPER)),
    # dragonbone (matte bone, elemental variants smoulder)
    (r"dragon_sword_(fire|lightning)", S("item_sword_metal", f0=0, grain="mineral", smooth=(85, 150), emit=E(v=175, s=0.6, white=256, q=65, floor=70, mx=190))),
    (r"dragon_sword_ice", S("item_sword_metal", f0=0, grain="mineral", smooth=(110, 185), emit=E(v=190, s=0.45, white=256, q=70, floor=40, mx=120))),
    (r"dragon_(sword|axe|hoe|pickaxe|shovel)|dragonbone_(bow|arrow)|amphithere_macuahuitl|hippogryph_sword", BONE_WEAPON),
    (r"sword|dagger", sword(IRON)),
    # scale and hide gear
    (r"armor_|deathworm_.*_(boots|chestplate|helmet|leggings)|^tide_.*_(boots|chestplate|helmet|leggings)", ITEM_SCALE),
    (r"troll_leather|^leather|earplugs|blindfold", "item_armor_leather"),
    (r"sheep_", "item_fabric"),
    (r"^(sea_serpent_)?scales_|shiny_scales|deathworm_chitin|^deathworm_(white)$|dragonegg|_egg", ITEM_SCALE),
    (r"summon_crystal.*active", "item_magic_glow"),
    (r"summon_crystal|amythest_gem|^sapphire$|dread_shard", "item_gem"),
    (r"ghost_cream", "item_food"),
    (r"ghost_(ingot)", ingot(IRON, emit=E(v=160, s=0.25, white=235, q=55, floor=50, mx=150))),
    (r"ectoplasm|pixie_dust$|siren_tear|wither_shard", "item_magic_glow"),
    (r"(blood|venom|milky_tea)", "item_potion"),
    (r"jar", S("item_potion", blue=0)),
    (r"meat|heart|stew|cannoli|meal|ambrosia|rotten_egg|cooked_", "item_food"),
    (r"summon|staff|scepter|wand|seeker|dragon_stick", S("item_magic_glow", grain="wood_h")),
    (r"feather|pixie_wings|manuscript|bestiary|queen_icon", ITEM_PAPER),
    (r"weezer", ITEM_DISC),
    (r"cockatrice_eye", "item_magic_glow"),
    (r"cyclops_eye", "item_gem"),
    (r"tounge", "item_food"),
    (r"_fin$", ITEM_SCALE),
    (r"skull|head$|bone|witherbone|fang|tooth|talon|tusk|horn|rattle", ITEM_BONE),
    (r"chain|dread_key|flute|trident", mixed(IRON)),
    (r"arrow|spear|slapper|bow", "item_wood"),
    (r"statue", ITEM_STONE),
]

# ---- Graveyard ----------------------------------------------------------------

BLOCK["graveyard"] = [
    (r"coffin$", "wood_planks"),
    (r"(planks|door|trapdoor).*smoldering", S("wood_planks", emit=EMBER)),
    (r"stripped.*smoldering", S("wood_stripped", emit=EMBER)),
    (r"log.*smoldering", S("wood_log", emit=EMBER)),
    (r"smoldering_debris", S("netherrack", blue=12, emit=EMBER)),
    (r"^dark_iron|brazier|candle_holder", "metal_dark"),
    (r"bloody_altar", S("stone", smooth=(90, 195), blue=12)),
    (r"altar|pedestal|sarcophagus|corrupted_stone", "stone"),
    (r"skeleton|ossuary|bone", "bone_fossil"),
    (r"terracotta|urn", "terracotta"),
    (r"lore_book_cover", "leather_hide"),
    (r"lore_book", PAPER),
    (r"stripped", "wood_stripped"),
    (r"log", "wood_log"),
    (r"planks|door|trapdoor|^arrow|^index", "wood_planks"),
]
ITEM["graveyard"] = [
    (r"bone_dagger", BONE_WEAPON),
    (r"dark_iron_ingot", ingot(IRON)),
    (r"dark_iron_door", armor(IRON)),
    (r"soul_fire_brazier", S("item_magic_glow", f0=IRON, emit=SOUL)),
    (r"fire_brazier", S("item_magic_glow", f0=IRON, emit=EMBER)),
    (r"vial", "item_potion"),
    (r"diary", ITEM_PAPER),
    (r"corruption", "item_magic_glow"),
    (r"disc", ITEM_DISC),
    (r"door", "item_wood"),
    (r"ossuary", ITEM_BONE),
]

# ---- Born in Chaos -------------------------------------------------------------

_BIC_GLASS = S("stained_glass")
BLOCK["born_in_chaos_v1"] = [
    (r"^name|name$", "stone"),  # engraved name plates on the gravestones
    (r"tombstone(fubukibanzai|rotborne)", S("magic_stone_glow", emit=E(v=150, s=0.6, white=256, q=0, floor=90, mx=200))),
    (r"^tombstone|^thegentlemanfrog", "stone"),
    (r"^tiemnyikirpich|mossbric", "brick"),  # dark brick
    (r"^opdosk|^scorched_door", "wood_planks"),
    (r"smoldering_scorched_wood", S("wood_log", emit=EMBER)),
    (r"^brievno|^obtes", "wood_log"),  # log, log end
    (r"^obdreve|^luk$", "wood_stripped"),
    (r"^ticwaz[23]$", S("mushroom_organic", emit=E(v=170, s=0.55, white=250, q=72, floor=90, mx=230))),  # lit jack faces
    (r"^ticwa|rotteninfernalpumpkin", "mushroom_organic"),  # pumpkin
    (r"^vitrag", _BIC_GLASS),  # stained glass
    (r"^doors[12]", "glass"),
    (r"argilitlit", "emissive_lamp"),
    (r"felsoil", S("magic_stone_glow", emit=E(v=140, s=0.6, white=256, q=60, floor=65, mx=190))),
    (r"dark_metal_deposit", S("ore_metal", f0=IRON)),
    (r"^deepslated", S("ore_gem", host="deepslate")),
    (r"^diamondort", "ore_gem"),
    (r"bloktiemnoistali|^rehet|houndtrap", "metal_dark"),  # dark steel block, grate
    (r"bonereb|chieriepov|sviazka_kostiei|boncolerstaf|skull(?!breaker)|stormcallershorn", "bone_fossil"),
    (r"cobwebby_cobblestone", "cobble"),
    (r"cobwebcover", "fabric_wool"),
    (r"snowman", "snow"),
    (r"dark_ice", "ice_packed"),
    (r"marigolds|rivermint", "plant_cutout"),
    (r"rottensoil", "soil_dirt"),
    (r"puddle", "slime_gel"),
    (r"nutcracker", "wood_planks"),
    (r"pumpkinstaff|nuthammer", "item_tool_wood"),
    (r"pumpkinheadsaber|pumpkinpistol", tool(GOLD, metal_mask="brass")),
    (r"spiderbite|sweetness|shellspikes", "item_sword_gem"),
    (r"executionersgreatax|frostbittenblade|greatdarksword|scythe|soulsaber|shellmace|skullbreaker|pitchfork|hayfork|molott|seciradd",
     sword(IRON)),
]
ITEM["born_in_chaos_v1"] = [
    (r"^tiemny", armor(IRON, smooth=(110, 170))),  # dark-steel armour set
    (r"tiemnoistali", ingot(IRON)),  # dark-steel ingot / nugget / plate
    (r"darkmetalnugget|darkrod|darkupgrade", ingot(IRON)),
    (r"kozhamonstra", "item_armor_leather"),
    (r"^fon2|^fonan|^lampf", S("item_magic_glow", emit=E(v=150, s=0.5, white=245, q=40, floor=90, mx=220))),
    (r"^fon", "item_armor_metal"),
    (r"evilometer", mixed(IRON)),
    (r"^(allcharm|charm)", mixed(SILVER)),
    (r"elixir|bombbotl|botlintocs|chaoscomponent|potion|magicalenergy|shake_but|decoction|stimulusbomb|transmut", "item_potion"),
    (r"frostbitten_blade", S("item_sword_gem", emit=E(v=190, s=0.3, white=252, q=75, floor=40, mx=120))),
    (r"spiritsword|carrot_sword|drizzlingsweetness|sweet_(sword|axe)", "item_sword_gem"),
    (r"bonruk|shell_mace", BONE_WEAPON),
    (r"darcpos|nut_hammer|birch_branches", "item_wood"),
    (r"staff|pumpkinstaff", S("item_magic_glow", grain="wood_h", emit=E(v=165, s=0.6, white=250, q=75, floor=45, mx=150))),
    (r"sword|svor|dagger|warblade|saber|soulbane|spider_bite|stophammer|antimob|magicarrowskull|excessflyswatter|molott|hayforkit",
     sword(IRON)),
    (r"scythe|_axe|hammer|woodsplitter|pumpkin(_pistol|handgun)", tool(IRON)),
    (r"magicarrow", "item_magic_glow"),
    (r"^spinyshell", ITEM_BONE),
    (r"nightmare(boots|pants|robe)", "item_armor_leather"),
    (r"nightmaremask|stalkerskull|shattered_skull|skull_item|boneheart|fusedbone|lifestealerbone|fang|horn|koghot|mandible|totiemsmierti|spiritguideskull|^cloun",
     ITEM_BONE),
    (r"hat$|^hats$|sombrero|rabbit_ears|cobwebcover|bag$|krampusbag|creepy_gift|exorcism|sprucecowboy|missionaryicon|squire",
     "item_fabric"),
    (r"candy|cookie|pepper|chocolate|icecream|maggot|flesh|fish|teeth|egg|gingerbread|cake|stomach|petals|chaossemt|pumpkinbullet|flowertransformation",
     "item_food"),
    (r"puddle", ITEM_SLIME),
    (r"shard$|diamondtglas|deceived_hopes|summoners_orb|^chaos$", "item_gem"),
    (r"gravestone|burythemall|^struc", ITEM_STONE),
    (r"doorsi|locdooor", "item_wood"),
    (r"disc", ITEM_DISC),
    (r"pamkinm|darkcharge|darkatrium", mixed(IRON)),
    (r"eye|ember|dust|powder|spiritsol|phantom_bomb|doubletrouble|icon$", S("item_magic_glow", emit=E(v=170, s=0.55, white=250, q=70, floor=45, mx=160))),
]

# ---- Legendary Monsters ----------------------------------------------------------

BLOCK["legendary_monsters"] = [
    (r"skeletosaurus_egg", "bone_fossil"),
    (r"dripstone_(bricks|brick_pillar|tiles)", "brick"),
    (r"dripstone", "stone"),
    (r"annihilation_lantern", "emissive_lamp"),
    (r"spike_trap_bottom|spike_trap_side_bottom|spike_trap_top$|spike_trap_top_off", "wood_planks"),
    (r"spike_trap|swinging_axe", "metal_iron"),
    (r"bronzite_block", S("metal_copper", level=0.30, bevel=0.75)),
    (r"enderitium_block", S("metal_iron", smooth=(130, 190))),
    (r"enderitium_ore", S("ore_metal", f0=IRON, host="endstone")),
    (r"indestructible", "metal_dark"),
    (r"cloud_block", "snow"),
    (r"cloud_bricks", S("brick", mortar=False, blue=90, smooth=(90, 140))),
    (r"cobbled_enderstone", "cobble"),
    (r"enderstone_bricks|chiseled_enderstone_bricks", "brick"),
    (r"enderstone|diorite", "stone"),
    (r"end_portal_frame|ender_anchor", S("magic_stone_glow", emit=E(v=190, s=0.35, white=256, q=80, floor=50, mx=160))),
    (r"teleport_machine_glow", S("emissive_crystal", emit=FULL)),
    (r"teleport_machine", "machine_tech_glow"),
    (r"soul_candle", S("emissive_fire", emit=E(v=170, s=0.6, white=256, q=40, floor=100, mx=235))),
    (r"somber_trapdoor", "metal_dark"),
]
ITEM["legendary_monsters"] = [
    (r"_background$", ITEM_STONE),
    (r"disc", ITEM_DISC),
    (r"bucket", mixed(IRON)),
    (r"bread|chorus_fruit|cap_part", "item_food"),
    (r"bottle|bottled", "item_potion"),
    (r"upgrade_template|guide_book", ITEM_PAPER),
    (r"rune", S("item_magic_glow", grain="mineral", emit=RUNE)),
    (r"eye_(of|crystal)", S("item_magic_glow", emit=E(v=170, s=0.45, white=245, q=65, floor=55, mx=170))),
    (r"fiery_jaw", tool(IRON, emit=EMBER)),
    (r"long_stick", "item_wood"),
    (r"lava_eaters", "item_armor_leather"),
    (r"skeletosaurus|bone|withered_(horn|ribcage)|^img|ancient_spike|shulker_shell", ITEM_BONE),
    (r"great_frost|primal_ice|void_sword|chorus_blade", S("item_sword_gem", emit=E(v=185, s=0.45, white=250, q=75, floor=45, mx=140))),
    (r"void_gem|enderitium_gem|crystal|heart_of_tornado|portal_shard", "item_gem"),
    (r"corrupted_soul|cloud_rod|wand_of_clouds|tesseract|entity_warper", S("item_magic_glow", emit=E(v=175, s=0.3, white=245, q=60, floor=55, mx=170))),
    (r"bronzite_ingot", ingot(COPPER)),
    (r"bronzite_sword", sword(COPPER)),
    (r"bronzite_", tool(COPPER)),
    (r"enderitium.*(ingot)|raw_enderitium", ingot(IRON)),
    (r"enderitium_sword", sword(IRON)),
    (r"enderitium_", tool(IRON)),
    (r"(molten_metal_ingot|metal_debris)", ingot(IRON)),
    (r"somber_(key|trapdoor)", ingot(GOLD)),
    (r"golden_halbert", sword(GOLD)),
    (r"mossy.*hammer|mossyhammer", STONE_WEAPON),
    (r"totem_of_moss|nature_crystal|mossy_chestplate", ITEM_STONE),
    (r"annihilator|atmospheric|fiery_boots|helmet|mask", armor(IRON)),
    (r"shield|summoner|buckler", mixed(IRON)),
    (r"soul_candle", "item_magic_glow"),
    (r"sand_?(stone_shard|cannon)|dripstone_shard", ITEM_STONE),
    (r"cannon|atom_splitter", tool(IRON, metal_mask="neutral")),
    (r"sword|blade|anchor", sword(IRON)),
    (r"axe|scythe|sickle|javelin", tool(IRON)),
]

# ---- Block Factory's Bosses -------------------------------------------------------

BLOCK["block_factorys_bosses"] = [
    (r"^invisible$", SKIP),
    (r"planks_wet", S("wood_planks", smooth=(120, 205), blue=5)),
    (r"planks|^plank$|guardrail|steering_wheel|^shield$", "wood_planks"),
    (r"_emissive$", S("emissive_crystal", emit=FULL)),
    (r"arena_door", "stone"),
    (r"candles_sheet|torch", S("emissive_fire", emit=E(v=190, s=0.55, white=256, q=60, floor=110, mx=240))),
    (r"ship_lantern", S("emissive_lamp", emit=E(v=200, s=0.3, white=235, q=70, floor=100, mx=240))),
    (r"big_chains|large_sword|^prison_door$", "metal_iron"),
    (r"rusty", "metal_rusted"),
    (r"cannonball|under_metal|guard_shield", "metal_dark"),
    (r"coin_pile", COIN_GOLD),
    (r"^gold$", "metal_gold"),
    (r"skull|skelly|bones|corpse", "bone_fossil"),
    (r"banner|rope|^net$", "fabric_wool"),
    (r"ice", "ice_packed"),
    (r"vase", "terracotta"),
]
ITEM["block_factorys_bosses"] = [
    (r"^null$", SKIP),
    (r"spawn_egg/.*(cage|anchor)", mixed(IRON)),
    (r"kraken_cannon", tool(IRON, metal_mask="neutral")),
    (r"spawn_egg/", ITEM_BONE),
    (r"dragon_bone_", S("item_armor_leather", smooth=(85, 150), emit=E(v=185, s=0.7, white=256, q=70, floor=70, mx=180))),
    (r"dragon_bone$", ITEM_BONE),
    (r"dragon_shank", "item_food"),
    (r"^knight_(boots|chestplate|helmet|leggings)", armor(IRON)),
    (r"^knight(_angry)?$", armor(IRON, emit=SOUL)),
    (r"^(dragon|kraken|worm)(_angry)?$", ITEM_SCALE),
    (r"^yeti", S("item_fabric", blue=60)),
    (r"^skull$|tooth", ITEM_BONE),
    (r"tentacle", ITEM_SCALE),
    (r"ice_gauntlet", "item_gem"),
    (r"sandworm_gauntlet", ITEM_SCALE),
    (r"torch", S("item_magic_glow", grain="wood_h", emit=E(v=200, s=0.45, white=245, q=70, floor=100, mx=220))),
    (r"arena_key|trial_key", ingot(IRON, emit=SOUL)),
    (r"arena_door", ITEM_STONE),
    (r"^star$", "item_magic_glow"),
    (r"timer", mixed(GOLD)),
    (r"^ranged$", "item_wood"),
    (r"rope", "item_fabric"),
    (r"sword|saber|dagger|trident", sword(IRON)),
]

# ---- Bosses of Mass Destruction -----------------------------------------------------

BLOCK["bosses_of_mass_destruction"] = [
    (r"altar_lit", S("magic_stone_glow", emit=SOUL)),
    (r"altar", "stone"),
    (r"bricks", "brick"),
    (r"blackstone", "stone"),
    (r"monolith|levitation|mob_ward|obsidilith_rune", S("magic_stone_glow", emit=E(v=150, s=0.45, white=245, q=65, floor=60, mx=180))),
    (r"obsidilith", "stone"),
    (r"vine|lily", "plant_cutout"),
]
ITEM["bosses_of_mass_destruction"] = [
    (r"ancient_anima|soul_star|blazing_eye|charged_ender_pearl", "item_magic_glow"),
    (r"nectar", "item_potion"),
    (r"crystal_fruit|obsidian_heart", "item_gem"),
    (r"spear", sword(IRON)),
    (r"void_thorn", "item_sword_gem"),
    (r"monolith|mob_ward", ITEM_STONE),
]

# ---- Mowzie's Mobs ----------------------------------------------------------------

BLOCK["mowziesmobs"] = [
    (r"grottol", "crystal_gem"),
    (r"raked_sand", "sand_gravel"),
    (r"thatch", THATCH),
    (r"clawed_log", "wood_log"),
    (r"painted_acacia", "wood_planks"),
    (r"gong", S("metal_gold", metal_mask="brass")),
]
ITEM["mowziesmobs"] = [
    (r"umvuthana_mask", "item_wood"),
    (r"sol_visage|grant_suns", S("item_magic_glow", f0=GOLD, emit=E(v=200, s=0.45, white=245, q=60, floor=80, mx=210))),
    (r"wrought_axe", tool(IRON, smooth=(110, 165))),
    (r"wrought", armor(IRON, smooth=(110, 165))),
    (r"gong", mixed(GOLD)),
    (r"grottol|icecrystal", "item_gem"),
    (r"glowing_jelly", S("item_magic_glow", blue=220)),
    (r"earthrend", ITEM_STONE),
    (r"geomancer_beads", "item_gem"),
    (r"geomancer|plushie", "item_fabric"),
    (r"monkey_paw", S("item_magic_glow", grain="cells", emit=E(v=200, s=0.0, white=225, q=80, floor=60, mx=170))),
    (r"naga_fang", ITEM_BONE),
    (r"foliaath_seed", "item_food"),
    (r"disc", ITEM_DISC),
    (r"spear|dart|blowgun|rod|rake|staff", "item_wood"),
    (r"logo|mob_remover", S("item_generic")),
]

# ---- Aquamirae ----------------------------------------------------------------------

BLOCK["aquamirae"] = [
    (r"frozen_chest", "ice_packed"),
    (r"chest", "wood_planks"),
    (r"jar", "glass"),
    (r"luminescent", "emissive_lamp"),
    (r"bud_rare", S("plant_cutout", emit=E(v=200, s=0.6, white=256, q=60, floor=70, mx=180))),
    (r"painting", "fabric_wool"),
    (r"oxyhelium|wisteria", "plant_cutout"),
    (r"pouch", "leather_hide"),
]
ITEM["aquamirae"] = [
    (r"disc", ITEM_DISC),
    (r"abyssal_upgrade|terrible_upgrade", ITEM_STONE),
    (r"abyssal_amethyst", "item_gem"),
    (r"abyssal_", armor(IRON, emit=E(v=200, s=0.45, white=250, q=75, floor=50, mx=150))),
    (r"terrible_(boots|chestplate|helmet|leggings)", ITEM_SCALE),
    (r"salvager_(boots|helmet)", armor(COPPER)),
    (r"salvager_", "item_fabric"),
    (r"dreadwake|shatter(blade|spike)", S("item_sword_gem", emit=E(v=180, s=0.5, white=250, q=70, floor=55, mx=170))),
    (r"terrible_|remnant_saber", BONE_WEAPON),
    (r"dagger|trident|tidepiercer|blade", "item_sword_gem"),
    (r"jawbreaker", "item_food"),
    (r"frozen_key|maelstrom_vestige|niveis_tear", "item_gem"),
    (r"rune|echo", S("item_magic_glow", grain="mineral")),
    (r"luminescent", S("item_magic_glow", emit=SOUL)),
    (r"fang|bones|shell_horn|^fin$", ITEM_BONE),
    (r"^esca$|moth_jar", "item_potion"),
    (r"spinefish|skewer|stew|casserole|jelly|squid", "item_food"),
    (r"paiting|scroll", ITEM_PAPER),
    (r"pouch", "item_armor_leather"),
    (r"oxyhelium|wisteria|maze_rose", S("item_food", blue=150)),
]

# ---- Species ------------------------------------------------------------------------

BLOCK["species"] = [
    (r"grass_block_top|moss_block", "grass_top"),
    (r"grass_block", "soil_dirt"),
    (r"mushroom", "mushroom_organic"),
    (r"grass|trooper", "plant_cutout"),
    (r"birt_nest", THATCH),
    (r"birtday_cake", S("mushroom_organic", grain="fine", smooth=(80, 150))),
    (r"bone_(spike|vertebra)|fossilized|footprint", "bone_fossil"),
    (r"chaindelier_bottom", S("emissive_lamp", emit=E(v=180, s=0.35, white=235, q=60, floor=90, mx=230))),
    (r"chaindelier", "metal_dark"),
    (r"cranktrap", "machine_metal"),
    (r"cruncher_pellet", "crystal_gem"),
    (r"cracked_heated", S("stone", emit=E(v=170, s=0.45, white=256, q=75, floor=50, mx=140))),
    (r"petrified_egg", "stone"),
    (r"(cruncher|springling|wraptor)_egg", GLOSSY_SCALE),
    (r"fossil_mount.*(front|top_open|cruncher|goober|sniffer|springling)", "wood_planks"),
    (r"fossil_(side|top|bottom)", "soil_dirt"),
    (r"frozen_", S("leather_hide", smooth=(120, 200), blue=110)),
    (r"ichor", "slime_gel"),
    (r"kinetic_core", "machine_tech_glow"),
    (r"suspicious_sand", "sand_gravel"),
    (r"speclight_(glow|on)$", "emissive_lamp"),
    (r"speclight", "metal_dark"),
    (r"spectre_glow", S("emissive_lamp", emit=FULL)),
    (r"spectralibur_(glow|particle)", S("emissive_crystal", emit=FULL)),
    (r"pedestal_(active|powered)", S("magic_stone_glow", emit=SOUL)),
    (r"pedestal", "stone"),
]
_SPECIES_WICKED = E(v=200, s=0.55, white=250, q=60, floor=65, mx=190)
ITEM["species"] = [
    (r"^empty_slot/", SKIP),
    (r"advancements/|logo", mixed(IRON)),
    (r"painting/", ITEM_PAPER),
    (r"disc|disk", ITEM_DISC),
    (r"bucket", mixed(IRON)),
    (r"cranktrap", mixed(IRON)),
    (r"spectralibur", S("item_sword_metal", f0=IRON, emit=E(v=170, s=0.4, white=240, q=0, floor=110, mx=220))),
    (r"crankbow|fossil_stand|deflector", "item_wood"),
    (r"harpoon", sword(IRON, metal_mask="neutral")),
    (r"coil|broken_links", ingot(COPPER, metal_mask="all")),
    (r"wicked_|monster_meal|smoke_bomb", S("item_magic_glow", emit=_SPECIES_WICKED)),
    (r"hopelight|speclight|fractured|buddy", S("item_magic_glow", emit=E(v=200, s=0.6, white=235, q=40, floor=80, mx=220))),
    (r"potion|ichor", "item_potion"),
    (r"cake", "item_food"),
    (r"fossilized|footprint", ITEM_STONE),
    (r"petrified_egg", ITEM_STONE),
    (r"_egg", ITEM_SCALE),
    (r"pinecone", "item_wood"),
    (r"tongue", "item_food"),
    (r"fang", ITEM_BONE),
]

# ---- Friends & Foes, Wilder Nature, Naturalist ---------------------------------------

BLOCK["friendsandfoes"] = [
    (r"beehive_front_honey", S("wood_planks", smooth=(90, 210))),
    (r"beehive", "wood_planks"),
    (r"(weathered|oxidized)_lightning_rod", S("metal_copper", f0=0, grain="mineral", grain_normal=0.4, smooth=(60, 115))),
    (r"lightning_rod", "metal_copper"),
    (r"_egg", "bone_fossil"),
    (r"buttercup", "plant_cutout"),
]
ITEM["friendsandfoes"] = [
    (r"disc", ITEM_DISC),
    (r"totem_of_freezing", S("item_magic_glow", f0=GOLD, metal_mask="brass", emit=SOUL)),
    (r"totem_of_illusion", S("item_magic_glow", f0=GOLD, metal_mask="brass", emit=RUNE)),
    (r"wildfire_crown", S("item_armor_metal", f0=GOLD, emit=E(v=200, s=0.65, white=250, q=60, floor=60, mx=170))),
    (r"feather", ITEM_PAPER),
    (r"spawn_egg|_egg|tooth|claw", ITEM_BONE),
]

BLOCK["wildernature"] = [
    (r"mushroom_colony", "mushroom_organic"),
    (r"hazelnut_bush", "foliage_leaves"),
    (r"beaver_dam", "wood_log"),
    (r"log", "wood_log"),
    (r"termite|burrow", "soil_dirt"),
    (r"antler", "bone_fossil"),
    (r"trophy_front", "wood_planks"),
    (r"trophy", "leather_hide"),
    (r"truffle_bag", "fabric_wool"),
]
ITEM["wildernature"] = [
    (r"meat|venison|hazelnut|^truffle$|woodmeal", "item_food"),
    (r"spawn_egg|horn|pathfinders_call", ITEM_BONE),
    (r"banner|hat$|loot_bag", "item_fabric"),
    (r"cloak|leather|field_guide", "item_armor_leather"),
    (r"request|commission|order|notes|elite_bounty", ITEM_PAPER),
    (r"bounty_board|trophy", "item_wood"),
    (r"blunderbuss", tool(IRON, metal_mask="neutral")),
    (r"diamond_ammunition", "item_gem"),
    (r"flint_ammunition", ITEM_STONE),
    (r"fish_oil", "item_potion"),
    (r"experience", "item_magic_glow"),
]

BLOCK["naturalist"] = [
    (r"froglass", "stained_glass"),
    (r"_egg(_|$)", "bone_fossil"),
    (r"snail_eggs", "slime_gel"),
    (r"ant_hill", "soil_dirt"),
    (r"starfish", S("leather_hide", smooth=(95, 165), blue=120, grain_normal=0.55)),
    (r"chrysalis", "mushroom_organic"),
    (r"lobster", S("mushroom_organic", smooth=(95, 170))),
    (r"pearl_block", PEARL),
    (r"pearl_bricks", S("brick", mortar=False, smooth=(165, 225), blue=60)),
    (r"shellstone_bricks|cut_shellstone", "brick"),
    (r"shellstone", SANDSTONE),
    (r"plush", "fabric_wool"),
    (r"suspicious_grass", "grass_top"),
]
_CREATURES = (r"^(crab_(blue|brown|orange|red|yellow)|lizard_green$|rat_|hedgehog_|skunk_|snail_(?!shell|spawn|eggs)|"
              r"meerkat$|scorpion$|caterpillar$|catfish$|bass$|blobfish$|anglerfish$|piranha$|duck$)")
ITEM["naturalist"] = [
    (r"disc", ITEM_DISC),
    (r"bucket_content/", ITEM_CREATURE),
    (r"bucket_", mixed(IRON)),
    (r"cooked_", "item_food"),
    (r"spawn_egg|_egg$|snail_shell|antler|^tooth$|stinger|claw|clam_seed", ITEM_BONE),
    (r"tooth_dagger", BONE_WEAPON),
    (r"cooked_|meat|drumstick|morsel|venison|^fat$|_tail$|gland|grub|clam|egg", "item_food"),
    (r"butterfly|dragonfly|firefly|^bee$|^ant$|queen_ant|chrysalis", ITEM_WING),
    (_CREATURES, ITEM_CREATURE),
    (r"^(endermite|silverfish|bird)", ITEM_CREATURE),
    (r"glow_goop", S("item_magic_glow", blue=215)),
    (r"^(fur|hide|knapsack|empty_knapsack|bushmeat)", "item_armor_leather"),
    (r"net$|plush|whistle_cord", "item_fabric"),
    (r"whistle", "item_wood"),
    (r"balloon", ITEM_SLIME),
]

# ---- smaller mods ----------------------------------------------------------------------

BLOCK["illagerinvasion"] = [
    (r"magic_fire", "emissive_fire"),
    (r"imbuing_table", S("magic_stone_glow", emit=RUNE)),
]
ITEM["illagerinvasion"] = [
    (r"platinum_chunk", ingot(PLATINUM, grain="mineral", smooth=(110, 180))),
    (r"platinum_sheet", ingot(PLATINUM)),
    (r"platinum_infused_hatchet|^old/hatchet", tool(PLATINUM)),
    (r"netherite_sword", sword(PLATINUM)),
    (r"netherite_(axe|hoe|pickaxe|shovel)", tool(PLATINUM)),
    (r"netherite_(boots|chestplate|helmet|leggings)", armor(PLATINUM)),
    (r"candle", S("item_magic_glow", emit=E(v=210, s=0.5, white=250, q=70, floor=90, mx=210))),
    (r"gem|primal_essence|dust", "item_magic_glow"),
    (r"horn", ITEM_BONE),
]

BLOCK["mobs_of_mythology"] = [(r"bronze", S("metal_copper", level=0.30, bevel=0.75))]
ITEM["mobs_of_mythology"] = [
    (r"automaton_head", armor(COPPER)),
    (r"bronze_ingot", ingot(COPPER)),
    (r"gear", ingot(COPPER)),
    (r"basilisk", ITEM_SCALE),
    (r"meat", "item_food"),
    (r"spear", sword(COPPER)),
]

BLOCK["crittersandcompanions"] = [(r"slime", "slime_gel"), (r"silk", "fabric_wool")]
ITEM["crittersandcompanions"] = [
    (r"diamond_dragonfly", "item_gem"),
    (r"gold_dragonfly", armor(GOLD)),
    (r"(iron|netherite)_dragonfly", armor(IRON)),
    (r"slime_bottle", "item_potion"),
    (r"bucket_content/", ITEM_CREATURE),
    (r"bucket", mixed(IRON)),
    (r"wing", ITEM_WING),
    (r"pearl_necklace|^pearl$", S("item_gem", facet=0.10, smooth=(170, 230), blue=90)),
    (r"^clam", ITEM_BONE),
    (r"koi", "item_food"),
    (r"silk|acorn_hat", "item_fabric"),
    (r"grappling", tool(IRON, metal_mask="neutral")),
    (r"acorn", "item_wood"),
]

BLOCK["creeperoverhaul"] = [(r"cactus", "plant_cutout")]

ITEM["endermanoverhaul"] = [
    (r"spawn_egg|tooth", ITEM_BONE),
    (r"hood", "item_fabric"),
    (r"pearl", S("item_magic_glow", facet=0.15, smooth=(150, 220), blue=150, emit=E(v=190, s=0.45, white=250, q=75, floor=45, mx=150))),
    (r"blade", "item_sword_gem"),
    (r"shield", mixed(IRON)),
]

ITEM["mutantmonsters"] = [
    (r"chemical_x", "item_potion"),
    (r"mutant_skeleton|spawn_egg", ITEM_BONE),
    (r"endersoul", "item_magic_glow"),
    (r"hulk_hammer", STONE_WEAPON),
    (r"tracker", mixed(IRON)),
    (r"creeper_shard", "item_gem"),
    (r"potion", "item_potion"),
]

BLOCK["darkdoppelganger"] = [(r"altar", S("magic_stone_glow", emit=RUNE))]
ITEM["darkdoppelganger"] = [
    (r"ring|necklace", ingot(GOLD, metal_mask="brass")),
    (r"orb", "item_magic_glow"),
    (r"scroll", ITEM_PAPER),
]

# -------------------------------------------------------------------- runner

_TABLES = {
    kind: {ns: [(re.compile(rx), spec) for rx, spec in rules] for ns, rules in table.items()}
    for kind, table in (("block", BLOCK), ("item", ITEM))
}
# Spawn eggs are the one naming convention every mod shares.
_SHARED = {"block": [], "item": [(re.compile(r"spawn_egg"), ITEM_BONE)]}


def match_rule(namespace, rel_path, kind):
    """(matched, spec) from the hand-written tables only."""
    name = rel_path.rsplit(".", 1)[0].split("/", 1)[1]
    for pattern, spec in _TABLES[kind].get(namespace, []) + _SHARED[kind]:
        if pattern.search(name):
            return True, spec
    return False, None


def classify(namespace, rel_path, kind):
    matched, spec = match_rule(namespace, rel_path, kind)
    if not matched:
        return classify_default(namespace, rel_path, kind)
    if spec is SKIP:
        return None
    return dict(spec) if isinstance(spec, dict) else spec


def run(output_dir="/tmp/vyx-pixlli-staging/bosses_world",
        contact_sheet_path="/tmp/vyx-pbr-samples/sheet_bosses_world.png"):
    # A few shipped PNGs (Ice and Fire's dragon seekers, one Structurize block) have a bad
    # CRC on the ancillary iCCP chunk. Minecraft ignores it; this makes Pillow do the same.
    # Forked workers inherit the flag.
    previous = ImageFile.LOAD_TRUNCATED_IMAGES
    ImageFile.LOAD_TRUNCATED_IMAGES = True
    try:
        return process_domain("bosses_world", NAMESPACES, output_dir, classifier=classify,
                              max_workers=2, contact_sheet_path=contact_sheet_path)
    finally:
        ImageFile.LOAD_TRUNCATED_IMAGES = previous


if __name__ == "__main__":
    summary = run()
    generic = summary["presets"].get("item_generic", 0)
    print(f"  item_generic: {generic}/{summary['count']} ({100 * generic / max(1, summary['count']):.1f}%)")
    sys.exit(1 if summary["errors"] else 0)
