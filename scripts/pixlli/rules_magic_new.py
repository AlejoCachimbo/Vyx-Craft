"""Pixlli PBR material rules for the second magic wave (``magic_new``).

Run with ``uv run --with pillow --with numpy --with scipy python scripts/pixlli/rules_magic_new.py``.

Rules are matched against "<kind>/<path without .png>", first match wins. A namespace's own
rules come first, then the shared wood / rock / plant / food rules, then the engine default.
Occultism, Malum, Iron's Spellbooks and Neo Vitae keep the rules of the older modules, so
their remaining textures match what the pack already has.
"""

from __future__ import annotations

import os
import re
import sys

try:
    from . import pixlli_engine as E
    from . import rules_magic_occult as MO
    from . import rules_neovitae_mekanism as NM
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pixlli_engine as E
    import rules_magic_occult as MO
    import rules_neovitae_mekanism as NM

NAMESPACES = ["goety", "goetydelight", "goety_cataclysm", "goetyiron", "hexerei", "hexalia",
              "astralsorcery", "observerlib", "vampirism", "vampiresdelight", "werewolves", "bmaddon",
              "darkermagic", "l2magic", "pandora", "reliquified_ars_nouveau",
              "reliquified_irons_spells_and_spellbooks", "reliquified_artifacts", "mowzies_cataclysm",
              "farmers_spell", "eccentrictome", "neovitae", "occultism", "malum", "irons_spellbooks",
              "better_crossbows"]

SKIP = object()

S, gilded, ingot, trim_item = MO.S, MO.gilded, MO.ingot, MO.trim_item


def Em(v=150, s=0.45, white=256, q=0, floor=60, mx=190):
    """Emission window: only saturated pixels brighter than ``v`` (``white`` adds pale ones)."""
    return E._emit(v=v, s=s, white=white, q=q, floor=floor, mx=mx)


def glow(preset="magic_stone_glow", over=None, **kw):
    return S(preset, emit=Em(**kw), **(over or {}))


# ------------------------------------------------------------------ shared materials

_NOREL = dict(bevel=0.0, crevice=0.0, highlight=0.0, level=0.0, grain="none", grain_normal=0.0,
              grain_color=0.0, ao=0.0)
LAYER = MO.LAYER_GLOW                                    # emission-only overlay layers
ARRAY = S("emissive_lamp", smooth=(90, 140), emit=E._emit(v=1, floor=90, mx=190), force=True, **_NOREL)

MARBLE = S("stone", smooth=(112, 178), grain_normal=0.16, grain_color=0.045, crevice=0.11, bevel=0.36)
SOOTY = S("stone", smooth=(100, 165), grain_normal=0.18, grain_color=0.05)
POLISHED = MO.POLISHED
GILT_MARBLE = S("stone", f0=E.GOLD, metal_mask="warm", smooth=(125, 185), grain_normal=0.10, grain_color=0.035)
GILT_STONE = gilded()
GILT_WOOD = gilded(grain="wood_h")
STONE, BRICK, COBBLE, SOIL, SAND = "stone", "brick", "cobble", "soil_dirt", "sand_gravel"
PLANKS = "wood_planks"
FRAMED = S("wood_planks", seams=False, merge=12)         # furniture, doors, framed boards
POLWOOD = S("wood_stripped", smooth=(95, 160))
LOG, LOG_TOP, STRIPPED = "wood_log", MO.LOG_TOP, "wood_stripped"
WOODSHEET = S("wood_planks", seams=False, merge=12, corner=0.14)
LEAVES, PLANT, FUNGUS = "foliage_leaves", "plant_cutout", "mushroom_organic"
CLOTH, LEATHER, BONE = "fabric_wool", "leather_hide", "bone_fossil"
FLESH, WAX = MO.FLESH, MO.WAX
FOOD_BLOCK = S("mushroom_organic", smooth=(70, 145), grain_color=0.05, merge=10, blue=90)
FLUID = "fluid_water"
CRYSTAL = "crystal_gem"

IRON_M, DARK, SILVER_M, GOLD_M, COPPER_M = "metal_iron", "metal_dark", "metal_silver", "metal_gold", "metal_copper"
PALE_STEEL = S("metal_iron", smooth=(125, 178))
MACHINE = "machine_metal"
# Mostly wood or stone UV sheet with real steel / gold parts: only those turn metallic.
STEEL_PARTS = S("machine_metal", metal_mask="neutral", grain="mineral", grain_color=0.05)

# items
IGLOW = S("item_magic_glow", emit=Em(v=165, s=0.45, q=55, floor=50, mx=170))   # pale paint never glows
SWORD, TOOL, GEMTOOL = "item_sword_metal", "item_tool_metal", "item_sword_gem"
AMETAL, ALEATHER, FABRIC = "item_armor_metal", "item_armor_leather", "item_fabric"
FOOD, DRINK, GEM, IWOOD, GENERIC = "item_food", "item_potion", "item_gem", "item_wood", "item_generic"
DUST, PAPER, DISC, BONE_I = MO.DUST, MO.PAPER, MO.DISC, MO.BONE_ITEM
ROCK_I = S("item_generic", grain="mineral", smooth=(60, 140))
FOCUS = S("item_magic_glow", emit=Em(v=225, s=0.55, q=80, floor=40, mx=100))   # spell discs: faint
WAXI = S("item_food", smooth=(105, 170))
GOLD_I, IRON_I, SILVER_I = ingot(E.GOLD), ingot(E.IRON), ingot(E.SILVER)
GOLDTRIM = trim_item("item_ingot_metal")
JEWEL = trim_item("item_gem")
BUCKET = ingot(E.IRON, metal_mask="neutral")
CROSSBOW = S("item_tool_metal", f0=E.IRON, metal_mask="neutral", grain="wood_h", grain_color=0.08)


# ------------------------------------------------------------------ shared rules

# Glow layers, common to all namespaces.
_LAYERS = [
    (r"^(block|item)/.*(_emissive|_emission)$", LAYER),
]

# Materials that read the same everywhere. Order matters.
_SHARED = [
    # items
    (r"^item/.*music_disc", DISC),
    (r"^item/.*_bucket$|^item/bucket_", BUCKET),
    (r"^item/.*(_boat|_chest_boat|_sign|_door|_trapdoor)$", IWOOD),
    # fluids
    (r"^block/.*lava_(still|flow)", "fluid_lava"),
    (r"^block/.*(water|blood|milk|potion|tallow|liquid|starlight)\w*_(still|flow|flowing|boiling|overlay)$", FLUID),
    # plants and wood
    (r"^block/.*leaves(?!_stage)", LEAVES),
    (r"^block/.*(sapling|_stage_?\d|_bush\b|_bush_|flower|_fern|_grass(_sprout)?$|_sprout|_vines?(_plant)?(_lit)?$|"
     r"_roots?$|lily_pad)", PLANT),
    (r"^block/.*stripped_\w*log_top$", LOG_TOP),
    (r"^block/.*stripped_\w*log", STRIPPED),
    (r"^block/.*(_log_top|_stem_top)$", LOG_TOP),
    (r"^block/.*(_log|_bark|_wood)$", LOG),
    (r"^block/.*(planks|plank_wall)", PLANKS),
    (r"^block/.*bookshelf", MO.BOOKSHELF),
    (r"^block/.*(_door|_trapdoor|cabinet|crate|_shelf)", FRAMED),
    # rock and ground
    (r"^block/.*(cobbled|cobble|cragrocks)", COBBLE),
    (r"^block/.*(bricks?|tiles|pavement|shingles)(_|$)", BRICK),
    (r"^block/.*(polished|chiseled|smooth|pillar|plinth)", POLISHED),
    (r"^block/.*(dirt(?!y)|soil(?!ed)|farmland|mud|podzol|_path)", SOIL),
    (r"^block/.*(stone|basalt|rock|slate|deepslate)", STONE),
    # food-like and generic items
    (r"^item/.*(seeds?|petals|berries|mushroom|fungus)$", FOOD),
    (r"^item/.*(scroll|paper|parchment|letter|note|blueprint|banner_pattern|manuscript|research)", PAPER),
]


