#!/usr/bin/env python3
"""Generate pixel-art boss bar overlays (with baked Minecraft bitmap-font names),
Enhanced Boss Bars JSON definitions, lang entries, and a 3x split-background
contact sheet for Vyx-Craft.

Run with:
  uv run --with pillow python3 scripts/bossbars/generate_bossbars.py
"""

import argparse
import io
import json
import os
import random
import shutil
import zlib
import sys
import zipfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ModuleNotFoundError:
    uv_bin = shutil.which("uv")
    if uv_bin and not os.environ.get("VYX_BOSSBARS_REEXEC"):
        os.environ["VYX_BOSSBARS_REEXEC"] = "1"
        os.execv(uv_bin, [uv_bin, "run", "--with", "pillow", "python3", *sys.argv])
    raise

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from palettes import THEME_PALETTES, ASCENDANT_PALETTES, SURGE_PALETTES
from sprites import FINIALS, EMBLEMS, PENDANTS

TEX_OUT_DIR = REPO_ROOT / "kubejs" / "assets" / "vyx" / "textures" / "gui" / "bossbar"
JSON_OUT_DIR = REPO_ROOT / "kubejs" / "assets" / "enhanced_boss_bars" / "enhanced_boss_bars" / "vyx"
LANG_OUT_PATH = REPO_ROOT / "kubejs" / "assets" / "vyx_bossbars" / "lang" / "en_us.json"


def find_default_mc_jar() -> Path:
    env_jar = os.environ.get("VYX_MC_JAR")
    if env_jar and Path(env_jar).exists():
        return Path(env_jar)
    home = Path.home()
    candidates = [
        home / ".cache" / "vyx-testserver" / "client" / "mc" / "versions" / "1.21.1" / "1.21.1.jar",
        home / ".local" / "share" / "PrismLauncher" / "libraries" / "com" / "mojang" / "minecraft" / "1.21.1" / "minecraft-1.21.1-client.jar",
    ]
    for p in candidates:
        if p.exists():
            return p
    win_prism = Path("/mnt/c/Users")
    if win_prism.exists():
        for hit in win_prism.glob("*/AppData/Roaming/PrismLauncher/libraries/com/mojang/minecraft/1.21.1/minecraft-1.21.1-client.jar"):
            return hit
    return candidates[0]


DEFAULT_SHEET_OUT = Path.home() / ".cache" / "vyx-testserver" / "bossbars-sheet.png"

FRAME_W = 224
FRAME_H = 29
BAR_W = 182
BAR_H = 5
FRAME_BAR_X0 = (FRAME_W - BAR_W) // 2  # 21
FRAME_BAR_Y0 = 14                      # rows 14..18 inclusive

# Theme frame configuration: (finial, emblem, pendant, rail_style, default_bar_color)
THEMES = {
    "bone":      ("horn_blade",    "bone",      "fangs",   "ribbed",        "white"),
    "thorn":     ("vine_thorn",    "thorn",     "fangs",   "vine",          "green"),
    "ice":       ("crystal_spear", "ice",       "diamond", "crystalline",   "blue"),
    "magma":     ("horn_blade",    "magma",     "fangs",   "cracked_magma", "fire"),
    "sculk":     ("tentacle_claw", "sculk",     "diamond", "crystalline",   "blue"),
    "void":      ("crystal_spear", "void",      "diamond", "crystalline",   "purple"),
    "holy_gold": ("wing_crest",    "holy_gold", "crest",   "riveted",       "yellow"),
    "blood":     ("gothic_fang",   "blood",     "fangs",   "runic",         "red"),
    "storm":     ("crystal_spear", "storm",     "crest",   "runic",         "blue"),
    "machine":   ("gear_piston",   "machine",   "crest",   "riveted",       "yellow"),
    "ocean":     ("tentacle_claw", "ocean",     "diamond", "runic",         "blue"),
    "sand":      ("wing_crest",    "sand",      "crest",   "runic",         "yellow"),
    "pumpkin":   ("vine_thorn",    "pumpkin",   "fangs",   "vine",          "yellow"),
    "cosmic":    ("astral_ring",   "cosmic",    "crest",   "runic",         "purple"),
    "eldritch":  ("tentacle_claw", "eldritch",  "fangs",   "runic",         "purple"),
}

# 15 Ascendant bosses: (lang_name, finial, pendant, rail_style, p1_bar_color, p2_bar_color)
ASCENDANTS = {
    "rotking":              ("Morgrath, the Rotking",             "horn_blade",    "fangs",   "ribbed",        "green",  "yellow"),
    "hollow_choir":         ("The Hollow Choir",                  "gothic_fang",   "crest",   "runic",         "white",  "blue"),
    "void_herald":          ("Vesper, Herald of the Void",        "astral_ring",   "diamond", "crystalline",   "purple", "pink"),
    "cinderlord":           ("Cinderlord Azhgar",                 "horn_blade",    "fangs",   "cracked_magma", "red",    "fire"),
    "mars_broodmother":     ("Ares Prime, the Red Brood",         "gothic_fang",   "fangs",   "ribbed",        "red",    "fire"),
    "venus_matriarch":      ("Ishtar, Matriarch of Sulphur",      "tentacle_claw", "diamond", "cracked_magma", "yellow", "green"),
    "mercury_courier":      ("Hermaion, the Ashen Courier",       "wing_crest",    "crest",   "riveted",       "white",  "yellow"),
    "jupiter_storm":        ("Jove, the Unending Storm",          "crystal_spear", "crest",   "cracked_magma", "yellow", "blue"),
    "outer_warden":         ("Yth'agul, Warden Between",          "astral_ring",   "diamond", "crystalline",   "blue",   "purple"),
    "sanguine_sovereign":   ("Haemarch, the Sanguine Sovereign",  "gothic_fang",   "crest",   "runic",         "red",    "cherry"),
    "fallen_constellation": ("Astraea, the Fallen Constellation", "astral_ring",   "diamond", "runic",         "blue",   "yellow"),
    "tempest_wyrm":         ("Zephyrion, the Tempest Wyrm",       "wing_crest",    "fangs",   "runic",         "blue",   "white"),
    "briar_king":           ("Oberyx, the Briar King",            "vine_thorn",    "fangs",   "vine",          "green",  "red"),
    "drowned_regent":       ("Thalassor, the Drowned Regent",     "tentacle_claw", "diamond", "crystalline",   "blue",   "green"),
    "convergence":          ("VYX, the Convergence",              "astral_ring",   "crest",   "runic",         "purple", "fire"),
}

# 11 World Surge & Blood Moon event bars: (display_name, finial, pendant, rail_style, bar_color)
SURGES = {
    "blood_moon":       ("Blood Moon",       "gothic_fang",   "fangs",   "runic",         "red"),
    "colony_festival":  ("Colony Festival",  "wing_crest",    "crest",   "riveted",       "yellow"),
    "infernal_tide":    ("Infernal Tide",    "horn_blade",    "fangs",   "cracked_magma", "fire"),
    "fae_hunt":         ("Fae Hunt",         "vine_thorn",    "fangs",   "vine",          "green"),
    "gale_front":       ("Gale Front",       "wing_crest",    "crest",   "runic",         "white"),
    "rotfall":          ("Rotfall",          "vine_thorn",    "fangs",   "vine",          "green"),
    "starfall":         ("Starfall",         "astral_ring",   "diamond", "crystalline",   "blue"),
    "twilight_eclipse": ("Twilight Eclipse", "astral_ring",   "diamond", "runic",         "purple"),
    "echo_storm":       ("Echo Storm",       "tentacle_claw", "diamond", "crystalline",   "blue"),
    "void_rift":        ("Void Rift",        "crystal_spear", "diamond", "crystalline",   "purple"),
    "solar_flare":      ("Solar Flare",      "wing_crest",    "crest",   "cracked_magma", "fire"),
}

