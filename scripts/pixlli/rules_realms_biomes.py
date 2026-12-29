"""Pixlli LabPBR material rules for the realm / dimension mods.

Namespaces: eternal_starlight, twilightforest, deep_aether, aether, undergarden,
enderscape, deeperdarker.

Resolution order for one texture: per-namespace regex rules, then (items) the
gear-material table, then the shared rules, then "auto" (engine heuristics).
Regexes are searched in the path below block/ or item/, without ".png".

Run:  /tmp/vyx-pbr-venv/bin/python scripts/pixlli/rules_realms_biomes.py
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pixlli_engine as engine  # noqa: E402
from pixlli_engine import COPPER, GOLD, IRON, PLATINUM, SILVER  # noqa: E402

NAMESPACES = ["eternal_starlight", "twilightforest", "deep_aether", "aether", "undergarden",
              "enderscape", "deeperdarker"]

DOMAIN = "realms_biomes"
DEFAULT_OUTPUT = "/tmp/vyx-pixlli-staging/realms_biomes"
DEFAULT_SHEET = "/tmp/vyx-pbr-samples/sheet_realms_biomes.png"


# ------------------------------------------------------------------ spec helpers

def S(preset, **over):
    """Preset name, or an override dict when parameters are given."""
    return {"preset": preset, **over} if over else preset


def glow(v=150, s=0.30, white=236, q=50, floor=60, mx=200):
    """Emission gate: pixels with value >= threshold and saturation >= s, or value >= white."""
    return dict(v=v, s=s, white=white, q=q, floor=floor, max=mx)


# Every opaque pixel glows (emissive layer textures, rune masks).
ALL_GLOW = glow(v=0, s=0.0, white=0, q=0, floor=150, mx=230)


def ore(vein, host="stone", f0=None, emit=None):
    """Ore block: host rock parameters plus a segmented metal or gem vein."""
    spec = {"preset": "ore_metal" if vein == "metal" else "ore_gem", "host": host}
    if f0:
        spec["f0"] = f0
    if emit:
        spec["emit"] = emit
    return spec


# rock
STONE = "stone"
DEEPSLATE = "deepslate"
BRICK = "brick"
SMOOTH_STONE = S("stone", smooth=(80, 160), grain_normal=0.22, grain_color=0.07)
PALE_BRICK = S("brick", smooth=(70, 145), grain_color=0.07)
SANDSTONE = S("stone", blue=40, smooth=(45, 105), grain="fine")
ENDSTONE = "endstone"
RUNE_STONE = S("magic_stone_glow", emit=glow(v=140, s=0.40, white=240, q=70, floor=70, mx=210))
# organic / ground
SOIL = "soil_dirt"
SAND = "sand_gravel"
GRASS = "grass_top"
MUD = S("soil_dirt", smooth=(80, 150), blue=40)
CLOUD = S("snow", blue=200, smooth=(70, 120), ao=14, crevice=0.03, grain_normal=0.22)
LOG = "wood_log"
STRIPPED = "wood_stripped"
PLANKS = "wood_planks"
LEAVES = "foliage_leaves"
PLANT = "plant_cutout"
FUNGUS = "mushroom_organic"
SLIME = "slime_gel"
WOOL = "fabric_wool"
BONE = "bone_fossil"
CHITIN = S("mushroom_organic", smooth=(110, 180), blue=70)
# glow
FIRE = "emissive_fire"
LAMP = "emissive_lamp"
CRYSTAL = "crystal_gem"
CRYSTAL_GLOW = "emissive_crystal"
ICE = "ice_packed"
PORTAL = S("magic_stone_glow", smooth=(170, 235), blue=200,
           emit=glow(v=90, s=0.30, white=200, q=30, floor=90, mx=230))
GLOW_PLANT = S("plant_cutout", emit=glow(v=150, s=0.30, white=245, q=55, floor=70, mx=210))
GLOW_LEAVES = S("foliage_leaves", emit=glow(v=175, s=0.35, white=240, q=85, floor=50, mx=150))
GLOW_FUNGUS = S("mushroom_organic", emit=glow(v=140, s=0.30, white=250, q=65, floor=60, mx=190))
GLOW_LAYER = S("plant_cutout", emit=ALL_GLOW)
WATER = "fluid_water"
FORCEFIELD = S("stained_glass", emit=glow(v=60, s=0.0, white=230, q=0, floor=60, mx=130))
# machines
MACHINE = "machine_metal"
TECH_GLOW = "machine_tech_glow"

# items
I_WOOD = "item_wood"
I_FOOD = "item_food"
I_FABRIC = "item_fabric"
I_LEATHER = "item_armor_leather"
I_GEM = "item_gem"
I_MAGIC = "item_magic_glow"
I_POTION = "item_potion"
I_STONE = S("item_tool_metal", f0=0, smooth=(60, 130), grain="mineral", segment=None)
I_BONE = S("item_wood", grain="mineral", smooth=(85, 150), blue=12)
I_DISC = S("item_potion", blue=0, smooth=(150, 205))
I_EGG = S("item_food", smooth=(90, 150), blue=60)
I_BUCKET = S("item_ingot_metal", f0=IRON, metal_mask="neutral")
I_SLIME = S("item_potion", blue=225, grain="organic", smooth=(185, 235))
I_GEM_GLOW = S("item_gem", emit=glow(v=150, s=0.30, white=252, q=55, floor=50, mx=170))


def i_metal(piece, f0, emit=None, **over):
    """piece: sword | tool | armor | ingot."""
    preset = {"sword": "item_sword_metal", "tool": "item_tool_metal",
              "armor": "item_armor_metal", "ingot": "item_ingot_metal"}[piece]
    if emit:
        over["emit"] = emit
    return S(preset, f0=f0, **over)


def i_gem(piece, emit=None, **over):
    preset = "item_sword_gem" if piece in ("sword", "tool") else "item_gem"
    if emit:
        over["emit"] = emit
    return S(preset, **over)


# ------------------------------------------------------------- gear by material

def metal(f0, emit=None, **over):
    return ("metal", f0, emit, over)


def gem(emit=None, **over):
    return ("gem", None, emit, over)


def fixed(spec):
    """Every piece of this material takes the same spec."""
    return ("fixed", None, None, spec)


_BLUE_HEAT = glow(v=170, s=0.45, white=242, q=70, floor=50, mx=170)
_EMBER = glow(v=165, s=0.60, white=250, q=65, floor=70, mx=210)
_STAR = glow(v=185, s=0.30, white=240, q=70, floor=60, mx=180)
_VOID = glow(v=140, s=0.55, white=246, q=72, floor=55, mx=175)
_SCULK = glow(v=130, s=0.60, white=248, q=75, floor=55, mx=180)

# Longest keys win, so "oxidized_golem_steel" is found before "golem_steel".
GEAR_MATERIALS = {
    "eternal_starlight": {
        "aethersent": metal(SILVER, _VOID), "thermal_springstone": metal(SILVER, _EMBER),
        "deepsilver": metal(SILVER), "golem_steel": metal(IRON),
        "oxidized_golem_steel": metal(IRON, grain="mineral", grain_normal=0.40, smooth=(90, 140)),
        "amaramber": metal(IRON, _EMBER, grain_color=0.085), "unrealium": metal(PLATINUM, _VOID),
        "starfire": metal(GOLD, _EMBER), "glacite": gem(_BLUE_HEAT), "flowglaze": gem(),
        "starlit_diamond": gem(_STAR), "malarite": gem(), "thioquartz": gem(),
        "crystal": gem(_VOID), "glistering": gem(_STAR), "moonring": gem(_STAR), "petal": gem(),
    },
    "twilightforest": {
        "ironwood": metal(IRON, grain="mineral", grain_normal=0.30, smooth=(100, 165)),
        "steeleaf": metal(IRON, grain="organic", grain_normal=0.25, smooth=(110, 165)),
        "knightmetal": metal(IRON, smooth=(140, 200)), "fiery": metal(IRON, _EMBER),
        "gold_minotaur": metal(GOLD), "diamond_minotaur": gem(),
        "mazebreaker": gem(), "ice": gem(_BLUE_HEAT), "glass": gem(),
        "phantom": metal(IRON, grain_color=0.085),
        "naga": fixed(S("item_armor_leather", smooth=(100, 170))),
        "yeti": fixed(I_FABRIC), "arctic": fixed(I_FABRIC), "travellers": fixed(I_LEATHER),
    },
    "aether": {
        "skyroot": fixed("item_tool_wood"), "holystone": fixed(I_STONE),
        "zanite": gem(), "gravitite": gem(_VOID),
        "valkyrie": metal(SILVER), "phoenix": metal(GOLD, _EMBER),
        "neptune": metal(SILVER, smooth=(150, 200)),
        "obsidian": metal(0, smooth=(170, 225), grain="fine"),
    },
    "deep_aether": {
        "skyjade": gem(), "stratus": metal(SILVER, glow(v=215, s=0.20, white=246, q=80, floor=40, mx=110)),
        "stormforged": metal(SILVER, _BLUE_HEAT), "storm": gem(_BLUE_HEAT),
    },
    "undergarden": {
        "cloggrum": metal(IRON, grain="mineral", grain_normal=0.30, smooth=(90, 155)),
        "froststeel": metal(SILVER), "utherium": gem(glow(v=170, s=0.60, white=246, q=75, floor=45, mx=150)),
        "forgotten": metal(PLATINUM), "rogdorium": gem(), "ancient": metal(IRON, grain="mineral", smooth=(90, 140)),
    },
    "enderscape": {"shadoline": metal(IRON, grain_color=0.085)},
    "deeperdarker": {
        "resonarium": metal(SILVER),
        "warden": metal(IRON, _SCULK, grain_color=0.085),
    },
}

_WEAPON = r"(sword|greatsword|rapier|dagger|spear|scythe|sickle|lance|blade|knife|boomerang)"
_TOOL = r"(pickaxe|axe|battleaxe|shovel|hoe|hammer|morning_star)"
_ARMOR = r"(helmet|chestplate|leggings|boots|gloves|bottoms|hood|mask|shield|moa_armor|armor|goggles|vest|wings|belt)"
_STATE = r"(_inventory|_broken|_clear|_solid|_\d+)*$"


def _gear(namespace, name):
    table = GEAR_MATERIALS.get(namespace, {})
    base = name.rsplit("/", 1)[-1]
    for material in sorted(table, key=len, reverse=True):
        m = re.search(rf"(^|[_/]){material}_(.+?){_STATE}", base)
        if not m:
            continue
        piece = m.group(2)
        if re.fullmatch(_WEAPON, piece):
            part = "sword"
        elif re.fullmatch(_TOOL, piece):
            part = "tool"
        elif re.fullmatch(_ARMOR, piece):
            part = "armor"
        elif piece in ("ingot", "nugget"):
            part = "ingot"
        else:
            continue
        kind, f0, emit, over = table[material]
        if kind == "fixed":
            return over
        if kind == "gem":
            return i_gem(part, emit, **over)
        return i_metal(part, f0, emit, **over)
    return None


# ----------------------------------------------------------------- shared rules

SHARED_BLOCK = [
    # flame, light, portals
    (r"(^|[_/])fire(_\d)?$|campfire_(fire|starfire)$", FIRE),
    (r"campfire_log_lit", S("wood_log", emit=_EMBER)),
    (r"campfire_log", LOG),
    (r"torch_off$", PLANT),
    (r"torch$", FIRE),
    (r"lanternvine", GLOW_PLANT),
    (r"lantern", LAMP),
    (r"portal", PORTAL),
    (r"glass|_pane_top", "glass"),
    # plants and wood
    (r"grass_block_top", GRASS),
    (r"grass_block_(side|snow)|podzol_side|turf_block_side", SOIL),
    (r"podzol_top|turf_block_top", GRASS),
    (r"leaves|leaf_pile", LEAVES),
    (r"stripped", STRIPPED),
    (r"planks", PLANKS),
    (r"(^|[_/])(door|trapdoor)([_/]|$)|bookshelf", PLANKS),
    (r"(mushroom|shroom|chanterelle)", FUNGUS),
    (r"(_log|_stem)(_top|_end|_side)?$|_roots?_(side|top)$|_root_(end|side)$", LOG),
    (r"sapling|potted|_pot$|bush|flower|grass|vine|coral|fern|kelp|reed|lily|rose|bloom|bud|sprout|roots|"
     r"growth|cattails|herb|_stage\d|cloverpatch|petal", PLANT),
    # ground and rock
    (r"sandstone", SANDSTONE),
    (r"sand|gravel|sediment", SAND),
    (r"mud_bricks", BRICK),
    (r"dirt|soil|farmland|_path_", SOIL),
    (r"mud", MUD),
    (r"moss", GRASS),
    (r"snow", "snow"),
    (r"cobbled|cobble", "cobble"),
    (r"bricks?($|_)|tiles?($|_)", BRICK),
    (r"polished|chiseled", SMOOTH_STONE),
    (r"stone|slate|rock", STONE),
]

SHARED_ITEM = [
    (r"spawn_egg$|_egg$", I_EGG),
    (r"music_disc", I_DISC),
    (r"smithing_template|gloomsherd", I_STONE),
    (r"banner_pattern|painting|(^|[_/])book($|_)|_map($|_)|map_display", I_FABRIC),
    (r"(^|[_/])(boat|raft|sign|door)$", I_WOOD),
    (r"^bucket_content/|bucket", I_BUCKET),
    (r"potion|bottle|_flask|vial|antidote|remedy", I_POTION),
    (r"(^|[_/])(arrow|dart)($|_)|dart_shooter", I_WOOD),
    (r"(^|[_/])(bow|crossbow|longbow)($|_)|slingshot", I_WOOD),
    (r"stew|soup|(^|[_/])pie$|sandwich|porridge|skewer|cooked|steak|jerky|_meat|raw_(dweller|meef|venison|quail)|"
     r"berr(y|ies)|seeds|fruit|_slice|apple|bread|candy|gingerbread|gummy|_leg$|wafer|senbei|medley|chop$|"
     r"cake|crisp|porridge|rotten", I_FOOD),
    (r"leather|hide|fur$|pelt|scale|saddle|chitin|membrane", I_LEATHER),
    (r"cape|cloth|robe|_rag$|feather|thread|parachute", I_FABRIC),
    (r"key$", i_metal("ingot", GOLD)),
    (r"(ring|pendant|amulet|necklace|medal)", i_metal("ingot", GOLD, metal_mask="brass")),
    (r"(^|[_/])(door|boat|sign)($|_)|(^|[_/])stick$|twig", I_WOOD),
    (r"shard|crystal|pearl|gem|amber", I_GEM),
    (r"staff|wand|orb|essence|soul|scepter|sigil|core|focus|charm|talisman", I_MAGIC),
]


# -------------------------------------------------------------- namespace rules
# Each entry: (regex, spec). First match wins.

_ES_STONE = r"(grimstone|voidstone)"

ETERNAL_STARLIGHT_BLOCK = [
    # ores first: their names contain the host rock
    (rf"eternal_ice_.*(deepsilver)_ore|haze_ice_.*(deepsilver)_ore", ore("metal", "ice_packed", SILVER)),
    (r"(ice)_redstone_ore", ore("gem", "ice_packed", emit=_EMBER)),
    (r"(ice)_saltpeter_ore", ore("gem", "ice_packed")),
    (r"(ice)_starcore_ore", ore("gem", "ice_packed", emit=glow(v=150, s=0.45, white=240, q=30, floor=80, mx=210))),
    (r"(ice)_starlit_diamond_ore", ore("gem", "ice_packed", emit=_STAR)),
    (r"deepsilver_ore", ore("metal", "deepslate", SILVER)),
    (r"malarite_ore", ore("gem", "deepslate")),
    (r"redstone_ore_off", ore("gem", "deepslate")),
    (r"redstone_ore", ore("gem", "deepslate", emit=_EMBER)),
    (r"saltpeter_ore", ore("gem", "deepslate")),
    (r"starcore_ore", ore("gem", "deepslate", emit=glow(v=150, s=0.45, white=240, q=30, floor=80, mx=210))),
    (r"starlit_diamond_ore", ore("gem", "deepslate", emit=_STAR)),
    # crystals
    (r"starlight_crystal_(block|cluster)|blooming_.*crystal", CRYSTAL_GLOW),
    (r"crystal_moss", S("grass_top", emit=glow(v=190, s=0.30, white=240, q=80, floor=45, mx=140))),
    (r"crystal(fleur|_roots)", GLOW_PLANT),
    (r"crystallized_lunar_log", S("wood_log", emit=glow(v=150, s=0.45, white=235, q=80, floor=60, mx=170))),
    (r"crystallized_lunar_grass", GLOW_PLANT),
    (r"crystallized_sand", S("sand_gravel", smooth=(90, 200))),
    (r"crystallum_coral", S("crystal_gem", grain="organic", facet=0.30)),
    (r"thioquartz", CRYSTAL),
    # metals and metal blocks
    (r"raw_aethersent_block", S("ore_metal", f0=SILVER, host="deepslate")),
    (r"aethersent_block", S("metal_silver", emit=_VOID)),
    (r"raw_deepsilver_block", S("metal_silver", grain="mineral", grain_normal=0.45, smooth=(100, 170))),
    (r"deepsilver", "metal_silver"),
    (r"oxidized.*golem_steel|oxidized_golem", S("metal_rusted", f0=IRON, smooth=(70, 135))),
    (r"golem_steel_jet", S("machine_metal", metal_mask="all")),
    (r"golem_steel", "metal_iron"),
    (r"unrealium", S("metal_chrome", f0=PLATINUM, emit=_VOID)),
    (r"raw_amaramber", S("metal_dark", grain="mineral", grain_normal=0.45, smooth=(80, 150))),
    (r"amaramber_bricks", S("brick", smooth=(80, 160))),
    (r"amaramber_candle_lit", FIRE),
    (r"amaramber_candle", S("terracotta", blue=90)),
    (r"raw_flowglaze", S("crystal_gem", facet=0.35)),
    (r"flowglaze", S("crystal_gem", smooth=(190, 245))),
    (r"glacite", S("crystal_gem", emit=_BLUE_HEAT)),
    (r"malarite_block", "metal_dark"),
    (r"saltpeter_block", S("stone", blue=40, smooth=(70, 130))),
    (r"starlit_diamond_block", S("crystal_gem", emit=_STAR)),
    (r"starcore_(block|light)|blazing_starcore", S("emissive_crystal", emit=glow(v=170, s=0.35, white=235, q=20, floor=100, mx=235))),
    # lights, machines, devices
    (r"doomeden_keyhole_on|redstone_doomeden_keyhole_on|charged_chiseled", RUNE_STONE),
    (r"doomeden_light_lit", RUNE_STONE),
    (r"doomeden_keyhole|doomeden_light", S("brick", smooth=(70, 140))),
    (r"dusk_emitter_off|flare_spawner_off|energy_block$|energy_transmitter$", MACHINE),
    (r"dusk_(light|emitter)|reinforced_dusk_light|eclipse_core|orbflora_light", LAMP),
    (r"energy_block_lit|energy_transmitter_on|flare_spawner$", TECH_GLOW),
    (r"accumulator|machine_side", MACHINE),
    (r"dusk_lockbox", "metal_dark"),
    (r"crystalborn_catalyst", RUNE_STONE),
    (r"(eternal|haze)_ice_lantern", S("emissive_lamp", smooth=(170, 230), blue=200)),
    (r"campfire_log_lit", S("wood_log", emit=_EMBER)),
    (r"(^|[_/])(golden|dead_golden|dead_tentacles|tentacles)_coral_block", S("mushroom_organic", smooth=(70, 140))),
    (r"reinforced_ice", S("ice_packed", smooth=(200, 245))),
    (r"dusk_glass", "stained_glass"),
    (r"(^|/)ether(_flow)?$", S("fluid_water", emit=glow(v=120, s=0.0, white=230, q=30, floor=60, mx=160))),
    # fire / magma / geysers
    (r"abyssal_magma|abyssal_geyser", S("magic_stone_glow", emit=_VOID)),
    (r"cryobyssal_(magma|geyser)", S("magic_stone_glow", emit=_BLUE_HEAT)),
    (r"thermabyssal_(magma|geyser)", S("magic_stone_glow", emit=_EMBER)),
    (r"molten_stellagmite", S("magic_stone_glow", emit=glow(v=200, s=0.25, white=256, q=40, floor=70, mx=200))),
    # rock
    (r"thermal_springstone_bricks", S("brick", emit=_EMBER)),
    (r"(chiseled|polished)_springstone", SMOOTH_STONE),
    (r"thermal_springstone", S("cobble", bevel=0.6, smooth=(55, 130), emit=_EMBER)),
    (r"bysslate_bricks", BRICK),
    (r"cobbled_(grimstone|voidstone|radianite)", "cobble"),
    (r"abysslate|bysslate", S("deepslate", smooth=(60, 145))),
    (r"nebulaite_bricks|chiseled_nebulaite", BRICK),
    (r"nebulaite", S("stone", grain="cells", grain_normal=0.45, smooth=(55, 135))),
    (r"toxite_bricks", BRICK),
    (r"toxite", S("stone", blue=28, smooth=(70, 150))),
    (r"radianite_bricks", BRICK),
    (r"radianite", S("stone", smooth=(75, 155))),
    (r"(polished|cracked)?_?stellagmite", S("stone", smooth=(130, 210), blue=150, grain_color=0.06)),
    (r"eternal_ice_bricks|haze_ice_bricks", S("ice_packed", mortar=True, bevel=0.60, pom=40, level=0.32)),
    (r"eternal_ice|haze_ice|icicle", ICE),
    (r"springstone_bricks|flare_(bricks|tiles)|cut_flare|tooth_of_hunger|doomeden_(bricks|tiles)", BRICK),
    (r"flare_pillar", SMOOTH_STONE),
    (r"springstone", S("cobble", bevel=0.6, smooth=(55, 130))),
    (rf"cracked_{_ES_STONE}|{_ES_STONE}_(bricks|tiles)", BRICK),
    (r"glowing_(grimstone|voidstone)", RUNE_STONE),
    (r"voidstone", DEEPSLATE),
    (r"grimstone", STONE),
    (r"suspicious_|dimslag|dusted_gravel", SAND),
    (r"dusted_bricks", BRICK),
    (r"glowing_mossy|glowing_nightfall_mud", S("grass_top", emit=glow(v=170, s=0.35, white=240, q=85, floor=50, mx=150))),
    (r"mossy_dusted", GRASS),
    (r"nightfall_mud_bricks", BRICK),
    # flora
    (r"yeti_fur", WOOL),
    (r"crinoa_bale|lunar_mat|starfire_bird_nest", WOOL),
    (r"lunar_mosaic|torreya_tiles|drying_rack", PLANKS),
    (r"starfire_bird_egg", BONE),
    (r"glowing_mushroom|shining_mushroom", GLOW_FUNGUS),
    (r"bouldershroom_roots", PLANT),
    (r"marimold|bouldershroom", FUNGUS),
    (r"lunaris_cactus_gel", S("slime_gel", emit=glow(v=200, s=0.20, white=245, q=80, floor=40, mx=120))),
    (r"cactus_fruit_lantern", LAMP),
    (r"lunaris_cactus(_top)?$|cactus_fruit|carved_lunaris", S("mushroom_organic", blue=120, smooth=(75, 140))),
    (r"velvetumoss(_villi|_flower)", PLANT),
    (r"velvetumoss|cave_moss_block", GRASS),
    (r"cave_moss", PLANT),
    (r"golden_coral", S("plant_cutout", smooth=(90, 150))),
    (r"(^|[_/])(lit)$|_lit$|glowing|shining|starlight_flower|starlight_torchflower|luminis|glowlis|"
     r"gloomcandle|orbflora|sacred|jingling|conebloom|starlit_lily|aureate|fire_orchid", GLOW_PLANT),
    (r"tear_bomb", "metal_dark"),
    (r"algaleaves|sunset_thornbloom", LEAVES),
    (r"shadegrieve|nightfan|gloreed|gladespike|circulush|parasol|whisperbloom|sea_rosa|swamp_rose|"
     r"vividstalk|lumenstem|fantabud|amethysia|wick|twilvewyrm|crescentleaf|millet|duckweed|stonett", PLANT),
    (r"starlight_portal", PORTAL),
]

ETERNAL_STARLIGHT_ITEM = [
    # organic and bone weapons, and relics that glow
    (r"pungency_fruit_(axe|spear)", S("item_sword_metal", f0=0, grain="organic", smooth=(90, 160))),
    (r"pungency_fruit_upgrade", I_STONE),
    (r"(^|[_/])bonemore", I_BONE),
    (r"gravity_pickaxe", i_gem("tool", _VOID)),
    (r"underminer", i_metal("tool", SILVER, _BLUE_HEAT)),
    (r"starfire_bird_egg|solar_egg|gleech_egg", I_EGG),
    (r"(amaramber|eternal_ice|haze_ice)_(lantern|candle)", I_MAGIC),
    (r"doomed_(redstone_)?torch|torreya_campfire|saltpeter_matchbox", I_MAGIC),
    (r"(starfire)_(crossbow)", S("item_wood", emit=_EMBER)),
    (r"crystal_crossbow", i_gem("tool", _VOID)),
    (r"(glistering|moonring)_bow|starfall_longbow", S("item_wood", emit=_STAR)),
    (r"mechanical_crossbow", i_metal("tool", IRON, metal_mask="neutral")),
    (r"unrealium_crossbow", i_metal("tool", PLATINUM, _VOID)),
    (r"(starlight_silver_coin)", i_metal("ingot", SILVER)),
    (r"raw_aethersent", i_metal("ingot", SILVER, _VOID, grain="mineral", smooth=(100, 170))),
    (r"raw_deepsilver", i_metal("ingot", SILVER, grain="mineral", smooth=(100, 170))),
    (r"raw_amaramber", i_metal("ingot", IRON, _EMBER, grain="mineral", smooth=(90, 150))),
    (r"starlit_diamond$", I_GEM_GLOW),
    (r"starlight_crystal_shard|glacite_shard|crystallized", I_GEM_GLOW),
    (r"thioquartz_shard|malarite$|dusted_shard", I_GEM),
    (r"saltpeter_powder|shell_powder", S("item_food", grain="fine", smooth=(60, 110), blue=20)),
    (r"cinder_brick|flare_brick", I_STONE),
    (r"energy_sword", i_gem("sword", _BLUE_HEAT)),
    (r"energy_boomerang|energy_transmitter|alloy_furnace", i_metal("tool", IRON, _BLUE_HEAT, metal_mask="neutral")),
    (r"shattered_sword|flesh_grinder", i_metal("tool", IRON)),
    (r"doomeden_rapier", i_metal("sword", IRON, grain_color=0.085)),
    (r"dagger_of_hunger|tentacle_spike", i_metal("sword", IRON, _EMBER, metal_mask="neutral")),
    (r"rage_of_stars", i_gem("sword", _VOID)),
    (r"starfire_crossbow", S("item_wood", emit=_EMBER)),
    (r"(^|/)(starfire|starcore)$", S("item_magic_glow", emit=_EMBER)),
    (r"coldsnap|frozen_(tube|bomb)", I_GEM_GLOW),
    (r"bonemore|broken_doomeden_bone|antler|_shell$|living_arm|tooth_of_hunger", I_BONE),
    (r"doomeden_carrion|_gel$|shivering_gel", I_SLIME),
    (r"aethersent_cape", i_metal("armor", SILVER, _VOID)),
    (r"air_sac_(boots|mask)|alchemist|doomeden_rag", I_FABRIC),
    (r"air_sac(?!_arrow)", I_LEATHER),
    (r"ethereal_gauntlet", i_metal("armor", SILVER, _BLUE_HEAT)),
    (r"loot_bag|quiver|amulet$", I_LEATHER),
    (r"pearl_necklace|crescent_pendant|battleaxe_pendant|warhammer_pendant", i_metal("ingot", SILVER)),
    (r"magic_stone|etheric_eye|eye_of_doom|seeking_eye|orb_of|soul|chain_of_souls|wand_of|blossom_of_stars|"
     r"sonar_bomb|luminis|glowlis|aetherstrike", I_MAGIC),
    (r"^ether_bucket", S("item_ingot_metal", f0=IRON, metal_mask="neutral", emit=_BLUE_HEAT)),
    (r"netherite_pickaxe", i_metal("tool", IRON, grain_color=0.085)),
    (r"crescent_spear", i_metal("sword", SILVER, _VOID)),
    (r"deepsilver_brush", i_metal("tool", SILVER)),
    (r"snowball", S("item_potion", grain="fine", blue=100, smooth=(90, 135))),
    (r"candlash|drying_rack", I_WOOD),
    (r"spider_eye", I_FOOD),
    (r"tear_bomb_minecart|seeds_launcher", i_metal("tool", IRON, metal_mask="neutral")),
    (r"keeper_armor|_armor_trim", I_STONE),
    (r"lunaris_cactus_gel", I_SLIME),
    (r"seeker_tentacle|coniceras_tentacles|abyssal_fruit|crinoa|millet|circulush|velvetumoss|fantagrass|"
     r"seagrass|kelp|sapling|petal$|vine$|gloreed|stonett|escargot|salt_cream|luminaris$|luminofish$|"
     r"rookfish$|rotten_ham|coniceras", I_FOOD),
]

TWILIGHT_BLOCK = [
    # towerwood devices: lit states glow green / red, idle ones are just wood
    (r"towerdev_.*(_on|_timeout|antibuilt)(_\d)?$", S("magic_stone_glow", smooth=(80, 150), emit=glow(v=150, s=0.55, white=250, q=75, floor=70, mx=200))),
    (r"towerdev_(firejet|smoker|reactor|antibuilder)", S("magic_stone_glow", emit=glow(v=170, s=0.70, white=252, q=85, floor=45, mx=130))),
    (r"tower_device_level|towerdev_", PLANKS),
    (r"wood/planks|encased_towerwood|cracked_towerwood|mossy_towerwood|infested_towerwood|(^|/)towerwood", PLANKS),
    (r"mining_log_core_on|sorting_log_core_on|time_log_core_on|transformation_log_core_on",
     S("magic_stone_glow", grain="wood_v", emit=glow(v=130, s=0.45, white=235, q=65, floor=80, mx=220))),
    (r"log_core", LOG),
    (r"darkwood_leaves", LEAVES),
    (r"(^|/)hedge$", LEAVES),
    # metals and special materials
    (r"ironwood_(block|frame|pattern)", S("metal_iron", grain="mineral", grain_normal=0.35, smooth=(90, 160))),
    (r"steeleaf_block", S("metal_iron", grain="organic", grain_normal=0.35, smooth=(100, 160))),
    (r"knightmetal_block", S("metal_iron", smooth=(140, 200))),
    (r"wrought_iron|ladder_iron|candelabra", "metal_dark"),
    (r"fiery_block_inner", FIRE),
    (r"fiery_(block|pattern)", S("metal_dark", emit=_EMBER)),
    (r"carminite_block", S("magic_stone_glow", smooth=(120, 200), emit=glow(v=140, s=0.70, white=250, q=50, floor=60, mx=170))),
    # magic surfaces
    (r"force_?field_tint|forcefield|force_field", FORCEFIELD),
    (r"castleblock_magic|castle_door_rune", S("magic_stone_glow", emit=ALL_GLOW)),
    (r"castle_door.*active", RUNE_STONE),
    (r"castle_door", BRICK),
    (r"shield_(inside|outside)|spiral_shadow", RUNE_STONE),
    (r"uncrafting_(glow|particle)", S("magic_stone_glow", emit=ALL_GLOW)),
    (r"uncrafting_", PLANKS),
    (r"pedestal/.*_glow", S("magic_stone_glow", emit=ALL_GLOW)),
    (r"pedestal/", SMOOTH_STONE),
    (r"aurora(lized)?_glass", "stained_glass"),
    (r"aurora_(block|pillar|slab)", S("crystal_gem", smooth=(160, 230), facet=0.30)),
    (r"trollsteinn_light", S("magic_stone_glow", emit=glow(v=190, s=0.15, white=235, q=80, floor=80, mx=200))),
    (r"trollsteinn", STONE),
    (r"canopy_window", "glass"),
    (r"jar_(side|top|bottom)", "glass"),
    (r"jar_cork", PLANKS),
    # rock
    (r"deadrock", DEEPSLATE),
    (r"underbrick|mazestone_(brick|large_brick)|(^|[_/])castle_brick(_stairs|_tile|_frame)?|castle_roof", BRICK),
    (r"castle_brick|castleblock_tile", PALE_BRICK),
    (r"mazestone|nagastone|twisted_stone|stone_pillar|stone_spiral|stone_tiles", STONE),
    (r"terrorcotta", S("terracotta", grain="mineral", grain_color=0.07)),
    (r"spiral_", BRICK),
    (r"firejet", STONE),
    (r"(boss|sinister)_spawner", "metal_dark"),
    (r"slider", S("wood_planks", grain="mineral", blue=10)),
    # flora, fauna, soft things
    (r"cloud", CLOUD),
    (r"arctic_fur|carpet", WOOL),
    (r"rope", S("fabric_wool", smooth=(45, 90))),
    (r"maze_slime", SLIME),
    (r"uberous_soil_glow", S("soil_dirt", emit=ALL_GLOW)),
    (r"uberous_soil", SOIL),
    (r"cinder_", S("wood_log", grain="mineral", emit=_EMBER)),
    (r"thorns_", LOG),
    (r"(^|/)root|root_strand|mangrove_root|liveroot|huge_stalk", LOG),
    (r"huge_gloom|huge_mushgloom|mushgloom", GLOW_FUNGUS),
    (r"experiment115", S("mushroom_organic", smooth=(90, 150))),
    (r"(firefly|moonworm)(?!_jar)", S("mushroom_organic", smooth=(110, 180), emit=glow(v=170, s=0.50, white=248, q=60, floor=90, mx=220))),
    (r"cicada$", CHITIN),
    (r"(torchberry_plant_glow|trollber_glow)", GLOW_LAYER),
    (r"trollber|trollvidr|unripe_trollber|torchberry", GLOW_PLANT),
    (r"ominous_fire", FIRE),
    (r"patch/moss|moss_overhang|mosspatch", GRASS),
    (r"mayapple|patch/|fiddlehead|berry|huge_lily|huge_water|thorn_rose|overhang", PLANT),
]

TWILIGHT_ITEM = [
    (r"ice_bow", i_gem("tool", _BLUE_HEAT)),
    (r"lich_shield", I_MAGIC),
    (r"trophy", S("item_magic_glow", emit=None)),  # gold icons: all full-bright art
    (r"scepter", S("item_magic_glow", emit=glow(v=130, s=0.55, white=250, q=60, floor=70, mx=200))),
    (r"lamp_of_cinders", i_metal("ingot", GOLD, _EMBER, metal_mask="brass")),
    (r"moonworm_queen", S("item_magic_glow", emit=glow(v=170, s=0.40, white=240, q=55, floor=70, mx=210))),
    (r"fiery_(blood|tears)", S("item_potion", emit=_EMBER)),
    (r"exanimate_(flames|powder)|borer_essence|transformation_powder|cube_of_annihilation|cube_talisman|charm_of|"
     r"magic_map_focus|maze_map_focus|magic_beans|lifedrain|zombie", I_MAGIC),
    (r"raw_ironwood", i_metal("ingot", IRON, grain="mineral", smooth=(90, 150))),
    (r"armor_shard", i_metal("ingot", IRON)),
    (r"carminite$", I_GEM_GLOW),
    (r"copper_(nugget|blank)", i_metal("ingot", COPPER)),
    (r"knightmetal_ring", i_metal("ingot", IRON)),
    (r"crown_splinter", i_metal("ingot", GOLD)),
    (r"(ore_meter|ore_magnet|pocket_watch|clock_display|compass_display)", i_metal("tool", IRON, metal_mask="neutral")),
    (r"moon_dial", i_metal("ingot", GOLD, metal_mask="brass")),
    (r"block_and_chain|wrought_iron_bar", i_metal("tool", IRON, grain_color=0.085)),
    (r"ender_bow", S("item_wood", emit=_VOID)),
    (r"seeker_bow", S("item_wood", emit=_EMBER)),
    (r"crumble_horn", I_BONE),
    (r"peacock_feather|emperors_cloth|raven_feather|alpha_yeti|arctic_fur|red_thread", I_FABRIC),
    (r"travellers", I_LEATHER),
    (r"naga_scale|tanned|treated_leather|tannin", I_LEATHER),
    (r"liveroot$", I_WOOD),
    (r"ice_bomb", I_GEM_GLOW),
    (r"maze_slime_ball|slime_drop", I_SLIME),
    (r"brittle_potion|greater_potion", I_POTION),
    (r"torchberries", S("item_food", emit=glow(v=190, s=0.20, white=240, q=70, floor=50, mx=150))),
    (r"think115|experiment_115|meef|venison|moss_soup|clover", I_FOOD),
    (r"(magic|maze|ore)_map|magic_painting", I_FABRIC),
    (r"tower_key", i_metal("ingot", GOLD)),
]

AETHER_BLOCK = [
    (r"ambrosium_ore", ore("gem", emit=glow(v=180, s=0.40, white=242, q=40, floor=70, mx=180))),
    (r"zanite_ore", ore("gem")),
    (r"gravitite_ore", ore("gem", emit=glow(v=190, s=0.35, white=248, q=65, floor=45, mx=140))),
    (r"ambrosium_block", CRYSTAL_GLOW),
    (r"enchanted_gravitite", S("emissive_crystal", emit=glow(v=120, s=0.35, white=225, q=35, floor=70, mx=200))),
    (r"zanite_block", CRYSTAL),
    (r"ambrosium_torch", FIRE),
    (r"aercloud", CLOUD),
    (r"icestone", S("ice_packed", smooth=(140, 215))),
    (r"mossy_holystone", S("stone", smooth=(55, 125), grain_color=0.10)),
    (r"holystone_bricks", PALE_BRICK),
    (r"holystone", S("stone", smooth=(70, 150), grain_color=0.09)),
    (r"light_(angelic|hellfire)_stone", S("magic_stone_glow", smooth=(70, 150), emit=glow(v=170, s=0.45, white=248, q=80, floor=70, mx=200))),
    (r"angelic_stone|hellfire_stone|carved_stone|sentry_stone|dungeon/door", PALE_BRICK),
    (r"pillar", SMOOTH_STONE),
    (r"(^|[_/])(treasure|lock)$", "metal_gold"),
    (r"exclamation", RUNE_STONE),
    (r"unstable_obsidian", S("obsidian", emit=glow(v=90, s=0.45, white=230, q=92, floor=40, mx=120))),
    (r"quicksoil_glass", "stained_glass"),
    (r"quicksoil", S("sand_gravel", smooth=(110, 210), blue=60)),
    (r"aerogel", S("stained_glass", smooth=(200, 240))),
    (r"sun_altar_top", S("magic_stone_glow", emit=_EMBER)),
    (r"altar|freezer|incubator", S("stone", smooth=(80, 160))),
    (r"present", WOOL),
    (r"berry_bush_stem|berry_bush", PLANT),
    (r"crystal(_fruit)?_leaves", GLOW_LEAVES),
    (r"golden_oak_leaves", S("foliage_leaves", smooth=(80, 140))),
]

AETHER_ITEM = [
    (r"sentry_boots", i_metal("armor", IRON, _BLUE_HEAT)),
    (r"book_of_lore", I_FABRIC),
    (r"flaming_sword", i_gem("sword", _EMBER)),
    (r"lightning_(sword|knife)", i_gem("sword", _BLUE_HEAT)),
    (r"holy_sword", i_metal("sword", GOLD, _STAR)),
    (r"vampire_blade", i_gem("sword", glow(v=170, s=0.70, white=250, q=75, floor=45, mx=150))),
    (r"pig_slayer", i_metal("sword", IRON)),
    (r"candy_cane_sword", S("item_food", smooth=(160, 215), blue=40)),
    (r"hammer_of", i_metal("tool", SILVER, _VOID)),
    (r"valkyrie_lance", i_metal("sword", SILVER)),
    (r"phoenix_bow", S("item_wood", emit=_EMBER)),
    (r"ambrosium_shard", I_GEM_GLOW),
    (r"zanite_(gemstone)|golden_amber", I_GEM),
    (r"(zanite)_(ring|pendant)", I_GEM),
    (r"iron_(ring|pendant|gloves)|chainmail_gloves", i_metal("armor", IRON)),
    (r"golden_(ring|pendant|gloves)", i_metal("armor", GOLD)),
    (r"ice_(ring|pendant)", I_GEM_GLOW),
    (r"diamond_gloves", I_GEM),
    (r"netherite_gloves", i_metal("armor", IRON, grain_color=0.085)),
    (r"leather_gloves", I_LEATHER),
    (r"golden_feather", i_metal("ingot", GOLD)),
    (r"regeneration_stone|healing_stone|life_shard|iron_bubble|shield_of_repulsion|_staff|portal_frame", I_MAGIC),
    (r"victory_medal", i_metal("ingot", GOLD)),
    (r"moa_egg", I_EGG),
    (r"skyroot_.*bucket|skyroot_(door|stick|boat|chest_boat|sign|hanging_sign)", I_WOOD),
    (r"parachute|invisibility_cloak|_cape$", I_FABRIC),
    (r"aechor_petal", I_FOOD),
    (r"swet_ball|gummy_swet", I_SLIME),
    (r"cloud_staff", I_MAGIC),
]

DEEP_AETHER_BLOCK = [
    (r"skyjade_ore", ore("gem")),
    (r"skyjade_block", CRYSTAL),
    (r"skyjade_(chain)", "metal_iron"),
    (r"skyjade_lantern", LAMP),
    (r"stratus_block", S("metal_silver", smooth=(160, 210))),
    (r"squall_block", "metal_chrome"),
    (r"raw_oratie_block", CRYSTAL),
    (r"raw_clorite|clorite_pillar|polished_clorite", SMOOTH_STONE),
    (r"clorite", S("stone", smooth=(90, 175))),
    (r"aseterite_bricks", BRICK),
    (r"cobbled_aseterite", "cobble"),
    (r"aseterite|highstone", STONE),
    (r"light_nimbus", RUNE_STONE),
    (r"nimbus_(stone|pillar)", SMOOTH_STONE),
    (r"(gilded|blightmoss|mossy|big)_holystone", PALE_BRICK),
    (r"holystone_(pillar|tiles)|chiseled_holystone", PALE_BRICK),
    (r"aercloud_mushroom", FUNGUS),
    (r"lightcap", GLOW_FUNGUS),
    (r"aercloud_grass_block_top|aether_moss|golden_heights_grass_block_top", GRASS),
    (r"aercloud_(leaves)", LEAVES),
    (r"aercloud_roots", PLANT),
    (r"aercloud_(block|grass)", SOIL),
    (r"aercloud|aersmog", CLOUD),
    (r"_totem", S("stone", grain="mineral", smooth=(60, 130))),
    (r"combiner", S("stone", smooth=(80, 160))),
    (r"mud_bricks", BRICK),
    (r"aether_(packed_)?mud|packed_aether_mud", MUD),
    (r"virulent_quicksand", S("slime_gel", smooth=(140, 200), blue=120)),
    (r"poison_still", WATER),
    (r"squash_(side|top)|carved_.*squash", FUNGUS),
    (r"squash_stem", PLANT),
    (r"tiki_torch", FIRE),
    (r"chain", "metal_iron"),
    (r"glowing_(spores|vine)|tall_glowing_grass", S("plant_cutout", force=True, emit=glow(v=150, s=0.20, white=220, q=30, floor=80, mx=210))),
    (r"aerglow_blossom_block", S("foliage_leaves", emit=glow(v=200, s=0.25, white=256, q=75, floor=50, mx=150))),
    (r"aerglow|radiant_orchid|enchanted_blossom|golden_vines", GLOW_PLANT),
    (r"sunroot_hanger", S("wood_log", emit=glow(v=190, s=0.45, white=256, q=85, floor=45, mx=150))),
    (r"rotten_roseroot", S("wood_log", blue=40, grain="organic")),
    (r"cloudbloom_carpet", PLANT),
    (r"aerlavender|alien_plant|echaisy|iaspove|sky_tulips|golden_aspess", PLANT),
]

DEEP_AETHER_ITEM = [
    (r"sentry_boots", i_metal("armor", IRON, _BLUE_HEAT)),
    (r"book_of_lore", I_FABRIC),
    (r"holy_sword", i_metal("sword", GOLD, _STAR)),
    (r"blade_of_luck", i_gem("sword", _STAR)),
    (r"storm_bow", S("item_wood", emit=_BLUE_HEAT)),
    (r"skyjade_(staff)", I_MAGIC),
    (r"skyjade_(shield|moa_armor|gloves)", i_gem("armor")),
    (r"skyjade", I_GEM),
    (r"stratus_(ring|pendant|shield|ingot)", i_metal("ingot", SILVER)),
    (r"gravitite_ring", I_GEM),
    (r"squall_plate", i_metal("ingot", SILVER)),
    (r"raw_oratie$", I_GEM),
    (r"bio_crystal|chaos_emerald|slider_eye", I_GEM_GLOW),
    (r"sun_core|afterburner|gentle_wind|wind_shield|windfly_dust", I_MAGIC),
    (r"aercloud_necklace|medal_of_honor", i_metal("ingot", GOLD, metal_mask="brass")),
    (r"spooky_ring", i_metal("ingot", IRON)),
    (r"golden_swet_ball", I_SLIME),
    (r"skyroot_.*bucket", I_WOOD),
    (r"fodder|bouquet|aerglow_blossom|oratie|raw_aerglow_fish|quail$|golden_grass_seeds", I_FOOD),
    (r"cloud_cape|aerwhale_saddle", I_FABRIC),
    (r"ambrosium_tiki_torch", S("item_wood", emit=_EMBER)),
    (r"brass_dungeon_key", i_metal("ingot", GOLD, metal_mask="brass")),
    (r"placeholder", I_WOOD),
]

UNDERGARDEN_HOSTS = {"depthrock": "deepslate", "shiverstone": "stone", "tremblecrust": "stone",
                     "dreadrock": "deepslate"}


def _ug_ores():
    veins = {
        "coal": ("gem", None, None), "diamond": ("gem", None, None),
        "iron": ("metal", IRON, None), "gold": ("metal", GOLD, None),
        "cloggrum": ("metal", IRON, None), "froststeel": ("metal", SILVER, None),
        "utherium": ("gem", None, glow(v=150, s=0.55, white=245, q=45, floor=70, mx=180)),
        "regalium": ("gem", None, glow(v=200, s=0.45, white=248, q=65, floor=40, mx=130)),
        "rogdorium": ("gem", None, glow(v=170, s=0.20, white=240, q=55, floor=45, mx=140)),
    }
    return [(rf"{host}_{name}_ore", ore(v, preset, f0, emit))
            for host, preset in UNDERGARDEN_HOSTS.items() for name, (v, f0, emit) in veins.items()]


UNDERGARDEN_BLOCK = _ug_ores() + [
    # metal and gem blocks
    (r"raw_cloggrum", S("metal_iron", grain="mineral", grain_normal=0.50, smooth=(70, 140))),
    (r"raw_froststeel", S("metal_silver", grain="mineral", grain_normal=0.45, smooth=(100, 170))),
    (r"cloggrum_lantern", LAMP),
    (r"cloggrum", S("metal_iron", grain="mineral", grain_normal=0.25, smooth=(90, 155))),
    (r"froststeel", "metal_silver"),
    (r"utherium_(block|growth)", S("emissive_crystal", emit=glow(v=150, s=0.55, white=245, q=60, floor=50, mx=160))),
    (r"regalium_block", "metal_gold"),
    (r"forgotten_block", S("metal_chrome", f0=PLATINUM)),
    (r"rogdorium_block", CRYSTAL),
    # devices and lights
    (r"infuser_infusing", TECH_GLOW),
    (r"infuser", MACHINE),
    (r"denizen_totem_active", S("wood_log", emit=_BLUE_HEAT)),
    (r"denizen_totem", LOG),
    (r"shard_torch", FIRE),
    (r"gloom_o_lantern", LAMP),
    (r"gloomgourd|boomgourd", FUNGUS),
    # rock and ground
    (r"depthrock_bed", WOOL),
    (r"depthrock_(bricks|tiles)|(cracked|chiseled)_depthrock", BRICK),
    (r"depthrock_pebbles?|polished_depthrock", SMOOTH_STONE),
    (r"depthrock", DEEPSLATE),
    (r"(cracked|chiseled)_(shiverstone|tremblecrust)|(shiverstone|tremblecrust|dreadrock)_bricks", BRICK),
    (r"shiverstone", S("stone", smooth=(80, 165), blue=16)),
    (r"loose_tremblecrust", "cobble"),
    (r"tremblecrust", S("cobble", bevel=0.55, smooth=(50, 120))),
    (r"dreadrock", S("deepslate", smooth=(60, 140))),
    (r"sediment_glass", "stained_glass"),
    (r"sediment", SAND),
    (r"smog_vent", STONE),
    (r"frozen_deepturf_block_top", "snow"),
    (r"frozen_deepturf", S("soil_dirt", smooth=(80, 150))),
    (r"ashen_deepturf_block_top", S("grass_top", blue=45)),
    (r"deepturf_block_top", GRASS),
    (r"(ashen_)?deepturf_block_side", SOIL),
    (r"(mogmoss_rug)", WOOL),
    # sticky, fungal, flora
    (r"goo_block", SLIME),
    (r"seeping_ink", S("slime_gel", smooth=(200, 245))),
    (r"utheric_gronglet|rogdoric_gronglet|gronglet", GLOW_FUNGUS),
    (r"mushroom_veil|veil_mushroom", FUNGUS),
    (r"rogdoric_ancient_root", S("wood_log", emit=_BLUE_HEAT)),
    (r"ancient_root_(side|end)", LOG),
    (r"droopvine.*glowy|glitterkelp|shimmerweed|_bulb|amorous_bristle|utherium_growth", GLOW_PLANT),
    (r"droopvine|blisterberry|underbean|ditchbulb|miserabell|butterbunch|deepturf", PLANT),
]

UNDERGARDEN_ITEM = [
    (r"empty_slot", I_STONE),
    (r"raw_cloggrum", i_metal("ingot", IRON, grain="mineral", smooth=(70, 135))),
    (r"raw_froststeel", i_metal("ingot", SILVER, grain="mineral", smooth=(100, 165))),
    (r"cloggrum_bucket|gwibling_bucket|virulent_mix_bucket", I_BUCKET),
    (r"cloggrum_lantern", i_metal("ingot", IRON, _STAR)),
    (r"regalium", I_GEM_GLOW),
    (r"utherium_crystal|utheric_(shard|cluster)", S("item_gem", emit=glow(v=170, s=0.60, white=246, q=65, floor=50, mx=160))),
    (r"rogdorium", I_GEM),
    (r"catalyst", i_metal("ingot", COPPER, _BLUE_HEAT, metal_mask="neutral")),
    (r"slot$", I_STONE),
    (r"depthrock_pebble", I_STONE),
    (r"denizen_mask|brute_tusk", I_BONE),
    (r"goo_ball|blood_globule", I_SLIME),
    (r"blisterbomb|virulent", I_SLIME),
    (r"ditchbulb|droopvine|mogmoss|glitterkelp|underbean|slop_bowl|gloomgourd|blisterberry|gwibling$|gloomper", I_FOOD),
    (r"spear", i_metal("sword", IRON)),
]

ENDERSCAPE_BLOCK = [
    (r"nebulite_ore_emissive", GLOW_LAYER),
    (r"nebulite_ore", ore("gem", "endstone", emit=glow(v=140, s=0.55, white=246, q=35, floor=70, mx=180))),
    (r"mirestone_nebulite_ore", ore("gem", "deepslate", emit=glow(v=140, s=0.55, white=246, q=35, floor=70, mx=180))),
    (r"mirestone_shadoline_ore", ore("metal", "deepslate", IRON)),
    (r"shadoline_ore", ore("metal", "endstone", IRON)),
    (r"raw_shadoline", S("metal_dark", grain="mineral", grain_normal=0.45, smooth=(80, 150))),
    (r"shadoline", "metal_dark"),
    (r"nebulite_block_active", S("emissive_crystal", emit=glow(v=120, s=0.30, white=225, q=20, floor=100, mx=225))),
    (r"nebulite_block", CRYSTAL_GLOW),
    (r"_emissive$", GLOW_LAYER),
    # devices and lamps
    (r"end_(vault|trial_spawner).*((?<!in)active|_on$|ejecting)", TECH_GLOW),
    (r"end_(vault|trial_spawner)", S("metal_dark", metal_mask="neutral")),
    (r"magnia_sprout.*powered", GLOW_PLANT),
    (r"magnia_sprout", PLANT),
    (r"magnia", S("stone", smooth=(90, 180), grain_color=0.09)),
    (r"blinklamp|end_lamp|bulb_lantern", LAMP),
    (r"blinklight", GLOW_PLANT),
    # rock
    (r"veiled_end_stone", ENDSTONE),
    (r"(mirestone|veradite|kurodite)_bricks", BRICK),
    (r"(chiseled|polished)_(mirestone|veradite|kurodite)", SMOOTH_STONE),
    (r"veradite", S("stone", smooth=(80, 165))),
    (r"mirestone", DEEPSLATE),
    (r"kurodite", S("deepslate", smooth=(65, 150))),
    (r"void_shale", S("deepslate", smooth=(75, 160))),
    (r"marzurock", STONE),
    (r"polished_end_stone|chiseled_end_stone", S("endstone", smooth=(80, 150), grain_normal=0.20)),
    (r"end_stone", ENDSTONE),
    (r"purpur", BRICK),
    # flora and fungi
    (r"(celestial|murublight)_cap", FUNGUS),
    (r"(celestial|corrupt)_(overgrowth|path)_", FUNGUS),
    (r"(celestial|murublight)_bricks", BRICK),
    (r"murublight_shelf", PLANKS),
    (r"(celestial|murublight)_stem", LOG),
    (r"celestial_growth", FUNGUS),
    (r"celestial_chanterelle|murublight_chanterelle", GLOW_FUNGUS),
    (r"drift_jelly", S("slime_gel", emit=glow(v=190, s=0.20, white=240, q=85, floor=40, mx=110))),
    (r"wisp_", PLANT),
    (r"flanger_berry_(vine|flower)|flanger_flower", PLANT),
    (r"flanger_berry", S("mushroom_organic", blue=140, smooth=(90, 160))),
    (r"chorus_cake", FUNGUS),
    (r"corrupt_growth|chorus_sprouts|dry_end_growth|veiled_vines", PLANT),
]

ENDERSCAPE_ITEM = [
    (r"raw_shadoline", i_metal("ingot", IRON, grain="mineral", smooth=(80, 140))),
    (r"nebulite", I_GEM_GLOW),
    (r"rubble_shield", I_STONE),
    (r"rubble_chitin", I_BONE),
    (r"drift_jelly", I_SLIME),
    (r"drift_leggings", S("item_armor_leather", smooth=(130, 200), blue=120)),
    (r"magnia_attractor_active", i_metal("tool", IRON, _VOID, metal_mask="neutral")),
    (r"magnia_attractor", i_metal("tool", IRON, metal_mask="neutral")),
    (r"cracked_mirror", i_metal("ingot", COPPER, metal_mask="brass")),
    (r"(^|/)mirror", i_metal("ingot", COPPER, _BLUE_HEAT, metal_mask="brass")),
    (r"blinklight|bulb_lantern", I_MAGIC),
    (r"murublight_shelf", I_WOOD),
    (r"healing", I_MAGIC),
]

_DD_ORE_GLOW = glow(v=170, s=0.60, white=248, q=55, floor=55, mx=160)


def _dd_ores():
    veins = {"coal": ("gem", None, None), "diamond": ("gem", None, None), "emerald": ("gem", None, None),
             "lapis": ("gem", None, None), "redstone": ("gem", None, _DD_ORE_GLOW),
             "iron": ("metal", IRON, None), "copper": ("metal", COPPER, None), "gold": ("metal", GOLD, None)}
    return [(rf"{host}_{name}_ore", ore(v, "deepslate", f0, emit))
            for host in ("gloomslate", "sculk_stone") for name, (v, f0, emit) in veins.items()]


DEEPERDARKER_BLOCK = _dd_ores() + [
    (r"crystallized_amber", S("crystal_gem", smooth=(160, 225), facet=0.30, blue=230,
                              emit=glow(v=215, s=0.55, white=250, q=85, floor=35, mx=110))),
    (r"porous_sculk_gleam|sculk_gleam", S("emissive_lamp", emit=glow(v=150, s=0.0, white=215, q=35, floor=80, mx=220))),
    (r"gloomslate_light", LAMP),
    (r"lite_block", S("emissive_lamp", emit=glow(v=150, s=0.20, white=220, q=30, floor=90, mx=230))),
    (r"gleam_gel", S("slime_gel", emit=glow(v=190, s=0.0, white=230, q=45, floor=50, mx=150))),
    (r"soundproof_glass", "glass"),
    (r"otherside_portal", PORTAL),
    (r"ancient_vase", S("terracotta", smooth=(70, 130))),
    (r"gloomy_geyser", S("magic_stone_glow", emit=_EMBER)),
    # rock
    (r"sculk_grime_bricks", BRICK),
    (r"(sculk_stone|gloomslate)_(bricks|tiles)|enriched_gloomslate", BRICK),
    (r"cobbled_(sculk_stone|gloomslate)", "cobble"),
    (r"(chiseled|polished|smooth|cut)_(sculk_stone|gloomslate)", SMOOTH_STONE),
    (r"blooming_sculk_stone", S("sculk_organic", emit=_BLUE_HEAT)),
    (r"sculk_stone", S("sculk_organic", blue=20, smooth=(60, 140), grain="mineral", grain_normal=0.34)),
    (r"gloomslate", DEEPSLATE),
    # sculk flesh
    (r"sculk_(tendrils|vines)", S("plant_cutout", emit=_SCULK)),
    (r"gloomy_sculk", S("sculk_organic", emit=_EMBER)),
    (r"sculk|glooming", "sculk_organic"),
    # soil, flora, wood
    (r"echo_soil", S("soil_dirt", emit=glow(v=150, s=0.50, white=240, q=90, floor=40, mx=110))),
    (r"blooming_moss", GRASS),
    (r"echo_leaves", S("foliage_leaves", emit=glow(v=160, s=0.55, white=245, q=88, floor=45, mx=140))),
    (r"echo_sapling", S("plant_cutout", emit=_SCULK)),
    (r"blooming_stem", LOG),
    (r"glowing_", GLOW_PLANT),
    (r"gloomy_cactus", S("mushroom_organic", emit=_EMBER)),
    (r"ice_lily|lily_flower", PLANT),
    (r"gloomy_grass", PLANT),
]

DEEPERDARKER_ITEM = [
    (r"ancient_compass", i_metal("ingot", IRON, _BLUE_HEAT, metal_mask="neutral")),
    (r"sculk_transmitter", i_metal("armor", IRON, _BLUE_HEAT, metal_mask="neutral")),
    (r"resonarium_plate", i_metal("ingot", SILVER, _BLUE_HEAT)),
    (r"resonarium$", I_GEM_GLOW),
    (r"soul_crystal|echo_shard", I_GEM_GLOW),
    (r"soul_elytra", S("item_fabric", emit=_SCULK)),
    (r"sonorous_staff|soul_dust|heart_of_the_deep|(^|/)lite$", S("item_magic_glow", emit=glow(v=140, s=0.45, white=232, q=60, floor=60, mx=200))),
    (r"gleam_gel|grime_ball", I_SLIME),
    (r"grime_brick", I_STONE),
    (r"warden_carapace", S("item_armor_leather", smooth=(110, 180), emit=_SCULK)),
    (r"sculk_bone", I_BONE),
    (r"glowing_flowers", S("item_food", emit=_BLUE_HEAT)),
    (r"angler_fish|bloom_berries", I_FOOD),
]

RULES = {
    "eternal_starlight": {"block": ETERNAL_STARLIGHT_BLOCK, "item": ETERNAL_STARLIGHT_ITEM},
    "twilightforest": {"block": TWILIGHT_BLOCK, "item": TWILIGHT_ITEM},
    "aether": {"block": AETHER_BLOCK, "item": AETHER_ITEM},
    "deep_aether": {"block": DEEP_AETHER_BLOCK, "item": DEEP_AETHER_ITEM},
    "undergarden": {"block": UNDERGARDEN_BLOCK, "item": UNDERGARDEN_ITEM},
    "enderscape": {"block": ENDERSCAPE_BLOCK, "item": ENDERSCAPE_ITEM},
    "deeperdarker": {"block": DEEPERDARKER_BLOCK, "item": DEEPERDARKER_ITEM},
}


# ------------------------------------------------------------------- classifier

def _first(rules, name):
    for pattern, spec in rules:
        if re.search(pattern, name):
            return dict(spec) if isinstance(spec, dict) else spec
    return None


def classify(namespace, rel_path, kind):
    """Preset name or override dict for one texture; "auto" if no rule matches."""
    name = rel_path.rsplit(".", 1)[0].split("/", 1)[-1].lower()
    rules = RULES.get(namespace, {}).get(kind, [])
    if kind == "item":
        # Trims, eggs and discs are never gear, whatever material they mention.
        if re.search(r"spawn_egg$|music_disc|smithing_template", name):
            return _first(SHARED_ITEM, name)
        spec = _gear(namespace, name) or _first(rules, name) or _first(SHARED_ITEM, name)
    else:
        spec = _first(rules, name) or _first(SHARED_BLOCK, name)
    if spec is None:
        return "auto"
    return dict(spec) if isinstance(spec, dict) else spec


SHOWCASE = """
eternal_starlight:block/grimstone eternal_starlight:block/grimstone_deepsilver_ore
eternal_starlight:block/lunar_planks eternal_starlight:block/blue_starlight_crystal_block
eternal_starlight:block/eternal_ice eternal_starlight:block/golem_steel_block
eternal_starlight:item/starfire_sword twilightforest:block/nagastone_face_front
twilightforest:block/underbrick twilightforest:block/twilight_oak_log
twilightforest:block/towerdev_reactor_on twilightforest:block/fiery_block
twilightforest:item/knightmetal_ingot twilightforest:item/twilight_scepter
aether:block/natural/holystone aether:block/natural/ambrosium_ore
aether:block/natural/blue_aercloud aether:item/weapons/valkyrie_lance
deep_aether:block/roseroot_leaves deep_aether:item/skyjade_sword
undergarden:block/depthrock_utherium_ore undergarden:block/smogstem_planks
undergarden:item/cloggrum_ingot enderscape:block/nebulite_ore
enderscape:block/shadoline_block enderscape:block/celestial_cap
deeperdarker:block/sculk_stone deeperdarker:block/sculk_gleam
deeperdarker:item/warden_sword deeperdarker:item/soul_crystal
""".split()


def _showcase_sheet(summary, output_dir, path):
    wanted = {"assets/{}/textures/{}.png".format(*entry.split(":")) for entry in SHOWCASE}
    picked = [r for r in summary["results"] if r["name"] in wanted and not r["error"]]
    found = engine._collect_sources(NAMESPACES, False)
    sources = {name: png for name, png, _ in engine._read_sources(found, [r["name"] for r in picked])}
    engine.make_contact_sheet(engine._sheet_entries(picked, sources, output_dir, len(picked)), path)
    print(f"  contact sheet: {path} ({len(picked)}/{len(wanted)} showcase textures)")


def run(output_dir=DEFAULT_OUTPUT, contact_sheet_path=DEFAULT_SHEET):
    output_dir = os.path.abspath(output_dir)
    summary = engine.process_domain(DOMAIN, NAMESPACES, output_dir, classifier=classify, max_workers=2)
    if contact_sheet_path:
        _showcase_sheet(summary, output_dir, contact_sheet_path)
    return summary


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    result = run()
    total = max(1, result["count"])
    generic = result["presets"].get("item_generic", 0)
    print(f"  item_generic: {generic}/{total} ({100 * generic / total:.2f}%)")
    sys.exit(1 if result["errors"] else 0)