# ------------------------------------------------------------------ goety

_GOETY = [
    (r"^block/empty$|nameless_staff_orb_(colorless|mid|center_colorless)$|_colorless_layer$|^block/void_flame$|^item/broken_overlay$|"
     r"^item/empty_slot|^item/pedestal_dummy$", SKIP),
    (r"^block/(chorus_fern_glow|end_growth_block_glow|grown_\w+_glow|tall_end_grass_glow|large_chorus_fern_\w+_glow|"
     r"dark_altar_activated|plinth_charge)$", LAYER),
    # --- worn armor and curios (UV sheets)
    (r"^models/armor/(frost_layer)", S(AMETAL, f0=0, grain="fine", smooth=(150, 215), blue=150)),
    (r"^models/armor/malefic_helm", BONE_I),
    (r"^models/armor/", AMETAL),
    (r"^models/curios/unholy_hat_halo", glow("item_armor_metal", v=150, s=0.5, floor=90, mx=220, over={"f0": E.GOLD})),
    (r"^models/curios/(\w*crown|amethyst_necklace|feline_amulet|pendant_of_hunger|sea_amulet|star_amulet|"
     r"targeting_monocle)", trim_item("item_armor_metal")),
    (r"^models/curios/eternal_cauldron", glow("item_armor_metal", v=150, s=0.6, floor=60, mx=170)),
    (r"^models/curios/(brew_bag|focus_bag|grave_glove|wayfarers_belt|spiteful_belt|thrash_glove|crone_hat)", ALEATHER),
    (r"^models/curios/", FABRIC),
    # --- machines, altars, apparatus
    (r"^block/(animator_)", glow("machine_tech_glow", v=150, s=0.45, floor=80, mx=220)),
    (r"^block/(sculk_|shriek_obelisk)", glow("sculk_organic", v=150, s=0.55, floor=60, mx=190)),
    (r"^block/(crypt_spawner|crypt_vault|void_spawner|void_vault|wind_vault)/.*(active|ejecting|_on|ominous)",
     glow("metal_dark", v=150, s=0.55, floor=60, mx=200)),
    (r"^block/(crypt_spawner|crypt_vault|void_spawner|void_vault|wind_vault)/", DARK),
    (r"^block/(dark_altar|pedestal|plinth)_(end_stone|marble|prismarine)$", POLISHED),
    (r"^block/(dark_altar|pedestal|plinth)(_|$)", STONE),
    (r"^block/(brazier_fire|brazier_soul_fire|necro_brazier_fire|ominous_pyre_fire|soul_burn)$",
     glow("emissive_fire", v=60, s=0.25, white=235, floor=120, mx=250)),
    (r"^block/(cursed_infuser|soul_absorber|soul_mender)_litup$",
     glow("emissive_fire", v=110, s=0.35, floor=100, mx=235)),
    (r"^block/(cursed_infuser|soul_absorber|soul_mender)_litdown$", STONE),
    (r"^block/(brazier_fireless)$", SAND),
    (r"^block/(blackstone|brick|deepslate|marble|nether_brick|ominous_stone|shade|stone)_brazier$", STONE),
    (r"^block/necro_brazier$", glow(v=150, s=0.6, floor=60, mx=190)),
    (r"^block/ominous_pyre$", STONE),
    (r"^block/(frosted_throne)", S("ice_packed", smooth=(130, 215))),
    (r"^block/(royal_throne)", CLOTH),
    (r"^block/\w+_throne", STONE),
    (r"^block/(witch_cauldron|cursed_infuser|grim_infuser|soul_absorber|soul_mender|sealer_side|sealer_top|"
     r"sealer_front|sealer_bottom|whirling_cage|blazing_cage)(_bottom|_top|_side)?$", DARK),
    (r"^block/(blazing_cage_active|sealer_\w+_lit)$", glow("metal_dark", v=150, s=0.55, floor=70, mx=210)),
    (r"^block/sealer_seal$", glow(v=110, s=0.5, floor=60, mx=170)),
    (r"^block/(monstrous_core|night_beacon)$", glow(v=150, s=0.4, floor=60, mx=190)),
    (r"^block/redstone_heart$", glow(v=190, s=0.45, floor=50, mx=170)),
    (r"^block/arca$", glow(v=110, s=0.45, floor=30, mx=90)),
    (r"^block/apparition_door", glow(v=170, s=0.6, floor=70, mx=200)),
    (r"^block/(ominous_idol_active|ominous_decree_powered|shade_gravestone_active|shade_ossuary_active|"
     r"marble_wind_blower_\w+_on|wind_blower_\w+_on|ghost_fire_trap_side_powered)$",
     glow(v=150, s=0.4, white=256, floor=60, mx=200)),
    (r"^block/(ominous_idol|ominous_decree|shade_gravestone|shade_ossuary|wall_shrine|ghost_fire_trap|hook_bell|"
     r"creeper_totem|skull_pile$)", STONE),
    (r"^block/wolf_totem", STONE),
    (r"^block/(marble_wind_blower)", GILT_MARBLE),
    (r"^block/wind_blower", GILT_WOOD),
    # --- void, crystals, lamps, fluids
    (r"^block/(void_still|void_flow|void_barrel_liquid|void_major_spread|void_minor_spread|void_flame)$",
     glow("fluid_water", v=150, s=0.5, floor=50, mx=170)),
    (r"^block/(void_frame_filled|void_frame_eye|void_shrine_side\d)$",
     glow("obsidian", v=150, s=0.4, floor=60, mx=190)),
    (r"^block/(void_block|void_frame|void_shrine)", glow("obsidian", v=200, s=0.5, floor=40, mx=130)),
    (r"^block/void_barrel", MACHINE),
    (r"^block/end_mineral_(still|flow)", glow("fluid_water", v=120, s=0.4, floor=40, mx=130)),
    (r"^block/(cauldron_fluid|failed_brew|end_mud_(still|flow))$", FLUID),
    (r"^block/polar_crystal_on$", "emissive_crystal"),
    (r"^block/(polar_crystal|resonance_crystal_off)$", CRYSTAL),
    (r"^block/resonance_crystal_on$", "emissive_crystal"),
    (r"^block/(crystal_ball|pale_crystal_ball)$", S("glass", f0=E.GOLD, metal_mask="warm")),
    (r"^block/(end_lamp|freezing_lamp|jade_crystal_lamp|jade_light|lamp_on)$", "emissive_lamp"),
    (r"^block/(freezing_lamp_off|lamp_off)$", S("glass", smooth=(170, 220))),
    (r"^block/purpur_lamp$", glow("emissive_lamp", v=220, s=0.0, white=235, floor=90, mx=235)),
    (r"^block/purpur_lamp_off$", BRICK),
    (r"^block/(end_lantern|haunted_lamp|pine_lantern|steep_lamp|steep_sconce|windswept_lamp|stash_urn$)",
     glow("item_wood", v=215, s=0.45, white=245, floor=80, mx=220)),
    (r"^block/end_rod_block|^block/purpur_end_rod_block/", glow(v=240, s=0.0, white=240, floor=80, mx=200)),
    # --- metals
    (r"^block/(cursed_metal|dark_alloy|dark_anvil|chipped_dark_anvil|damaged_dark_anvil|dark_plate|dark_mold|"
     r"cursed_bars|cursed_cage|void_mold)", DARK),
    (r"^block/(pale_steel)", PALE_STEEL),
    (r"^block/iron_dungeon", IRON_M),
    (r"^block/rusty_iron", "metal_rusted"),
    (r"^block/gold_(arch|banded|holder|plated)_marble", GILT_MARBLE),
    (r"^block/gold_\w*highrock", GILT_STONE),
    (r"^block/(gold_|indented_gold|carved_indented_gold|chiseled_indented_gold)", GOLD_M),
    (r"^block/diamond_mold", S("crystal_gem", facet=0.3)),
    (r"^block/(awakened_emerald)", glow("crystal_gem", v=200, s=0.5, floor=40, mx=110)),
    (r"^block/(reinforced_redstone)", glow("machine_metal", v=110, s=0.7, floor=40, mx=120)),
    (r"^block/jade_ore", "ore_gem"),
    (r"^block/jade", S("crystal_gem", facet=0.12, smooth=(130, 195), blue=120)),
    # --- marble
    (r"^block/(marble|cracked_marble|marble_slab\w*|slate\w*marble\w*|washed_slate_marble|weathered_slate_marble|"
     r"worn_slate_marble|silt_marble\w*|silt_slate_marble)", MARBLE),
    # --- carpets, glass, mirrors, containers
    (r"^block/(royal_carpet|frosty_carpet)/", CLOTH),
    (r"^block/haunted_glass\w*tinted|tinted$", "stained_glass"),
    (r"^block/(haunted_glass|shade_glass)", "glass"),
    (r"^block/haunted_mirror", trim_item("item_potion")),
    (r"^block/(haunted_jug|witch_pole)", WOODSHEET),
    (r"^block/(pithos|crypt_urn)", "terracotta"),
    (r"^block/(candle|soul_candlestick)", glow("item_wood", v=235, s=0.25, white=250, floor=70, mx=190)),
    # --- wood with trim
    (r"^block/(studded|rimmed|lined)_\w*log", gilded(grain="wood_v")),
    (r"^block/(thatched|compacted)", PLANKS),
    (r"^block/(pine_firewood|steep_firewood)", LOG),
    # --- nature
    (r"^block/(spider_)", FUNGUS),
    (r"^block/(red_moss$|snowy_red_moss|snow_red_moss)", "grass_top"),
    (r"^block/(red_moss_dirt\w*)$", SOIL),
    (r"^block/(forbidden_grass)", SOIL),
    (r"^block/(end_dirt|grassy_end_dirt|cobbled_dirt|cobbled_dark_dirt|snowy_dirt|snowy_dark_dirt)$", SOIL),
    (r"^block/(chorus_grass|end_grass$)", PLANT),
    (r"^block/(chorus_grass_block\w*|chorus_grass_dirt)", "grass_top"),
    (r"^block/(chorus_stalk|large_chorus_stalk|chorus_tall_grass|tall_\w+_grass|sienna|corpse_blossom|"
     r"windswept_dead_bush|sws_tendril|mandala|magic_thorn|chorus_blossom|overgrown)", PLANT),
    (r"^block/vine_block|hardened_leaves", LEAVES),
    (r"^block/windswept_foliage/mountain_bluet", PLANT),
    (r"^block/end_growth", FUNGUS),
    (r"^block/(end_limestone_growth)", STONE),
    (r"^block/snow_bricks", "snow"),
    (r"^block/(silt_|soiled_|dirty_|grassy_|snowy_|mossy_|muddy_|mixed_|messy_|grown_|detritus)", STONE),
    (r"^block/(end_soil|end_mud|grave_soil|dark_dirt)", SOIL),
    (r"^block/(highrock|shade_|ominous_stone|crypt_|end_rock|siltstone|crag)", STONE),
    # --- items: armor and clothing
    (r"^item/(black_iron|cursed_knight|cursed_paladin)_(helmet|chestplate|leggings|boots)", AMETAL),
    (r"^item/dark_(helmet|chestplate|leggings|boots)", AMETAL),
    (r"^item/(\w*wolf_armor|black_beast\w*|warg_\w+armor)", AMETAL),
    (r"^item/gold_(ravager|trampler)_armor", trim_item("item_armor_metal")),
    (r"^item/diamond_(ravager|trampler)_armor", S("item_armor_metal", f0=0, grain="fine", smooth=(170, 230))),
    (r"^item/(iron|netherite)_(ravager|trampler)_armor|malefic_helm$|blazing_helm", AMETAL),
    (r"^item/(\w+_robe\w*|\w*cape\w*|\w*fabric|\w*turban|\w*hat(_hedge)?|unholy_hat_halo|reaper_silk|warlock_sash)$",
     FABRIC),
    (r"^item/(\w*crown\w*)", trim_item("item_armor_metal")),
    (r"^item/(grave_glove|thrash_glove|brew_bag|focus_bag|focus_pack|treasure_pouch|wayfarers_belt|spiteful_belt)",
     ALEATHER),
    (r"^item/magic_shield", trim_item("item_armor_metal")),
    # --- items: weapons, staffs, tools
    (r"^item/\w*staff", IGLOW),
    (r"^item/(dark_wand|\w*_wand)$", IGLOW),
    (r"^item/hunters_bow", IWOOD),
    (r"^item/(diamond_ice_axe|frozen_blade|eerie_pickaxe|blade_of_ender)", GEMTOOL),
    (r"^item/(\w*_sword|\w*scythe|\w*dagger\w*|fell_blade|wicked_boline|savage_tooth|venomous_fang)", SWORD),
    (r"^item/(\w*axe$|\w*hammer\w*|\w*mace\w*|\w*shovel|\w*pickaxe|\w*_hoe|\w*ladle|stormlander\w*)", TOOL),
    (r"^item/haunted_broom", IWOOD),
    # --- items: jewellery, metals, containers
    (r"^item/(ring_of\w*|\w*amulet\w*|\w*charm\w*|pendant\w*|command_horn\w*|blazing_horn|raiding_horn|target_monocle)",
     JEWEL),
    (r"^item/(cursed|dark|pale_steel|terminum)_ingot$", IRON_I),
    (r"^item/(\w*key|\w*chain|ominous_shackles|ominous_saddle)$", GOLDTRIM),
    (r"^item/(\w*totem)", trim_item("item_ingot_metal")),
    (r"^item/(eternal_cauldron\w*)", glow("item_armor_metal", v=150, s=0.6, floor=60, mx=170)),
    (r"^item/(\w*bottle\w*|soul_jar\w*|empty_soul_jar|unholy_blood|undeath_potion|witches_brew|flying_ointment|"
     r"aging_cream|unguent|resilience_lotion|repair_putty|ectoplasm$)", DRINK),
    (r"^item/(\w*sign|\w*boat|\w*door|haunted_painting|haunted_armor_stand|ringed_bark)$", IWOOD),
    (r"^item/(ominous_\w*statue|ominous_statue|hook_bell|waystone\w*)", ROCK_I),
    (r"^item/(\w*grimoire\w*|black_book|infernal_tome|viziers|shrouded_blueprint)", IGLOW),
    (r"^item/(crystal_ball|pale_crystal_ball)", DRINK),
    (r"^item/(soul_emerald|soul_ruby|magic_emerald|jade|void_shard|ominous_shard|amethyst|soul_transfer|ice_cube)$",
     GEM),
    (r"^item/(bone_shard)", BONE_I),
    (r"^item/(\w*_dust|end_soil_debris|detritus\w*)$", DUST),
    (r"^item/(\w*feet_of_frog|spider_egg|\w*wartful_egg|henbane\w*|nightshade\w*|snap_warts|chorus_growth|"
     r"red_moss_growth|quick_growing_seed|poison_quill_seed)", FOOD),
    (r"^item/fungus/", FOOD),
    (r"^item/(research|sherd)/", PAPER),
    (r"^item/(arca_compass/)", trim_item("item_ingot_metal")),
    (r"^item/focus/", FOCUS),
    # cores, eyes, souls
    (r"^item/", IGLOW),
]