# Mapping of every registry boss needing an EBB definition.
# Display names are extracted verbatim from each mod JAR's assets/<ns>/lang/en_us.json
# (with formatting codes like §a stripped and %s resolved for Cruncher).
# Tuple: (json_stem, key, key_type, mod_id, theme, bar_color, display_name)
BOSS_DEFINITIONS = [
    # ---- Native bosses without EBB & without own renderer (12 entries) ----
    ("graveyard_lich",            "entity.graveyard.lich",                      "translation", "graveyard",       "bone",      "white",  "Corrupted Champion"),
    ("lord_pumpkinhead",          "entity.born_in_chaos_v1.lord_pumpkinhead",   "translation", "born_in_chaos_v1","pumpkin",   "green",  "Lord Pumpkinhead"),
    ("eots_controller",           "Eye of the Storm",                           "contains",    "deep_aether",     "storm",     "blue",   "Eye of the Storm"),
    ("invoker",                   "entity.illagerinvasion.invoker",             "translation", "illagerinvasion", "holy_gold", "yellow", "Invoker"),
    ("wilden_boss",               "entity.ars_nouveau.wilden_boss",             "translation", "ars_nouveau",     "thorn",     "purple", "Wilden Chimera"),
    ("cruncher",                  "bar.species.cruncher",                       "translation", "species",         "machine",   "blue",   "Cruncher's Appetite"),
    ("daemonium_doloris",         "entity.neovitae.daemonium_doloris",          "translation", "neovitae",        "blood",     "red",    "Daemonium Doloris"),
    ("daemonium_doloris_foreman", "entity.neovitae.daemonium_doloris.foreman",  "translation", "neovitae",        "blood",     "red",    "The Foreman"),
    ("stalker",                   "entity.deeperdarker.stalker",                "translation", "deeperdarker",    "sculk",     "blue",   "Stalker"),
    ("eldritch_warden",           "entity.thaumaturge.eldritch_warden",         "translation", "thaumaturge",     "eldritch",  "purple", "Eldritch Warden"),
    ("eldritch_hierophant",       "entity.thaumaturge.eldritch_hierophant",     "translation", "thaumaturge",     "eldritch",  "purple", "The Eldritch Hierophant"),
    ("cheese_boss",               "event.stellaris.cheeseboss",                 "translation", "stellaris",       "cosmic",    "yellow", "Cheese Boss"),

    # ---- Non-native bosses (ServerBossEvent created by vyx_boss_bars.js, 45 entries) ----
    ("automaton",                 "entity.mobs_of_mythology.automaton",         "translation", "mobs_of_mythology",     "machine",   "yellow", "Automaton"),
    ("pirate_captain",            "entity.block_factorys_bosses.pirate_captain","translation", "block_factorys_bosses", "blood",     "red",    "Pirate Captain"),
    ("skeletosaurus",             "entity.legendary_monsters.skeletosaurus",    "translation", "legendary_monsters",    "bone",      "white",  "Skeletosaurus"),
    ("dune_sentinel",             "entity.legendary_monsters.dune_sentinel",    "translation", "legendary_monsters",    "sand",      "yellow", "Dune Sentinel"),
    ("mutant_zombie",             "entity.mutantmonsters.mutant_zombie",        "translation", "mutantmonsters",        "thorn",     "green",  "Mutant Zombie"),
    ("mutant_creeper",            "entity.mutantmonsters.mutant_creeper",       "translation", "mutantmonsters",        "storm",     "green",  "Mutant Creeper"),
    ("mutant_skeleton",           "entity.mutantmonsters.mutant_skeleton",      "translation", "mutantmonsters",        "bone",      "white",  "Mutant Skeleton"),
    ("basilisk",                  "entity.mobs_of_mythology.basilisk",          "translation", "mobs_of_mythology",     "thorn",     "green",  "Basilisk"),
    ("sir_pumpkinhead",           "entity.born_in_chaos_v1.sir_pumpkinhead",    "translation", "born_in_chaos_v1",      "pumpkin",   "yellow", "Sir Pumpkinhead"),
    ("missioner",                 "entity.born_in_chaos_v1.missioner",          "translation", "born_in_chaos_v1",      "pumpkin",   "purple", "Missionary"),
    ("mother_spider",             "entity.born_in_chaos_v1.mother_spider",      "translation", "born_in_chaos_v1",      "blood",     "red",    "Spiders Mother"),
    ("cultist_leader",            "entity.thaumaturge.cultist_leader",          "translation", "thaumaturge",           "blood",     "red",    "Cultist Praetor"),
    ("cyclops",                   "entity.iceandfire.cyclops",                  "translation", "iceandfire",            "sand",      "yellow", "Cyclops"),
    ("gorgon",                    "entity.iceandfire.gorgon",                   "translation", "iceandfire",            "thorn",     "green",  "Gorgon"),
    ("maze_mother",               "entity.aquamirae.maze_mother",               "translation", "aquamirae",             "ocean",     "blue",   "Maze Mother"),
    ("krampus",                   "entity.born_in_chaos_v1.krampus",            "translation", "born_in_chaos_v1",      "blood",     "red",    "Krampus"),
    ("frostbitten_golem",         "entity.legendary_monsters.frostbitten_golem","translation", "legendary_monsters",    "ice",       "blue",   "Frostbitten Golem"),
    ("overgrown_colossus",        "entity.legendary_monsters.overgrown_colossus","translation","legendary_monsters",    "thorn",     "green",  "Overgrown Colossus"),
    ("ancient_guardian",          "entity.legendary_monsters.ancient_guardian", "translation", "legendary_monsters",    "ocean",     "blue",   "Ancient Guardian"),
    ("warped_fungussus",          "entity.legendary_monsters.warped_fungussus", "translation", "legendary_monsters",    "void",      "blue",   "Warped Fungussus"),
    ("mutant_enderman",           "entity.mutantmonsters.mutant_enderman",      "translation", "mutantmonsters",        "void",      "purple", "Mutant Enderman"),
    ("wildfire",                  "entity.friendsandfoes.wildfire",             "translation", "friendsandfoes",        "magma",     "fire",   "Wildfire"),
    ("karkinos",                  "entity.hybrid_aquatic.karkinos",             "translation", "hybrid_aquatic",        "ocean",     "blue",   "Karkinos"),
    ("shell_beast",               "entity.hybrid_aquatic.shell_beast",          "translation", "hybrid_aquatic",        "eldritch",  "red",    "Shell Beast"),
    ("iaf_hydra",                 "entity.iceandfire.hydra",                    "translation", "iceandfire",            "thorn",     "green",  "Hydra"),
    ("amethyst_crab",             "entity.cataclysm.amethyst_crab",             "translation", "cataclysm",             "void",      "purple", "Amethyst Crab"),
    ("kobolediator",              "entity.cataclysm.kobolediator",              "translation", "cataclysm",             "sand",      "yellow", "Kobolediator"),
    ("wadjet",                    "entity.cataclysm.wadjet",                    "translation", "cataclysm",             "sand",      "yellow", "Wadjet"),
    ("coralssus",                 "entity.cataclysm.coralssus",                 "translation", "cataclysm",             "ocean",     "pink",   "Coralssus"),
    ("clawdian",                  "entity.cataclysm.clawdian",                  "translation", "cataclysm",             "ocean",     "blue",   "Clawdian"),
    ("aptrgangr",                 "entity.cataclysm.aptrgangr",                 "translation", "cataclysm",             "ice",       "blue",   "Aptrgangr"),
    ("taintacle_giant",           "entity.thaumaturge.taintacle_giant",         "translation", "thaumaturge",           "eldritch",  "purple", "Giant Taintacle"),
    ("cultist_portal_greater",    "entity.thaumaturge.cultist_portal_greater",  "translation", "thaumaturge",           "blood",     "red",    "Greater Crimson Portal"),
    ("forgotten_guardian",        "entity.undergarden.forgotten_guardian",      "translation", "undergarden",           "thorn",     "green",  "Forgotten Guardian"),
    ("permafrost",                "entity.eternal_starlight.permafrost",        "translation", "eternal_starlight",     "ice",       "blue",   "Permafrost"),
    ("withered_abomination",      "entity.legendary_monsters.withered_abomination","translation","legendary_monsters",  "eldritch",  "purple", "Withered Abomination"),
    ("lava_eater",                "entity.legendary_monsters.lava_eater",       "translation", "legendary_monsters",    "magma",     "fire",   "Lava Eater"),
    ("shulker_mimic",             "entity.legendary_monsters.shulker_mimic",    "translation", "legendary_monsters",    "void",      "pink",   "Shulker Mimic"),
    ("fire_dragon",               "entity.iceandfire.fire_dragon",              "translation", "iceandfire",            "magma",     "fire",   "Fire Dragon"),
    ("ice_dragon",                "entity.iceandfire.ice_dragon",               "translation", "iceandfire",            "ice",       "blue",   "Ice Dragon"),
    ("lightning_dragon",          "entity.iceandfire.lightning_dragon",         "translation", "iceandfire",            "storm",     "purple", "Lightning Dragon"),
    ("marid_unbound",             "entity.occultism.marid_unbound",             "translation", "occultism",             "ocean",     "blue",   "Unbound Marid"),
    ("the_prowler",               "entity.cataclysm.the_prowler",               "translation", "cataclysm",             "blood",     "red",    "The Prowler"),
    ("ender_golem",               "entity.cataclysm.ender_golem",               "translation", "cataclysm",             "void",      "purple", "Ender Golem"),
    ("endersent",                 "entity.legendary_monsters.endersent",        "translation", "legendary_monsters",    "void",      "purple", "Chorusent"),
    ("eldritch_golem",            "entity.thaumaturge.eldritch_golem",          "translation", "thaumaturge",           "eldritch",  "purple", "Eldritch Golem"),
    ("possessed_warden",          "entity.occultism.possessed_warden",          "translation", "occultism",             "sculk",     "blue",   "Possessed Warden"),
    ("vampire_baron",             "entity.vampirism.vampire_baron",             "translation", "vampirism",             "blood",     "red",    "Vampire Baron"),
    ("alpha_werewolf",            "entity.werewolves.alpha_werewolf",           "translation", "werewolves",            "bone",      "white",  "Alpha Werewolf"),
    ("ad_astra_moon_boss",        "Super Lunarian",                             "contains",    "ad_astra_more_structures", "cosmic", "white",  "Super Lunarian"),
    ("ad_astra_mars_boss",        "Super Raptor",                               "contains",    "ad_astra_more_structures", "magma",  "red",    "Super Raptor"),
    ("ad_astra_mercury_boss",     "Super Mogler",                               "contains",    "ad_astra_more_structures", "magma",  "fire",   "Super Mogler"),
    ("ad_astra_venus_boss",       "Super Evoker",                               "contains",    "ad_astra_more_structures", "eldritch","purple","Super Evoker"),
    ("ad_astra_glacio_boss",      "Super Golem",                                "contains",    "ad_astra_more_structures", "ice",    "blue",   "Super Golem"),

    # ---- Warden (non-native Vyx bar fix) ----
    ("warden",                    "entity.minecraft.warden",                    "translation", "minecraft",              "sculk",     "blue",   "Warden"),

    # ---- Missing native bosses: Twilight Forest (3 entries) ----
    ("twilight_lich",             "entity.twilightforest.lich",                 "translation", "twilightforest",         "bone",      "yellow", "Twilight Lich"),
    ("twilight_minoshroom",       "entity.twilightforest.minoshroom",           "translation", "twilightforest",         "thorn",     "red",    "Minoshroom"),
    ("twilight_knight_phantom",   "entity.twilightforest.knight_phantom",       "translation", "twilightforest",         "holy_gold", "white",  "Knight Phantom"),

    # ---- Missing native bosses: Mowzie / Iron's / Dark Doppelganger / Draconic (5 entries) ----
    ("mowzie_sculptor",           "entity.mowziesmobs.sculptor",                "translation", "mowziesmobs",            "sand",      "yellow", "Tongbi, the Sculptor"),
    ("irons_dead_king",           "entity.irons_spellbooks.dead_king",          "translation", "irons_spellbooks",       "bone",      "purple", "The Dead King"),
    ("irons_fire_boss",           "entity.irons_spellbooks.fire_boss",          "translation", "irons_spellbooks",       "magma",     "fire",   "Echo of Tyros, First Flamebearer"),
    ("dark_doppelganger",         "Dark Doppelganger",                          "contains",    "darkdoppelganger",       "void",      "purple", "Dark Doppelganger"),
    ("draconic_guardian",         "entity.draconicevolution.draconic_guardian", "translation", "draconicevolution",      "cosmic",    "fire",   "Chaos Guardian"),

    # ---- Missing native bosses: DivineRPG (23 entries) ----
    ("divinerpg_ancient_entity",  "entity.divinerpg.ancient_entity",            "translation", "divinerpg",              "sand",      "yellow", "Ancient Entity"),
    ("divinerpg_kitra",           "entity.divinerpg.kitra",                     "translation", "divinerpg",              "ice",       "blue",   "Kitra"),
    ("divinerpg_the_watcher",     "entity.divinerpg.the_watcher",               "translation", "divinerpg",              "magma",     "red",    "The Watcher"),
    ("divinerpg_king_of_scorchers","entity.divinerpg.king_of_scorchers",        "translation", "divinerpg",              "magma",     "fire",   "King of Scorchers"),
    ("divinerpg_sunstorm",        "entity.divinerpg.sunstorm",                  "translation", "divinerpg",              "holy_gold", "yellow", "Sunstorm"),
    ("divinerpg_termasect",       "entity.divinerpg.termasect",                 "translation", "divinerpg",              "sand",      "yellow", "Termasect"),
    ("divinerpg_parasecta",       "entity.divinerpg.parasecta",                 "translation", "divinerpg",              "eldritch",  "purple", "Parasecta"),
    ("divinerpg_dramix",          "entity.divinerpg.dramix",                    "translation", "divinerpg",              "eldritch",  "purple", "Dramix"),
    ("divinerpg_ayeraco",         "entity.divinerpg.ayeraco",                   "translation", "divinerpg",              "cosmic",    "purple", "Ayeraco"),
    ("divinerpg_eternal_archer",  "entity.divinerpg.eternal_archer",            "translation", "divinerpg",              "holy_gold", "yellow", "Eternal Archer"),
    ("divinerpg_experienced_cori","entity.divinerpg.experienced_cori",          "translation", "divinerpg",              "cosmic",    "blue",   "Experienced Cori"),
    ("divinerpg_reyvor",          "entity.divinerpg.reyvor",                    "translation", "divinerpg",              "thorn",     "green",  "Reyvor"),
    ("divinerpg_densos",          "entity.divinerpg.densos",                    "translation", "divinerpg",              "holy_gold", "yellow", "Densos"),
    ("divinerpg_soul_fiend",      "entity.divinerpg.soul_fiend",                "translation", "divinerpg",              "void",      "purple", "Soul Fiend"),
    ("divinerpg_karot",           "entity.divinerpg.karot",                     "translation", "divinerpg",              "holy_gold", "white",  "Karot"),
    ("divinerpg_vamacheron",      "entity.divinerpg.vamacheron",                "translation", "divinerpg",              "blood",     "red",    "Vamacheron"),
    ("divinerpg_twilight_demon",  "entity.divinerpg.twilight_demon",            "translation", "divinerpg",              "void",      "purple", "Twilight Demon"),
    ("divinerpg_hive_queen",      "entity.divinerpg.hive_queen",                "translation", "divinerpg",              "thorn",     "green",  "Hive Queen"),
    ("divinerpg_quadro",          "entity.divinerpg.quadro",                    "translation", "divinerpg",              "eldritch",  "pink",   "Quadro"),
    ("divinerpg_karos",           "entity.divinerpg.karos",                     "translation", "divinerpg",              "eldritch",  "purple", "Karos"),
    ("divinerpg_raglok",          "entity.divinerpg.raglok",                    "translation", "divinerpg",              "eldritch",  "red",    "Raglok"),
    ("divinerpg_wreck",           "entity.divinerpg.wreck",                     "translation", "divinerpg",              "void",      "purple", "Wreck"),
    ("divinerpg_lady_luna",       "entity.divinerpg.lady_luna",                 "translation", "divinerpg",              "cosmic",    "pink",   "Lady Luna"),

    # ---- Missing native bosses: Goety (14 entries) ----
    ("goety_brood_mother",        "entity.goety.brood_mother",                  "translation", "goety",                  "thorn",     "green",  "Brood Mother"),
    ("goety_crone",               "entity.goety.crone",                         "translation", "goety",                  "eldritch",  "purple", "Crone"),
    ("goety_vizier",              "entity.goety.vizier",                        "translation", "goety",                  "blood",     "red",    "Vizier"),
    ("goety_heresiarch",          "entity.goety.heresiarch",                    "translation", "goety",                  "eldritch",  "purple", "Heresiarch"),
    ("goety_skull_lord",          "entity.goety.skull_lord",                    "translation", "goety",                  "bone",      "white",  "Skull Lord"),
    ("goety_minister",            "entity.goety.minister",                      "translation", "goety",                  "blood",     "red",    "Minister"),
    ("goety_hurricane",           "entity.goety.hurricane",                     "translation", "goety",                  "storm",     "blue",   "Hurricane"),
    ("goety_wight",               "entity.goety.wight",                         "translation", "goety",                  "bone",      "blue",   "Wight"),
    ("goety_redstone_golem",      "entity.goety.hostile_redstone_golem",        "translation", "goety",                  "machine",   "red",    "Redstone Golem"),
    ("goety_redstone_monstrosity","entity.goety.hostile_redstone_monstrosity",  "translation", "goety",                  "machine",   "fire",   "Redstone Monstrosity"),
    ("goety_apostle",             "entity.goety.apostle",                       "translation", "goety",                  "blood",     "fire",   "Apostle"),
    ("goety_wither_necromancer",  "entity.goety.wither_necromancer",            "translation", "goety",                  "bone",      "purple", "Wither Necromancer"),
    ("goety_ender_keeper",        "entity.goety.ender_keeper",                  "translation", "goety",                  "void",      "purple", "Ender Keeper"),
    ("goety_endersent",           "entity.goety.endersent",                     "translation", "goety",                  "void",      "purple", "Endersent"),
]