# ------------------------------------------------------------------ goetydelight / addons

_GDELIGHT = [
    (r"^block/.*cooking_pot\w*", None),  # resolved below by pot material
    (r"^block/doll/", CLOTH),
    (r"^block/(shade|night)_stove_\w+_on$", glow(v=150, s=0.45, floor=80, mx=225)),
    (r"^block/(shade|night)_stove_", STONE),
    (r"^block/(marble_door\w*|marble_trapdoor|marble|blue_marble|jungle_marble|nether_marble|silt_marble\w*)$", MARBLE),
    (r"^block/(dripmarble_block|pointed_dripmarble)", STONE),
    (r"^block/soul_cage", DARK),
    (r"^block/(black_iron_knife|spectre_knife|venomous_spider_knife)", SWORD),
    (r"^block/metamorphic|_stem$", PLANT),
    (r"^block/\w*(ash_rice|pea_soup)\w*", FOOD_BLOCK),
    (r"^block/ectoplasmic_melon", glow("slime_gel", v=190, s=0.4, floor=40, mx=120)),
    (r"^block/", FOOD_BLOCK),
    (r"^item/(\w*knife|marble_op_sword|false_proverbs\w*)", SWORD),
    (r"^item/(\w*brush|sugar_scepter)", TOOL),
    (r"^item/focus/", FOCUS),
    (r"^item/(viziers_cookbook)", IGLOW),
    (r"^item/(pointed_dripmarble|marble_door)", ROCK_I),
    (r"^item/(boat_plate)", IWOOD),
    (r"^item/.*(drink|_tea|brew|ramune|raki|slush|syrup|sauce$|skull_shot|bubble_tea)", DRINK),
    (r"^item/", FOOD),
]