# Custom 182x5 health bar fill & dark desaturated background palettes.
# Even horizontal brightness (lighter top row, vibrant mid, darker bottom row)
# so 12% HP reads just as clearly as 100% HP.
BAR_COLOR_STYLES = {
    "red":    ("#ff8a94", "#e83546", "#d62438", "#b3192b", "#8a1020", "#ffb8bf", "#1f0e11", "#2c1418", "#231013"),
    "blue":   ("#94e2ff", "#3caef5", "#2992e0", "#1e74bd", "#155794", "#c9f2ff", "#0e1924", "#162636", "#111d29"),
    "green":  ("#a8f582", "#52cc3d", "#3eb52d", "#2c9120", "#1f6e16", "#d4ffb8", "#101f10", "#182e18", "#132413"),
    "purple": ("#d8a3ff", "#9b4ee8", "#8538d4", "#6826b0", "#4d1a87", "#eccfff", "#191024", "#241733", "#1c1228"),
    "yellow": ("#fff08a", "#f0be2e", "#deaa1f", "#bd8914", "#94660c", "#fff8c2", "#241e0d", "#332a14", "#282110"),
    "pink":   ("#ffb5e8", "#f05cc0", "#db44ab", "#b82e8c", "#8f1e6b", "#ffd9f3", "#24101e", "#33172b", "#281222"),
    "white":  ("#ffffff", "#dce4f0", "#c6d2e3", "#a2b0c4", "#7e8ca3", "#ffffff", "#171a21", "#222630", "#1b1e26"),
    "fire":   ("#ffe073", "#ff841f", "#ed6812", "#c94b0a", "#9c3206", "#fff2b3", "#24130a", "#331c0f", "#29160c"),
    "cherry": ("#ff94b8", "#e83878", "#d12464", "#ad1850", "#85103d", "#ffc7da", "#240e16", "#33141f", "#281018"),
}


class MinecraftBitmapFont:
    """Rasterizer for Minecraft's native 1x bitmap font (ascii.png)."""

    def __init__(self, jar_path: Path):
        with zipfile.ZipFile(jar_path) as zf:
            raw = zf.read("assets/minecraft/textures/font/ascii.png")
        self.atlas = Image.open(io.BytesIO(raw)).convert("RGBA")
        self.glyphs = {}
        apx = self.atlas.load()
        for code in range(32, 127):
            ch = chr(code)
            if ch == " ":
                self.glyphs[ch] = ([], 4)
                continue
            gx = (code % 16) * 8
            gy = (code // 16) * 8
            pts = []
            max_x = -1
            for y in range(8):
                for x in range(8):
                    if apx[gx + x, gy + y][3] > 0:
                        pts.append((x, y))
                        if x > max_x:
                            max_x = x
            width = (max_x + 1) if max_x >= 0 else 4
            self.glyphs[ch] = (pts, width + 1)

    def measure(self, text: str):
        """Return (width, height) of the un-outlined glyph bitmap."""
        if not text:
            return (0, 8)
        total = 0
        for ch in text:
            _, adv = self.glyphs.get(ch, self.glyphs["?"])
            total += adv
        return (max(0, total - 1), 8)

    def render(self, text: str, fg_rgba, outline_rgba=(12, 10, 18, 255), shadow_rgba=(6, 5, 10, 255)):
        """Render text at 1x with a full 1px 8-connected dark outline + 1px HUD drop shadow."""
        tw, th = self.measure(text)
        # 1px outline left/top, 1px outline + 1px drop shadow right/bottom -> +3 w, +3 h
        img_w = tw + 3
        img_h = th + 3
        img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))
        px = img.load()

        # Collect all foreground pixel coordinates shifted by (+1, +1) for outline margin
        fg_pts = []
        cursor_x = 1
        for ch in text:
            pts, adv = self.glyphs.get(ch, self.glyphs["?"])
            for gx, gy in pts:
                fg_pts.append((cursor_x + gx, 1 + gy))
            cursor_x += adv

        # 1. Subtle 1px Minecraft drop shadow offset (+1, +1) behind the outline
        for x, y in fg_pts:
            for dy in (0, 1, 2):
                for dx in (0, 1, 2):
                    sx, sy = x + dx, y + dy
                    if 0 <= sx < img_w and 0 <= sy < img_h:
                        px[sx, sy] = shadow_rgba

        # 2. Full 1px 8-connected dark outline (ensures readability on bright sky AND dark cave)
        for x, y in fg_pts:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    ox, oy = x + dx, y + dy
                    if 0 <= ox < img_w and 0 <= oy < img_h:
                        px[ox, oy] = outline_rgba

        # 3. Crisp 1x foreground glyph pixels
        for x, y in fg_pts:
            px[x, y] = fg_rgba

        # Tight-crop vertical empty rows (e.g. when no descenders exist) so bar height stays compact
        bbox = img.getbbox()
        if bbox:
            img = img.crop((0, bbox[1], img.width, bbox[3]))
        return img