def _cooking_pot(stem):
    if "black_iron" in stem or "cursed_ingot" in stem:
        return DARK
    return S("machine_brass", f0=E.GOLD, metal_mask="all", grain_color=0.04)


_GCATA = [
    (r"^block/(fabricator\w*|mechanized_iron_block)$", glow("machine_tech_glow", v=170, s=0.6, floor=60, mx=200)),
    (r"^block/(ancient_plating|netherite_plating)", DARK),
    (r"^block/void_mold", DARK),
    (r"^item/(ignited_helm)", AMETAL),
    (r"^item/mechanized_core", GOLDTRIM),
    (r"^item/soul_jar", DRINK),
    (r"^item/focus/", FOCUS),
    (r"^item/", IGLOW),
]

_GIRON = [
    (r"^item/(\w*arcane_focus|hemolytic_ring)$", S("item_magic_glow", f0=E.IRON, metal_mask="neutral")),
    (r"^item/fireboss_respawn", GOLD_I),
    (r"^item/", IGLOW),
]


# ------------------------------------------------------------------ hexerei

_HWOOD = r"(mahogany|willow|witch_hazel)"
_HEXEREI = [
    (r"^block/blank$", SKIP),
    (r"^block/candle_glow_layer", LAYER),
    (r"^block/potion_layer$", FLUID),
    # --- fluids
    (r"^block/quicksilver_", S("fluid_water", f0=E.SILVER, smooth=(225, 250))),
    (r"^block/lava_", "fluid_lava"),
    (r"^block/(mixing_cauldron_fire)", glow("emissive_fire", v=60, s=0.25, floor=120, mx=250)),
    (r"^block/(mixing_cauldron_dye)", FLUID),
    # --- glass parts (the wood frames around them are wood)
    (r"^block/.*(_window_glass|_window_pane_glass|_door_\w+_glass|_trapdoor_glass|_top_glass|_connected_glass)$",
     "glass"),
    (r"^block/(waxed_)?stone_window", STONE),
    # --- woods
    (r"^block/.*%s_log_top" % _HWOOD, LOG_TOP),
    (r"^block/.*stripped_\w*log", STRIPPED),
    (r"^block/%s_log$" % _HWOOD, LOG),
    (r"^block/.*%s_(leaves|vines)" % _HWOOD, LEAVES),
    (r"^block/.*%s_sapling" % _HWOOD, PLANT),
    (r"^block/.*(polished_smooth|window)", POLWOOD),
    (r"^block/.*(polished_%s_planks|%s_planks)" % (_HWOOD, _HWOOD), PLANKS),
    (r"^block/.*(polished_|_connected\d?$|_pillar|_door|_trapdoor|_altar|altar_|courier_depot|drying_rack|"
     r"broom_stand|woodcutter_%s|hanging_sign)" % _HWOOD, FRAMED),
    # --- fabric
    (r"^block/.*infused_fabric\w*(ornate|carpet)", gilded(grain="woven", blue=0)),
    (r"^block/.*infused_fabric", CLOTH),
    # --- apparatus and props
    (r"^block/candle(_dye|_wick|_base_layer|_particle|_swirl_layer)?$", WAX),
    (r"^block/candle_base_layer2$", GOLD_M),
    (r"^block/candle_base_layer1$", DARK),
    (r"^block/candle_herb_layer", PLANT),
    (r"^block/candelabra\w*$", S("metal_dark", metal_mask="neutral")),
    (r"^block/(chain|cauldron_particle|mixing_cauldron\w*|dipper_block|tablet)$", DARK),
    (r"^block/sage_burning_plate", GOLD_M),
    (r"^block/crystal_ball", S("glass", f0=E.GOLD, metal_mask="warm")),
    (r"^block/(\w*coffer_dye_layer)", CLOTH),
    (r"^block/entangled_coffer", glow("item_wood", v=110, s=0.6, floor=50, mx=160)),
    (r"^block/coffer", GILT_WOOD),
    (r"^block/book", LEATHER),
    (r"^block/(courier_letter|owl_package|courier_package)", CLOTH),
    (r"^block/owl_courier_depot_placard", GOLD_M),
    (r"^block/herb_jar$", "glass"),
    (r"^block/(herb_jar_herbs|herb_jar_particle|dried_sage|sage_bundle|flower\d|lily)", PLANT),
    (r"^block/(herb_drying_rack)", WOODSHEET),
    (r"^block/(broom\w*)", WOODSHEET),
    (r"^block/pestle", STONE),
    (r"^block/(\w*selenite\w*|\w*amethyst_bud)", S("crystal_gem", blue=190)),
    (r"^block/scrap_block", "metal_rusted"),
    (r"^block/woodcutter_saw", IRON_M),
    (r"^block/blood_sigil", glow(v=110, s=0.7, floor=40, mx=110)),
    (r"^block/(belladonna|mandrake|mugwort|yellow_dock|sage|potted)", PLANT),
    # --- worn armor
    (r"^models/armor/reading_glasses", GOLDTRIM),
    (r"^models/armor/(druid|orc)", ALEATHER),
    (r"^models/armor/", FABRIC),
    # --- items
    (r"^item/(crow_active_amulet_trinket)", LAYER),
    (r"^item/\w*amulet\w*|^item/(gold_rings|broom_keychain)", GOLD_I),
    (r"^item/(broom_netherite_tip|reading_glasses)", IRON_I),
    (r"^item/(broom_thruster_brush)", TOOL),
    (r"^item/warhammer", CROSSBOW),
    (r"^item/(druid|orc)_", ALEATHER),
    (r"^item/(mushroom_)?witch_(boots|chestplate|helmet|hat)(_overlay)?$", FABRIC),
    (r"^item/(\w*satchel\w*|broom_seat\w*|armor_scrap)", ALEATHER),
    (r"^item/(cloth|infused_fabric|book_canvas)$", FABRIC),
    (r"^item/(\w*broom_brush\w*|moon_dust_brush|wet_moon_dust_brush)", S("item_fabric", grain="organic")),
    (r"^item/(crow_flute\w*|dowsing_rod|broom_waterproof_tip|broom_whistle)$", IWOOD),
    (r"^item/(dowsing_rod_leaves\w*|sage\w*|dried_\w+|\w+_leaves|\w+_flowers|mandrake_root|seed_mixture|"
     r"mindful_trance_blend|belladonna_berries)$", FOOD),
    (r"^item/(\w*bottle)$", DRINK),
    (r"^item/(selenite_shard)", GEM),
    (r"^item/(moon_dust|impurities|tallow_impurity)$", DUST),
    (r"^item/(wax_blend|\w*waxing_kit|animal_fat|packing_peanut)$", WAXI),
    (r"^item/blood_sigil", glow("item_generic", v=110, s=0.7, floor=40, mx=110)),
    (r"^item/tablet_template", ROCK_I),
]


# ------------------------------------------------------------------ hexalia

_HEXALIA = [
    (r"^block/celestial_bloom_open_emissive", LAYER),
    (r"^models/armor/bogshade", ALEATHER),
    (r"^models/armor/", FABRIC),
    (r"^block/(candle_skull_lit|wither_candle_skull_lit)", glow("bone_fossil", v=230, s=0.62, floor=60, mx=170)),
    (r"^block/(candle_skull|wither_candle_skull)", BONE),
    (r"^block/celestial_crystal_block", "emissive_crystal"),
    (r"^block/censer_log_lit", glow("wood_log", v=190, s=0.6, floor=90, mx=230)),
    (r"^block/(censer_base|small_cauldron|ritual_table|shelf_base|rustic_oven)", DARK),
    (r"^block/(ritual_brazier|shelf_support|nesting_block)", WOODSHEET),
    (r"^block/dreamcatcher", FRAMED),
    (r"^block/(hanging_salt_lamp|salt_lamp)", glow("emissive_lamp", v=215, s=0.0, white=225, floor=90, mx=230)),
    (r"^block/(salt|salt_block)$", S("crystal_gem", facet=0.2, smooth=(120, 185), blue=120)),
    (r"^block/jar$", "glass"),
    (r"^block/label$", CLOTH),
    (r"^block/pestle", STONE),
    (r"^block/(silkworm_cocoon|egg_cluster)", CLOTH),
    (r"^block/galeberries_vine\w*_lit", glow("plant_cutout", v=210, s=0.0, white=215, floor=60, mx=160)),
    (r"^block/veilroot_gateway_frame", glow("plant_cutout", v=200, s=0.45, white=245, floor=60, mx=170)),
    (r"^block/veilwood_portal", glow("fluid_water", v=60, s=0.4, floor=50, mx=130)),
    (r"^block/(dreamshroom|pale_mushroom\w*)", FUNGUS),
    (r"^block/(infused_dirt|infused_farmland)", SOIL),
    (r"^block/", PLANT),
    (r"^item/(athame|kelpweave_blade|briar_sickle)", SWORD),
    (r"^item/(cinderhew|ladle|rootshaper\w*)", TOOL),
    (r"^item/(thornbow\w*)", IWOOD),
    (r"^item/(hex_focus|verdant_grimoire|\w*_node|\w*_idol|wyrd_feather|green_omen)", IGLOW),
    (r"^item/(bloomwrap|moonweave|silkweave)_|^item/(ghostveil|earplugs)", FABRIC),
    (r"^item/bogshade", ALEATHER),
    (r"^item/(moonward_ring|sage_pendant|seafoam_talisman)", JEWEL),
    (r"^item/(brew_of_\w+|rustic_bottle|bottle_of_warp_sap|bottled_moth\w*|tree_resin|fragrant_nectar)", DRINK),
    (r"^item/(celestial_crystal|nautilite|witchheart_cluster)", GEM),
    (r"^item/(salt|\w+_powder)$", DUST),
    (r"^item/(silk_fiber|silkworm|spiritroot_tether\w*|dreamcatcher)", FABRIC),
    (r"^item/(\w*candle_skull)", BONE_I),
    (r"^item/(salt_lamp)", glow("item_generic", v=220, s=0.0, white=235, floor=80, mx=210)),
    (r"^item/(small_cauldron|ritual_table)", IRON_I),
    (r"^item/(mortar_and_pestle)", IWOOD),
    (r"^item/(\w+_salve|\w+_sac|\w+_paste|mutavis|heartseed)$", WAXI),
    (r"^item/", FOOD),
]


# ------------------------------------------------------------------ astral sorcery

_ASTRAL = [
    (r"bucket_mask|_overlay(_\d)?$|enchantment_amulet_shine", SKIP),
    (r"^item/artifact(_shard)?$", SKIP),  # empty slot frame
    (r"^model/astrolabe", GOLD_M),
    (r"^block/(sooty_marble)", SOOTY),
    (r"^block/marble_", MARBLE),
    (r"^block/infused_wood_(planks)", PLANKS),
    (r"^block/infused_wood_column_inner", glow("wood_log", v=220, s=0.5, floor=40, mx=120)),
    (r"^block/infused_wood", FRAMED),
    (r"^block/(liquid_starlight)", glow("fluid_water", v=215, s=0.0, white=240, floor=80, mx=200)),
    (r"^block/(chalice_)", S("metal_gold", grain_color=0.04)),
    (r"^block/altar/altar_1", GILT_WOOD),
    (r"^block/(altar|attunement_altar|infuser/infuser$|lumen_alchemy_array|lumen_array|lumen_crystallizer|"
     r"lumen_filament|lightwell)", GILT_MARBLE),
    (r"^block/(celestial_crystal_cluster|starlight_focus_celestial)",
     glow("emissive_crystal", v=60, s=0.3, white=230, q=75, floor=50, mx=180)),
    (r"^block/starlight_focus_rock_crystal/\w+core", glow("emissive_crystal", v=1, s=0.0, floor=60, mx=150)),
    (r"^block/starlight_focus_rock", CRYSTAL),
    (r"^block/gem_crystal_cluster/\w*(core|crystal)",
     glow("emissive_crystal", v=170, s=0.3, white=240, floor=50, mx=160)),
    (r"^block/gem_crystal_cluster/", CRYSTAL),
    (r"^block/celestial_gateway/celestial_gateway_platform", GOLD_M),
    (r"^block/celestial_gateway/", glow(v=170, s=0.0, white=170, floor=80, mx=200)),
    (r"^block/(illuminator_core|illuminator_glass|stellar_filament)",
     glow("emissive_lamp", v=180, s=0.0, white=200, floor=90, mx=230)),
    (r"^block/structure_marker", glow("emissive_lamp", v=190, s=0.4, white=240, floor=80, mx=210)),
    (r"_glass$|^block/prism/prism_(side|top)|^block/lens/lens$", "glass"),
    (r"^block/(lens|prism|focus_relay)", GILT_WOOD),
    (r"^block/tree_beacon", WOODSHEET),
    (r"^block/aquamarine_shale", glow("ore_gem", v=190, s=0.5, floor=40, mx=110)),
    (r"^block/rock_crystal_ore", "ore_gem"),
    (r"^block/starmetal_ore", MO.ore(f0=E.IRON, emit=Em(v=110, s=0.6, floor=40, mx=110))),
    (r"^block/raw_starmetal", glow("metal_iron", v=200, s=0.4, floor=40, mx=100,
                                   over={"grain": "mineral", "facet": 0.3, "smooth": (110, 170)})),
    (r"^block/lumen_crystal$", CRYSTAL),
    (r"^block/(glimmer_amaranth|hyacinth|iris|orchid|protea|thistle)$", PLANT),
    # --- items
    (r"^item/(iridescent_)?crystal_(sword|axe|pickaxe|shovel)", GEMTOOL),
    (r"^item/(\w*wand|chisel|linking_tool)$", IGLOW),
    (r"^item/(raw_starmetal|starmetal_ingot)", ingot(E.IRON, emit=Em(v=200, s=0.4, floor=40, mx=100))),
    (r"^item/(astrolabe|sextant)", GOLD_I),
    (r"^item/(enchantment_amulet\w*)", JEWEL),
    (r"^item/(parchment|constellation_paper|knowledge_share\w*)", PAPER),
    (r"^item/(tome)$", ALEATHER),
    (r"^item/(glass_lens|stardew_flask)", DRINK),
    (r"^item/(\w+_powder|stardust)", glow("item_generic", v=220, s=0.4, floor=50, mx=140,
                                          over={"grain": "fine", "grain_normal": 0.5})),
    (r"^item/(shifting_star\w*|artifact|perk_\w+|akashic_singularity)",
     glow("item_gem", v=200, s=0.3, white=240, floor=50, mx=170)),
    (r"^item/", glow("item_gem", v=215, s=0.5, floor=40, mx=110)),
]