def hex_to_rgba(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def luminance(rgba):
    return 0.2126 * rgba[0] + 0.7152 * rgba[1] + 0.0722 * rgba[2]


def tint_near_white(accent_rgba, blend=0.22):
    r = int(round(255 * (1.0 - blend) + accent_rgba[0] * blend))
    g = int(round(255 * (1.0 - blend) + accent_rgba[1] * blend))
    b = int(round(255 * (1.0 - blend) + accent_rgba[2] * blend))
    return (max(210, min(255, r)), max(210, min(255, g)), max(210, min(255, b)), 255)


def put_px(px, x, y, color, w=FRAME_W, h=FRAME_H):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def blit_sprite(px, sprite, x0, y0, pal, flip_x=False):
    h = len(sprite)
    w = len(sprite[0])
    for sy in range(h):
        row = sprite[sy]
        for sx in range(w):
            ch = row[sx]
            if ch == "." or ch == " ":
                continue
            dx = x0 + (w - 1 - sx if flip_x else sx)
            dy = y0 + sy
            put_px(px, dx, dy, pal[ch])


def draw_rails(px, pal, style):
    """Draw beveled top (y=10..13) and bottom (y=19..22) horizontal rails."""
    x_start = FRAME_BAR_X0 - 2
    x_end = FRAME_BAR_X0 + BAR_W + 2

    for x in range(x_start, x_end):
        put_px(px, x, 10, pal["O"])
        put_px(px, x, 11, pal["L"])
        put_px(px, x, 12, pal["M"])
        put_px(px, x, 13, pal["O"])

        put_px(px, x, 19, pal["O"])
        put_px(px, x, 20, pal["M"])
        put_px(px, x, 21, pal["D"])
        put_px(px, x, 22, pal["O"])

        rx = x - FRAME_BAR_X0
        if style == "riveted":
            if rx % 12 == 0:
                put_px(px, x, 11, pal["D"])
                put_px(px, x, 12, pal["O"])
                put_px(px, x, 20, pal["D"])
                put_px(px, x, 21, pal["O"])
            elif rx % 12 == 6:
                put_px(px, x, 11, pal["H"])
                put_px(px, x, 12, pal["L"])
                put_px(px, x, 20, pal["L"])
            elif rx % 12 == 1:
                put_px(px, x, 11, pal["H"])
            if rx in (24, 58, 123, 157):
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["L"])
                put_px(px, x, 11, pal["A"])
                put_px(px, x, 21, pal["A"])
                put_px(px, x, 22, pal["D"])
                put_px(px, x, 23, pal["O"])

        elif style == "ribbed":
            if rx % 8 == 0:
                put_px(px, x, 10, pal["O"])
                put_px(px, x, 11, pal["H"])
                put_px(px, x, 12, pal["L"])
                put_px(px, x, 20, pal["L"])
                put_px(px, x, 21, pal["M"])
            elif rx % 8 == 1:
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["L"])
                put_px(px, x, 22, pal["D"])
                put_px(px, x, 23, pal["O"])
            elif rx % 8 == 4:
                put_px(px, x, 11, pal["D"])
                put_px(px, x, 12, pal["D"])
                put_px(px, x, 20, pal["D"])

        elif style == "vine":
            if rx % 10 in (2, 3):
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["L"] if rx % 10 == 2 else pal["M"])
            if rx % 10 == 7:
                put_px(px, x, 22, pal["M"])
                put_px(px, x, 23, pal["O"])
            if rx % 15 == 5:
                put_px(px, x, 8, pal["O"])
                put_px(px, x, 9, pal["A"])
                put_px(px, x, 10, pal["S"])
                put_px(px, x, 22, pal["A"])
                put_px(px, x, 23, pal["O"])
            if rx % 5 == 0:
                put_px(px, x, 11, pal["H"])
                put_px(px, x, 12, pal["D"])

        elif style == "cracked_magma":
            if rx % 11 in (3, 4):
                put_px(px, x, 11, pal["A"])
                put_px(px, x, 12, pal["B"] if rx % 11 == 3 else pal["S"])
            if rx % 13 in (6, 7):
                put_px(px, x, 20, pal["A"])
                put_px(px, x, 21, pal["S"])
            if rx % 18 == 9:
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["A"])
                put_px(px, x, 11, pal["B"])
                put_px(px, x, 22, pal["A"])
                put_px(px, x, 23, pal["O"])

        elif style == "crystalline":
            if rx % 14 in (4, 5, 6):
                put_px(px, x, 11, pal["H"] if rx % 14 == 5 else pal["L"])
                put_px(px, x, 12, pal["A"] if rx % 14 == 5 else pal["M"])
            if rx % 14 == 5:
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["H"])
                put_px(px, x, 22, pal["L"])
                put_px(px, x, 23, pal["O"])
            if rx % 14 == 11:
                put_px(px, x, 12, pal["D"])
                put_px(px, x, 20, pal["A"])
                put_px(px, x, 21, pal["S"])

        elif style == "runic":
            if rx % 16 == 8:
                put_px(px, x, 9, pal["O"])
                put_px(px, x, 10, pal["H"])
                put_px(px, x, 11, pal["A"])
                put_px(px, x, 12, pal["S"])
                put_px(px, x, 20, pal["A"])
                put_px(px, x, 21, pal["S"])
                put_px(px, x, 22, pal["M"])
                put_px(px, x, 23, pal["O"])
            elif rx % 16 in (7, 9):
                put_px(px, x, 10, pal["O"])
                put_px(px, x, 11, pal["H"])
                put_px(px, x, 21, pal["M"])
            elif rx % 8 == 0:
                put_px(px, x, 11, pal["D"])
                put_px(px, x, 20, pal["D"])

    # Solid vertical end-cap collars at x=19..20 and x=203..204
    for cy in range(11, 22):
        put_px(px, 19, cy, pal["O"])
        put_px(px, 20, cy, pal["M"] if 13 <= cy <= 19 else pal["L"])
        put_px(px, 203, cy, pal["M"] if 13 <= cy <= 19 else pal["L"])
        put_px(px, 204, cy, pal["O"])

    # Side accent bracket framing the center emblem shoulders
    for bx in (89, 90, 133, 134):
        put_px(px, bx, 9, pal["O"])
        put_px(px, bx, 10, pal["H"])
        put_px(px, bx, 11, pal["A"])
        put_px(px, bx, 21, pal["A"])
        put_px(px, bx, 22, pal["D"])
        put_px(px, bx, 23, pal["O"])


def apply_phase2_damage_and_ignition(img, pal, seed_str):
    """Apply crisp 1x pixel-art battle damage and blazing energy wisps."""
    px = img.load()
    rng = random.Random(zlib.crc32(seed_str.encode()))

    crack_xs = [38, 54, 71, 86, 138, 154, 170, 186]
    for cx in crack_xs:
        jitter = rng.randint(-2, 2)
        x = cx + jitter
        put_px(px, x, 10, (0, 0, 0, 0))
        put_px(px, x, 11, pal["B"])
        put_px(px, x + 1, 11, pal["A"])
        put_px(px, x, 12, pal["O"])
        put_px(px, x - 1, 12, pal["A"])
        put_px(px, x + 1, 20, pal["B"])
        put_px(px, x, 21, pal["A"])
        put_px(px, x + 1, 22, (0, 0, 0, 0))

    wisp_xs = [12, 18, 36, 52, 68, 84, 96, 127, 139, 155, 171, 187, 205, 211]
    for wx in wisp_xs:
        x = wx + rng.randint(-1, 1)
        h = rng.choice([2, 3])
        base_y = 9 if 26 <= x <= 198 else 5
        for dy in range(h):
            sy = base_y - dy
            sx = x + (1 if dy == 2 and rng.random() < 0.5 else 0)
            if 0 <= sx < FRAME_W and 0 <= sy < FRAME_H and px[sx, sy][3] == 0:
                c = pal["B"] if dy == 0 else (pal["A"] if dy == 1 else pal["S"])
                put_px(px, sx, sy, c)

    for ex in [44, 76, 147, 179]:
        x = ex + rng.randint(-2, 2)
        if px[x, 24][3] == 0:
            put_px(px, x, 24, pal["A"])
        if px[x, 25][3] == 0 and rng.random() < 0.6:
            put_px(px, x, 25, pal["B"])

    for x in range(FRAME_BAR_X0, FRAME_BAR_X0 + BAR_W):
        if x % 5 == 0:
            put_px(px, x, 12, pal["A"])
        if x % 7 == 0:
            put_px(px, x, 20, pal["A"])


def render_base_frame(finial_name, emblem_name, pendant_name, rail_style, pal, phase2=False, seed_str=""):
    img = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
    px = img.load()

    draw_rails(px, pal, rail_style)
    finial = FINIALS[finial_name]
    blit_sprite(px, finial, 0, 3, pal, flip_x=False)
    blit_sprite(px, finial, FRAME_W - 24, 3, pal, flip_x=True)

    pendant = PENDANTS[pendant_name]
    blit_sprite(px, pendant, (FRAME_W - 15) // 2, 20, pal, flip_x=False)

    emblem = EMBLEMS[emblem_name]
    blit_sprite(px, emblem, (FRAME_W - 23) // 2, 0, pal, flip_x=False)

    if phase2:
        apply_phase2_damage_and_ignition(img, pal, seed_str)

    # Strictly clear the 182x5 bar slot
    for y in range(FRAME_BAR_Y0, FRAME_BAR_Y0 + BAR_H):
        for x in range(FRAME_BAR_X0, FRAME_BAR_X0 + BAR_W):
            px[x, y] = (0, 0, 0, 0)

    return img


def compose_named_overlay(frame_img: Image.Image, font: MinecraftBitmapFont, name: str, name_rgba):
    """Attach centered outlined boss name directly below the frame ornament,
    trim empty top/bottom rows to minimize stacked bar height, and widen canvas
    if needed so long names are never shrunk or clipped.

    Returns (final_img, overlay_w, overlay_h, health_offset_y).
    """
    # Trim empty top/bottom rows of the base frame first
    bbox = frame_img.getbbox()
    top_trim = bbox[1] if bbox else 0
    frame_bottom = bbox[3] if bbox else FRAME_H  # exclusive bottom of frame ornament

    trimmed_frame = frame_img.crop((0, top_trim, FRAME_W, frame_bottom))
    health_offset_y = FRAME_BAR_Y0 - top_trim

    # Render 1x Minecraft bitmap font with full 1px dark outline + 1px shadow
    name_img = font.render(name, name_rgba)

    # Widen canvas (staying even so 182px bar centers to exact integer x) if name > FRAME_W - 4
    out_w = max(FRAME_W, name_img.width + 6)
    if out_w % 2 == 1:
        out_w += 1

    # 1px breathing gap between lower frame ornament and text outline, +1px bottom pad
    # (EBB adds BAR_SPACING=1 between stacked bars, giving a crisp 2px visual gap)
    gap_y = 1
    out_h = trimmed_frame.height + gap_y + name_img.height + 1

    canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    frame_x0 = (out_w - FRAME_W) // 2
    name_x0 = (out_w - name_img.width) // 2
    name_y0 = trimmed_frame.height + gap_y

    canvas.alpha_composite(trimmed_frame, (frame_x0, 0))
    canvas.alpha_composite(name_img, (name_x0, name_y0))

    # Re-enforce 182x5 bar slot transparency at exact centered position
    bar_x0 = (out_w - BAR_W) // 2
    cpx = canvas.load()
    for y in range(health_offset_y, health_offset_y + BAR_H):
        for x in range(bar_x0, bar_x0 + BAR_W):
            cpx[x, y] = (0, 0, 0, 0)

    return canvas, out_w, out_h, health_offset_y


def render_health_bar_textures(color_name):
    """Render 182x5 fg (even brightness) and bg (dark desaturated) bar textures."""
    top, mid1, mid2, low, bot, sheen, bg_top, bg_mid, bg_bot = [
        hex_to_rgba(c) for c in BAR_COLOR_STYLES[color_name]
    ]
    fg = Image.new("RGBA", (BAR_W, BAR_H), (0, 0, 0, 255))
    bg = Image.new("RGBA", (BAR_W, BAR_H), (0, 0, 0, 255))
    fpx, bpx = fg.load(), bg.load()

    for x in range(BAR_W):
        s = x % 16
        fpx[x, 0] = sheen if s in (2, 3) else top
        fpx[x, 1] = top if s == 2 else mid1
        fpx[x, 2] = mid1 if s in (2, 10) else mid2
        fpx[x, 3] = mid2 if s == 10 else low
        fpx[x, 4] = bot

        bpx[x, 0] = bg_top
        bpx[x, 1] = bg_mid
        bpx[x, 2] = bg_mid if (x % 8 != 0) else bg_bot
        bpx[x, 3] = bg_bot
        bpx[x, 4] = bg_top

    return bg, fg


def load_vyx_bar(color_name):
    bg_path = TEX_OUT_DIR / f"bar_{color_name}_bg.png"
    fg_path = TEX_OUT_DIR / f"bar_{color_name}_fg.png"
    return Image.open(bg_path).convert("RGBA"), Image.open(fg_path).convert("RGBA")


def composite_preview(overlay_img, health_offset_y, color_name, fill_ratio=0.50):
    ow, oh = overlay_img.size
    canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    bg, fg = load_vyx_bar(color_name)
    bx0 = (ow - BAR_W) // 2
    canvas.alpha_composite(bg, (bx0, health_offset_y))
    fill_w = max(1, int(round(BAR_W * fill_ratio)))
    fg_crop = fg.crop((0, 0, fill_w, BAR_H))
    canvas.alpha_composite(fg_crop, (bx0, health_offset_y))
    canvas.alpha_composite(overlay_img, (0, 0))
    return canvas


def build_contact_sheet(entries, sheet_out_path: Path):
    """Render all named overlays at 3x on a half bright-sky / half dark-cave backdrop."""
    scale = 3
    cols = 2
    max_w = max(e[1].width for e in entries)
    max_h = max(e[1].height for e in entries)
    cell_w = max_w * scale + 28
    cell_h = max_h * scale + 26
    rows = (len(entries) + cols - 1) // cols
    pad = 18

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + 30 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad, 10),
        f"Vyx-Craft Named Boss Bar Contact Sheet ({len(entries)} overlays @ 3x — Left: Bright Sky | Right: Dark Cave)",
        fill=(240, 244, 252, 255),
    )

    sky_color = (128, 186, 242, 255)   # Minecraft daylight sky
    cave_color = (16, 18, 26, 255)     # Deep cave dark

    for idx, (label, overlay_img, health_off_y, bar_color, fill_ratio) in enumerate(entries):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = pad + 28 + row * cell_h
        cw = cell_w - 10
        ch = cell_h - 8
        mid_x = cx + cw // 2

        # Half bright-sky / half dark-cave backdrop per cell
        draw.rectangle([cx, cy + 14, mid_x, cy + ch], fill=sky_color)
        draw.rectangle([mid_x, cy + 14, cx + cw, cy + ch], fill=cave_color)
        draw.rectangle([cx, cy, cx + cw, cy + 14], fill=(32, 36, 48, 255))
        draw.rectangle([cx, cy, cx + cw, cy + ch], outline=(62, 68, 86, 255))
        draw.text((cx + 6, cy + 2), label, fill=(224, 232, 246, 255))

        comp = composite_preview(overlay_img, health_off_y, bar_color, fill_ratio)
        scaled = comp.resize((comp.width * scale, comp.height * scale), Image.NEAREST)
        dx = cx + (cw - scaled.width) // 2
        dy = cy + 14 + (ch - 14 - scaled.height) // 2
        sheet.alpha_composite(scaled, (dx, dy))

    sheet_out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(sheet_out_path)
    print(f"Saved contact sheet: {sheet_out_path} ({sheet.size[0]}x{sheet.size[1]})")