# ------------------------------------------------------------------ vampirism / werewolves

_VAMP = [
    (r"^block/invisible$|^item/empty_|^item/hunter_hat_1$", SKIP),
    (r"^item/oil_bottle_(overlay|screen)$", DRINK),
    # --- worn armor
    (r"^models/armor/blood_iron", AMETAL),
    (r"^models/armor/vampire_clothing_crown", trim_item("item_armor_metal")),
    (r"^models/armor/(vampire_cloak|vampire_clothing)", FABRIC),
    (r"^models/armor/\w+_overlay", trim_item("item_armor_metal")),
    (r"^models/armor/hunter_hat", FABRIC),
    (r"^models/armor/", ALEATHER),
    # --- blocks
    (r"^block/coffin", S("wood_planks", seams=False, merge=14)),
    (r"^block/(\w*blood_infused\w*iron_block)", S("metal_iron", smooth=(105, 165))),
    (r"^block/dark_steel", DARK),
    (r"^block/(blank_liquid_\w+)", FLUID),
    (r"^block/(\w*blood_(still|flow))", FLUID),
    (r"^block/castle_portal", glow("fluid_water", v=110, s=0.6, floor=50, mx=150)),
    (r"^block/candle$", WAX),
    (r"^block/candle_holder", DARK),
    (r"^block/(vampire_rack|hunter_table|weapon_table_hammer|blood_sieve(_filter)?$|blood_sieve_bottom|"
     r"grinder_base|altar_cleansing$)", WOODSHEET),
    (r"^block/blood_sieve_filter_active", WOODSHEET),
    (r"^block/blood_sieve_top", IRON_M),
    (r"^block/blood_table_top", POLISHED),
    (r"^block/altar_cleansing_book", LEATHER),
    (r"^block/altar_infusion_extra", CLOTH),
    (r"^block/grinder", MACHINE),
    (r"^block/(garlic_diffuser_inside\w*)", glow("emissive_lamp", v=200, s=0.0, white=230, floor=60, mx=160,
                                                 over=_NOREL)),
    (r"^block/fog_diffuser", glow("machine_metal", v=150, s=0.35, floor=60, mx=170)),
    (r"^block/garlic_diffuser", WOODSHEET),
    (r"^block/pedestal(_base|_bottom|_pillar|_top)?$", GILT_STONE),
    (r"^block/totem_core_active", glow("emissive_crystal", v=200, s=0.0, white=230, floor=80, mx=200)),
    (r"^block/totem_core$", CRYSTAL),
    (r"^block/vampire_beacon", glow("glass", v=100, s=0.6, floor=50, mx=130)),
    (r"^block/(\w*remains|mother)$", FLESH),
    (r"^block/(med_chair|tent)", CLOTH),
    (r"^block/throne", GILT_WOOD),
    (r"^block/glass", "glass"),
    (r"^block/vampire_orchid", glow("plant_cutout", v=200, s=0.4, floor=40, mx=110)),
    (r"^block/(cursed_grass_block\w*|cursed_grass_top)", "grass_top"),
    (r"^block/(cursed_earth\w*|cursed_grass_side\w*)", SOIL),
    (r"^block/(cursed_bark)", LOG),
    (r"^block/(garlic|cursed_\w*roots|cursed_hanging_roots|vampire_spruce_sapling)", PLANT),
    (r"^block/purple_stone", BRICK),
    (r"^block/dark_stone", STONE),
    # --- items: weapons
    (r"^item/(tech_)?crossbow(_double|_enhanced|_double_enhanced)*$", CROSSBOW),
    (r"^item/crossbow_part_\w*string", S("item_fabric", grain="fine")),
    (r"^item/(crossbow_part_arrow\w*|crossbow_arrow\w*)", IWOOD),
    (r"^item/(hunter_axe|heart_seeker|heart_striker)", CROSSBOW),
    (r"^item/pitchfork", CROSSBOW),
    (r"^item/crucifix_gold", GOLD_I),
    (r"^item/crucifix_iron", IRON_I),
    (r"^item/crucifix_wooden", IWOOD),
    (r"^item/arrow_clip", ALEATHER),
    # --- items: armor and clothing
    (r"^item/(armor_of_swiftness|hunter_coat)_", trim_item("item_armor_leather")),
    (r"^item/unused/vampire_armor", AMETAL),
    (r"^item/(vampire_clothing_crown|vampire_amulet|vampire_ring)", JEWEL),
    (r"^item/(vampire_cloak|vampire_clothing|vampire_obi|hunter_hat|umbrella|item_tent)", FABRIC),
    (r"^item/med_chair", ALEATHER),
    # --- items: blood, potions, materials
    (r"^item/(blood_bottle|pure_blood_\d|\w*holy_water|injection|oil_bottle|vampire_blood_bottle|oblivion_potion|"
     r"pure_salt_water|sunscreen)", DRINK),
    (r"^item/blood_infused", ingot(E.IRON)),
    (r"^item/(pure_salt|unused/vampire_ashes)$", DUST),
    (r"^item/(blood_eye|soul_orb_vampire|unused/gem_of_binding)", GEM),
    (r"^item/vampire_fang", BONE_I),
    (r"^item/(\w*human_heart|mother_core)$", "item_food"),
    (r"^item/(minion_name_tag|feeding_adapter|\w*upgrade\w*|hunter_minion_equipment|vampire_minion_binding)", GOLDTRIM),
    (r"^item/(\w*book|hunter_table_book|guidebook)$", ALEATHER),
    (r"^item/garlic_finder", IWOOD),
    (r"^item/(garlic\w*|purified_garlic|cure_apple|alchemical_fire)", FOOD),
]