def write_ebb_json(stem, data):
    path = JSON_OUT_DIR / f"{stem}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    return path


def make_boss_json(key, key_type, mod_id, tex_name, bar_color, ow, oh, hy):
    return {
        "author": "Vyx",
        "key": key,
        "type": key_type,
        "mod_id": mod_id,
        "health_background_texture": f"vyx:textures/gui/bossbar/bar_{bar_color}_bg.png",
        "health_color_texture": f"vyx:textures/gui/bossbar/bar_{bar_color}_fg.png",
        "overlay_texture": f"vyx:textures/gui/bossbar/{tex_name}.png",
        "health_bar_width": BAR_W,
        "health_bar_height": BAR_H,
        "health_offset_y": hy,
        "overlay_width": ow,
        "overlay_height": oh,
    }


def make_ascendant_json(asc_id, p1_color, p2_color, ow1, oh1, hy1, ow2, oh2):
    d = {
        "author": "Vyx",
        "key": f"bossbar.vyx.{asc_id}",
        "type": "translation",
        "mod_id": "kubejs",
        "health_background_texture": f"vyx:textures/gui/bossbar/bar_{p1_color}_bg.png",
        "health_color_texture": f"vyx:textures/gui/bossbar/bar_{p1_color}_fg.png",
        "overlay_texture": f"vyx:textures/gui/bossbar/asc_{asc_id}.png",
        "second_phase_health_background_texture": f"vyx:textures/gui/bossbar/bar_{p2_color}_bg.png",
        "second_phase_health_color_texture": f"vyx:textures/gui/bossbar/bar_{p2_color}_fg.png",
        "second_phase_overlay_texture": f"vyx:textures/gui/bossbar/asc_{asc_id}_p2.png",
        "health_bar_width": BAR_W,
        "health_bar_height": BAR_H,
        "health_offset_y": hy1,
        "overlay_width": ow1,
        "overlay_height": oh1,
        "second_phase_overlay_width": ow2,
        "second_phase_overlay_height": oh2,
        "threshold_phase": 0.5,
    }
    return d


def validate_all():
    errors = []
    json_files = sorted(JSON_OUT_DIR.glob("*.json"))

    def resolve_tex(rl: str):
        ns, path = rl.split(":", 1)
        if ns == "vyx":
            return REPO_ROOT / "kubejs" / "assets" / "vyx" / path
        return None

    heights = []
    widths = []
    for jf in json_files:
        d = json.loads(jf.read_text(encoding="utf-8"))
        heights.append(d["overlay_height"])
        widths.append(d["overlay_width"])
        for field, exp_w, exp_h in [
            ("health_background_texture", d["health_bar_width"], d["health_bar_height"]),
            ("health_color_texture", d["health_bar_width"], d["health_bar_height"]),
            ("overlay_texture", d["overlay_width"], d["overlay_height"]),
            ("second_phase_health_background_texture", d["health_bar_width"], d["health_bar_height"]),
            ("second_phase_health_color_texture", d["health_bar_width"], d["health_bar_height"]),
            ("second_phase_overlay_texture", d.get("second_phase_overlay_width", d["overlay_width"]), d.get("second_phase_overlay_height", d["overlay_height"])),
        ]:
            rl = d.get(field)
            if not rl:
                continue
            p = resolve_tex(rl)
            if not p or not p.exists():
                errors.append(f"{jf.name}: missing {field} -> {rl}")
                continue
            im = Image.open(p).convert("RGBA")
            if im.size != (exp_w, exp_h):
                errors.append(f"{jf.name}: {field} size {im.size} != declared {(exp_w, exp_h)}")
            if "overlay" in field:
                slot_x0 = (exp_w - d["health_bar_width"]) // 2
                slot_y0 = d["health_offset_y"]
                px = im.load()
                covered = 0
                for y in range(slot_y0, slot_y0 + d["health_bar_height"]):
                    for x in range(slot_x0, slot_x0 + d["health_bar_width"]):
                        if px[x, y][3] != 0:
                            covered += 1
                if covered > 0:
                    errors.append(f"{jf.name}: {field} covers {covered} pixels of 182x5 bar slot!")

    # Verify luminance ratio >= 2.5x per 10px block for every bar color
    lum_summary = []
    for color_name in sorted(BAR_COLOR_STYLES.keys()):
        bg_im, fg_im = load_vyx_bar(color_name)
        bpx, fpx = bg_im.load(), fg_im.load()
        min_ratio = 999.0
        max_ratio = 0.0
        for bx in range(0, BAR_W, 10):
            bx_end = min(bx + 10, BAR_W)
            fg_sum = bg_sum = 0.0
            cnt = 0
            for y in range(BAR_H):
                for x in range(bx, bx_end):
                    fg_sum += luminance(fpx[x, y])
                    bg_sum += luminance(bpx[x, y])
                    cnt += 1
            ratio = (fg_sum / cnt) / max(1e-6, bg_sum / cnt)
            min_ratio = min(min_ratio, ratio)
            max_ratio = max(max_ratio, ratio)
            if ratio < 2.5:
                errors.append(f"bar_{color_name} cols [{bx}:{bx_end}] ratio {ratio:.2f}x < 2.50x")
        lum_summary.append(f"{color_name}={min_ratio:.2f}x..{max_ratio:.2f}x")

    # Verify no leftover unused theme_*.png files exist
    leftover_themes = list(TEX_OUT_DIR.glob("theme_*.png"))
    if leftover_themes:
        errors.append(f"Found {len(leftover_themes)} unused theme_*.png files")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):")
        for e in errors[:20]:
            print("  -", e)
        sys.exit(1)
    print(
        f"VALIDATION PASSED: {len(json_files)} JSON definitions, "
        f"widths={min(widths)}..{max(widths)}, heights={min(heights)}..{max(heights)}, "
        f"all textures & bar slots verified."
    )
    print("LUMINANCE CHECK PASSED (>=2.5x per 10px block): " + ", ".join(lum_summary))