_WERE = [
    (r"^models/armor/silver", S(AMETAL, f0=E.SILVER)),
    (r"^models/armor/", ALEATHER),
    (r"^block/(raw_silver_block)", S("metal_silver", grain="mineral", grain_normal=0.45, smooth=(105, 165))),
    (r"^block/silver_block", SILVER_M),
    (r"^block/deepslate_silver_ore", MO.ore(f0=E.SILVER, host="deepslate")),
    (r"^block/silver_ore", MO.ore(f0=E.SILVER)),
    (r"^block/wolfsbane_diffuser\w*inside", glow("emissive_lamp", v=150, s=0.5, floor=50, mx=140, over=_NOREL)),
    (r"^block/wolfsbane_diffuser_top", WOODSHEET),
    (r"^block/(daffodil|wolfsbane$|wolf_berry)", PLANT),
    (r"^item/silver_sword", S("item_sword_metal", f0=E.SILVER)),
    (r"^item/silver_(axe|pickaxe|shovel|hoe)", S("item_tool_metal", f0=E.SILVER)),
    (r"^item/silver_(helmet|chestplate|leggings|boots)", S("item_armor_metal", f0=E.SILVER)),
    (r"^item/(silver_ingot|silver_nugget|raw_silver)", SILVER_I),
    (r"^item/\w*pelt(_boots|_chestplate|_helmet|_leggings)?$", ALEATHER),
    (r"^item/(bone_necklace\w*|cracked_bone|werewolf_tooth)", BONE_I),
    (r"^item/(charm_bracelet\w*)", SILVER_I),
    (r"^item/(dream_catcher\w*)", FABRIC),
    (r"^item/liver", "item_food"),
    (r"^item/(\w*oil_bottle\w*|injection\w*)", DRINK),
    (r"^item/wolfsbane_finder", IWOOD),
    (r"^item/(werewolf_minion\w*|white_pelt_upgrade_smithing_template)", ROCK_I),
]

_VDELIGHT = [
    (r"^block/dark_stone_stove_\w+_on$", glow(v=190, s=0.6, floor=90, mx=230)),
    (r"^block/dark_stone", STONE),
    (r"^block/(\w*cabinet\w*|\w*wine_shelf|garlic_crate\w*|bar_stool_base)", FRAMED),
    (r"^block/\w+_bar_stool_seat", CLOTH),
    (r"^block/dark_tray\w*", DARK),
    (r"^block/spirit_lantern", glow("metal_gold", v=235, s=0.4, white=250, floor=90, mx=230)),
    (r"^block/black_mushroom", FUNGUS),
    (r"^block/(blood_wine_bottle|dandelion_beer_bottle)", "glass"),
    (r"^block/(\w*soil\w*|\w*farmland\w*)", SOIL),
    (r"^block/orchid_bag", CLOTH),
    (r"^block/weird_jelly", "slime_gel"),
    (r"^block/(vampire_orchid|wild_garlic)", PLANT),
    (r"^block/", FOOD_BLOCK),
    (r"^item/silver_knife", S("item_sword_metal", f0=E.SILVER)),
    (r"^item/metal_pipe", IRON_I),
    (r"^item/spirit_lantern", trim_item("item_ingot_metal", emit=Em(v=235, s=0.4, white=250, floor=90, mx=220))),
    (r"^item/(weathered_letter)", PAPER),
    (r"^item/.*(bottle|glass|_mug|_tea|syrup|cocktail)", DRINK),
    (r"^item/", FOOD),
]


# ------------------------------------------------------------------ the small ones

_FSPELL = [
    (r"^block/(\w*ember\w*)bars", DARK),
    (r"^block/cinderous_stove_\w+_on$", glow(v=170, s=0.6, floor=90, mx=230)),
    (r"^block/(cinderous_stove|\w*ember_(block|pillar)|chiseled_ember|polished_ember|glyphed_ember)", STONE),
    (r"^block/alchemist_pot", DARK),
    (r"^block/amethyst_beet_crop", S("crystal_gem", blue=190)),
    (r"^block/(\w*crate\w*|wisewood_cabinet\w*)", FRAMED),
    (r"^block/ice_egg", "ice_packed"),
    (r"^block/", FOOD_BLOCK),
    (r"^item/affinity_ring|^item/foodgeist_ring", JEWEL),
    (r"^item/(\w*knife|twilight_blade|iris_fork)", SWORD),
    (r"^item/cherry_spoon", TOOL),
    (r"^item/gluttony_chef_", FABRIC),
    (r"^item/(glutton_rune|upgrade_orb_gluttony)", IGLOW),
    (r"^item/(gospel|scroll_gluttony|\w*_book_book|lasagnowledge_book|tiramisu_book)", PAPER),
    (r"^item/decrepit_scrap", IRON_I),
    (r"^item/.*(beer|wine|juice|milk|cocoa|milkshake|nectar|tequila|sauce|seasoning)", DRINK),
    (r"^item/", FOOD),
]

_DARKER = [
    (r"^models/armor/|^item/armor/", glow("item_armor_metal", v=190, s=0.6, floor=50, mx=150)),
    (r"^item/warden_mage_", glow("item_armor_metal", v=190, s=0.6, floor=50, mx=150)),
    (r"^item/warden_stick", IWOOD),
    (r"^item/", IGLOW),
]

_BMADDON = [
    (r"^block/blood_altar_assembler_lights", LAYER),
    (r"^block/", glow("machine_metal", v=170, s=0.65, floor=60, mx=180)),
    (r"^item/blood_altar_pattern", glow("item_gem", v=190, s=0.5, floor=40, mx=130)),
    (r"^item/", S("item_magic_glow", f0=E.IRON, metal_mask="neutral", emit=Em(v=190, s=0.45, floor=50, mx=150))),
]

_L2 = [(r"^item/", CROSSBOW)]
_PANDORA = [(r"^item/", GOLD_I)]
_MOWZIE = [(r"^item/", glow("item_gem", v=200, s=0.5, white=250, floor=40, mx=130))]
_TOME = [(r"^item/", ALEATHER)]
_XBOW = [(r"^item/", CROSSBOW)]
_OBSERVER = [(r"^block/air_preview", SKIP)]

_RELARS = [
    (r"^item/model/(\w*_gem|quantum_bubble\w*)$", glow("item_gem", v=190, s=0.4, floor=50, mx=150)),
    (r"^item/model/(architects_staff\w*|staff_of\w*)", IGLOW),
    (r"^item/model/(flaming_bracer\w*)", trim_item("item_ingot_metal")),
    (r"^item/model/horn", BONE_I),
    (r"^item/model/(archmage_glove\w*|wing_of\w*)", ALEATHER),
    (r"^item/model/", FABRIC),
    (r"^item/(architects_staff|staff_of\w*)", IGLOW),
    (r"^item/(cloak_of_concealment|illusionists_mantle|spiked_cloak)", FABRIC),
    (r"^item/(archmage_glove)", ALEATHER),
    (r"^item/(\w*ring\w*|\w*bracer|emblem_of\w+)", JEWEL),
    (r"^item/horn", BONE_I),
    (r"^item/(wing_of\w*|whirling_broom)", IWOOD),
    (r"^item/(whirlisprig_petals)", FOOD),
    (r"^item/", IGLOW),
]

_RELIRON = [
    (r"^item/model/sinner_crown_gem\w*", glow("item_gem", v=150, s=0.5, floor=40, mx=130)),
    (r"^item/model/(sinner_crown\w*|hat_of_omniscience_gold\w*)", GOLDTRIM),
    (r"^item/model/slicer", SWORD),
    (r"^item/model/", FABRIC),
    (r"^item/(cloak_of\w+|hat_of_omniscience|pulsar_mantle)", FABRIC),
    (r"^item/(ring_of_\w+|sinner_crown|galaxy_devourer_diadem|lunar_sextant)", JEWEL),
    (r"^item/(sealed_\w+|shadow_claws|slicer)", SWORD),
    (r"^item/(ender_bow)", IWOOD),
    (r"^item/(dragon_blood_vial|flask_of_the_red_mist)", DRINK),
    (r"^item/(living_flesh|bloody_voodoo_doll|cardiac_trap|mask_of_hunger)$", "item_food"),
    (r"^item/", IGLOW),
]

_RELART = [(r"^item/", DUST)]

# Neo Vitae folders the older module never saw (it covered block/ and item/ only).
_NEOVITAE_NEW = [
    (r"^models/alchemyarrays/", ARRAY),
    (r"^models/armor/sentient", S("item_armor_metal", f0=E.SILVER, emit=NM._SENTIENT)),
    (r"^models/copper_trim", COPPER_M),
    (r"^models/defaultcrystal", S("emissive_crystal", emit=NM.E(v=150, s=0.20, q=45, floor=45, mx=170))),
    (r"^models/alchemytable", WOODSHEET),
    (r"^models/incensealtar", GILT_WOOD),
    (r"^models/model\w*routingnode", NM.S("machine_tech_glow", emit=NM.E(v=160, s=0.45, floor=70, mx=190))),
    (r"^models/pillar_", STONE),
]


def _compile(rules):
    return [(re.compile(p), spec) for p, spec in rules]


_OWN = {ns: _compile(rules) for ns, rules in {
    "goety": _GOETY, "goetydelight": _GDELIGHT, "goety_cataclysm": _GCATA, "goetyiron": _GIRON,
    "hexerei": _HEXEREI, "hexalia": _HEXALIA, "astralsorcery": _ASTRAL, "observerlib": _OBSERVER,
    "vampirism": _VAMP, "werewolves": _WERE, "vampiresdelight": _VDELIGHT, "farmers_spell": _FSPELL,
    "bmaddon": _BMADDON, "darkermagic": _DARKER, "l2magic": _L2, "pandora": _PANDORA,
    "reliquified_ars_nouveau": _RELARS, "reliquified_irons_spells_and_spellbooks": _RELIRON,
    "reliquified_artifacts": _RELART, "mowzies_cataclysm": _MOWZIE, "eccentrictome": _TOME,
    "better_crossbows": _XBOW, "neovitae": _NEOVITAE_NEW,
}.items()}
_SHARED_RE = _compile(_SHARED)
_LAYERS_RE = _compile(_LAYERS)

# A namespace's bare "^item/" / "^block/" rule applies only after the shared materials.
_CATCH_ALL = {r"^item/", r"^block/"}


def match(namespace, rel_path, kind="block"):
    """(spec, source): source is "rule", "shared", "older" or "default"."""
    stem = rel_path.rsplit(".", 1)[0]
    for pattern, spec in _LAYERS_RE:
        if pattern.search(stem):
            return spec, "rule"
    catch_all = None
    for pattern, spec in _OWN.get(namespace, ()):
        if pattern.search(stem):
            if pattern.pattern in _CATCH_ALL:
                catch_all = spec
                break
            if spec is None:
                return _cooking_pot(stem), "rule"
            return spec, "rule"
    if namespace in ("occultism", "malum", "irons_spellbooks"):
        if stem == "block/debug_block" or stem == "item/debug_wand" or stem == "block/air":
            return SKIP, "rule"
        if namespace == "irons_spellbooks" and stem.startswith("models/armor/"):
            if re.search(MO._IRONS_CLOTH_ARMOR + r"|_cape$|bone_crown", stem):
                return (BONE_I if "bone_crown" in stem else FABRIC), "rule"
            return trim_item("item_armor_metal"), "rule"
        matched, spec = MO.match(namespace, rel_path)
        if matched and spec is not None:
            return (SKIP if spec is MO.SKIP else spec), "older"
        if namespace == "malum" and stem.endswith("_overlay"):
            return LAYER, "rule"
    if namespace == "neovitae":
        spec, source = NM.match(namespace, rel_path, kind)
        return (SKIP if spec is NM.SKIP else spec), ("older" if source == "rule" else "default")
    for pattern, spec in _SHARED_RE:
        if pattern.search(stem):
            return spec, "shared"
    if catch_all is not None:
        return catch_all, "rule"
    return E.classify_default(namespace, rel_path, kind), "default"


# Fully transparent files: nothing to see.
_EMPTY = re.compile(r"^vampirism:item/armor_of_swiftness_(feet_\w+|head_normal|legs_(enhanced|normal))_overlay\.|"
                    r"^hexerei:models/armor/(druid|orc)_armor_layer2\.|^goety:block/haunted_glass/haunted_glass_news\.|"
                    r"^astralsorcery:item/stardew_overlay_0\.")


def classify(namespace, rel_path, kind):
    if namespace not in NAMESPACES:
        return None
    spec, _ = match(namespace, rel_path, kind)
    if spec is SKIP or _EMPTY.search(f"{namespace}:{rel_path}"):
        return None
    # The engine drops anything named "overlay" unless forced; here they are visible layers
    # (armor trim, fluid faces), and at 16 px they would not match their 64 px base.
    if "overlay" in rel_path.rsplit("/", 1)[-1]:
        spec = dict(spec) if isinstance(spec, dict) else {"preset": spec}
        spec["force"] = True
    return dict(spec) if isinstance(spec, dict) else spec


# ------------------------------------------------------------------ engine shim

def _source_scale(rgba):
    """Largest k for which the image is exact k x k pixel art upscaled (lossless to undo)."""
    h, w = rgba.shape[:2]
    for k in (32, 30, 16, 8):
        if w % k or h % k or min(w, h) // k < 16:
            continue
        small = rgba[::k, ::k]
        if (small.repeat(k, axis=0).repeat(k, axis=1) == rgba).all():
            return k
    return 1


if not getattr(E, "_magic_new_shim", False):
    _engine_process_texture = E.process_texture

    def _process_texture(rgba, namespace, rel_path, kind, spec=None, target_res=None, meta=None):
        if namespace in NAMESPACES:
            if min(rgba.shape[:2]) >= 128 and not meta:
                k = _source_scale(rgba)
                if k > 1:
                    rgba = rgba[::k, ::k].copy()
            # Connected-texture sheets: give every 16 px tile the same 64 px as the lone block
            # and keep the relief low, so the tile borders do not show as ridges.
            if re.search(r"_connected\d?(_\w+)?\.png$", rel_path) and rgba.shape[1] > 16:
                over = dict(spec) if isinstance(spec, dict) else {"preset": spec}
                over.update(target_res=min(rgba.shape[1] * 4, E.MAX_ATLAS_DIM), bevel=0.28, crevice=0.07,
                            level=0.10, corner=0.12)
                spec = over
        return _engine_process_texture(rgba, namespace, rel_path, kind, spec, target_res, meta)

    E.process_texture = _process_texture
    E._magic_new_shim = True


# ------------------------------------------------------------------ runner

def run(output_dir=os.path.expanduser("~/.cache/vyx-pixlli/staging/magic_new"), max_workers=3,
        contact_sheet_path=os.path.expanduser("~/.cache/vyx-pixlli/try_magic_new/sheet_magic_new.png")):
    return E.process_domain("magic_new", NAMESPACES, output_dir, classifier=classify, max_workers=max_workers,
                            contact_sheet_path=contact_sheet_path, contact_sheet_rows=40)


if __name__ == "__main__":
    sys.exit(1 if run()["errors"] else 0)