def main():
    parser = argparse.ArgumentParser(description="Generate Vyx-Craft boss bar overlays and Enhanced Boss Bars JSON definitions.")
    parser.add_argument("--json-only", action="store_true", help="Only regenerate EBB JSON definitions without rewriting PNGs or lang files")
    parser.add_argument("--mc-jar", type=Path, default=find_default_mc_jar(), help="Path to Minecraft 1.21.1 client JAR containing ascii.png")
    parser.add_argument("--sheet-out", type=Path, default=DEFAULT_SHEET_OUT, help="Path for the 3x preview contact sheet")
    args = parser.parse_args()

    json_only = args.json_only
    JSON_OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not json_only:
        TEX_OUT_DIR.mkdir(parents=True, exist_ok=True)
        LANG_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

        # Clean old files in our owned dirs (including now-unused theme_*.png)
        for old in JSON_OUT_DIR.glob("*.json"):
            old.unlink()
        for old in TEX_OUT_DIR.glob("*.png"):
            old.unlink()

    font = MinecraftBitmapFont(args.mc_jar)

    # 0. Generate custom even-brightness 182x5 health bar fill & dark desaturated bg textures
    if not json_only:
        for color_name in BAR_COLOR_STYLES:
            bg_im, fg_im = render_health_bar_textures(color_name)
            bg_im.save(TEX_OUT_DIR / f"bar_{color_name}_bg.png")
            fg_im.save(TEX_OUT_DIR / f"bar_{color_name}_fg.png")

    # Pre-render in-memory base theme frames (never written to disk)
    theme_frames = {}
    for theme_name, (finial, emblem, pendant, rail_style, _bar_color) in THEMES.items():
        pal = THEME_PALETTES[theme_name]
        theme_frames[theme_name] = render_base_frame(finial, emblem, pendant, rail_style, pal, phase2=False)

    sheet_entries = []

    # 1. Generate per-boss named overlays & EBB JSON definitions
    for stem, key, key_type, mod_id, theme_name, bar_color, display_name in BOSS_DEFINITIONS:
        pal = THEME_PALETTES[theme_name]
        text_color = tint_near_white(pal["H"], blend=0.22)
        named_img, ow, oh, hy = compose_named_overlay(theme_frames[theme_name], font, display_name, text_color)
        tex_name = f"boss_{stem}"
        if not json_only:
            named_img.save(TEX_OUT_DIR / f"{tex_name}.png")
        write_ebb_json(stem, make_boss_json(key, key_type, mod_id, tex_name, bar_color, ow, oh, hy))
        sheet_entries.append((f"{display_name} ({theme_name}, {ow}x{oh})", named_img, hy, bar_color, 0.55))

    # 2. Generate 15 Ascendant boss overlays (P1 + P2) & EBB JSONs
    for asc_id, (title, finial, pendant, rail_style, p1_col, p2_col) in ASCENDANTS.items():
        pal1, pal2 = ASCENDANT_PALETTES[asc_id]

        base1 = render_base_frame(finial, f"asc_{asc_id}", pendant, rail_style, pal1, phase2=False)
        base2 = render_base_frame(
            finial, f"asc_{asc_id}", pendant, rail_style, pal2, phase2=True, seed_str=asc_id
        )

        # Ascendant gold / bright molten gold-white text
        asc_p1_text = hex_to_rgba("#ffe37a")
        asc_p2_text = hex_to_rgba("#fff0a8")

        img1, ow1, oh1, hy1 = compose_named_overlay(base1, font, title, asc_p1_text)
        img2, ow2, oh2, hy2 = compose_named_overlay(base2, font, title, asc_p2_text)

        # Keep P1 and P2 aligned to the exact same health_offset_y (EBB shares health_offset_y)
        if hy2 != hy1:
            # Pad top of whichever is smaller so health_offset_y matches identically
            diff = hy1 - hy2
            if diff > 0:
                padded = Image.new("RGBA", (ow2, oh2 + diff), (0, 0, 0, 0))
                padded.alpha_composite(img2, (0, diff))
                img2, oh2 = padded, oh2 + diff
            else:
                diff = -diff
                padded = Image.new("RGBA", (ow1, oh1 + diff), (0, 0, 0, 0))
                padded.alpha_composite(img1, (0, diff))
                img1, oh1, hy1 = padded, oh1 + diff, hy2

        if not json_only:
            img1.save(TEX_OUT_DIR / f"asc_{asc_id}.png")
            img2.save(TEX_OUT_DIR / f"asc_{asc_id}_p2.png")

        write_ebb_json(f"asc_{asc_id}", make_ascendant_json(asc_id, p1_col, p2_col, ow1, oh1, hy1, ow2, oh2))
        sheet_entries.append((f"Asc P1: {title} ({ow1}x{oh1})", img1, hy1, p1_col, 0.72))
        sheet_entries.append((f"Asc P2: {title} ({ow2}x{oh2})", img2, hy1, p2_col, 0.35))

    # 3. Generate 11 World Surge & Blood Moon event overlays, EBB JSONs, & new lang keys
    lang_data = {}
    for surge_id, (title, finial, pendant, rail_style, bar_col) in SURGES.items():
        lang_data[f"bossbar.vyx.surge.{surge_id}"] = f"{title} — %s"
        pal = SURGE_PALETTES[surge_id]
        base = render_base_frame(finial, f"surge_{surge_id}", pendant, rail_style, pal, phase2=False)
        text_color = tint_near_white(pal["H"], blend=0.25)
        named_img, ow, oh, hy = compose_named_overlay(base, font, title, text_color)
        tex_name = f"surge_{surge_id}"
        if not json_only:
            named_img.save(TEX_OUT_DIR / f"{tex_name}.png")
        write_ebb_json(f"surge_{surge_id}", make_boss_json(title, "contains", "kubejs", tex_name, bar_col, ow, oh, hy))
        sheet_entries.append((f"Surge: {title} ({ow}x{oh})", named_img, hy, bar_col, 0.68))

    if json_only:
        print(f"JSON-ONLY COMPLETE: wrote {len(BOSS_DEFINITIONS) + len(ASCENDANTS) + len(SURGES)} EBB JSON files to {JSON_OUT_DIR}")
        return

    # 4. Write new bossbar.vyx.surge.* lang keys to kubejs/assets/vyx_bossbars/lang/en_us.json
    # (keeps kubejs/assets/vyx/lang/en_us.json untouched to avoid cross-worker conflicts)
    with open(LANG_OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(lang_data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # 5. Build 3x split-background contact sheet
    build_contact_sheet(sheet_entries, args.sheet_out)

    # 6. Validate everything
    validate_all()


if __name__ == "__main__":
    main()
