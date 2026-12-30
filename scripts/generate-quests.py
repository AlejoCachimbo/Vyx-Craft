#!/usr/bin/env python3
"""Build the shared FTB Quests 2101 book, its English text, and the matching crafting projects."""
import hashlib
import json
import re
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from quest_paths import PATHS
from hunt_notes import HUNTS as BOUNTIES
from trees.tree_rpg_arsenal import TREES as TREES_RPG_ARSENAL
from trees.tree_master_forging import TREES as TREES_MASTER_FORGING
from trees.tree_apotheosis_enchanting import TREES as TREES_APOTH_ENCH
from trees.tree_engineering_core import TREES as TREES_ENG_CORE
from trees.tree_power_flight import TREES as TREES_POWER_FLIGHT
from trees.tree_mekanism import TREES as TREES_MEKANISM
from trees.tree_crossmod_bridges import TREES as TREES_CROSSMOD_BRIDGES
from trees.tree_wizardry import TREES as TREES_WIZARDRY
from trees.tree_occult_alchemy import TREES as TREES_OCCULT
from trees.tree_neovitae import TREES as TREES_NEOVITAE
from trees.tree_tombstone import TREES as TREES_TOMBSTONE
from trees.tree_realms import TREES as TREES_REALMS
from trees.tree_relics_dragons import TREES as TREES_RELICS_DRAGONS
from trees.tree_frontier_cosmos import TREES as TREES_FRONTIER_COSMOS
from trees.tree_wild_hunts import TREES as TREES_WILD_HUNTS
from trees.tree_combat_mastery import TREES as TREES_COMBAT_MASTERY
from trees.tree_ascendants import TREES as TREES_ASCENDANTS

# Ordered cleanly by chapter group
ALL_TREES = (
    TREES_WILD_HUNTS
    + TREES_RPG_ARSENAL
    + TREES_COMBAT_MASTERY
    + TREES_MASTER_FORGING
    + TREES_APOTH_ENCH
    + TREES_ENG_CORE
    + TREES_POWER_FLIGHT
    + TREES_MEKANISM
    + TREES_CROSSMOD_BRIDGES
    + TREES_WIZARDRY
    + TREES_OCCULT
    + TREES_NEOVITAE
    + TREES_TOMBSTONE
    + TREES_REALMS
    + TREES_RELICS_DRAGONS
    + TREES_FRONTIER_COSMOS
    + TREES_ASCENDANTS
)

CHAPTER_GROUPS = [
    ("core", "Campaign & Hunts"),
    ("rpg", "RPG, Gear & Enchanting"),
    ("engineering", "Engineering & Automation"),
    ("magic", "Arcane & Occult Magic"),
    ("realms", "Realms & Frontier"),
    ("endgame", "Endgame & Cosmos"),
]

RETIRED_GUIDES = (
    "guide_silent_gear_combat",
    "guide_immersive_aircraft_flight",
)

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "config/ftbquests/quests"
CAMPAIGN = "00_main_campaign"
HUNTS = "00_boss_bounties"
HOME = "00_welcome"

# Map directions, introductory item and guide, then rows from nearest to farthest.
WINGS = [
    (1, -1, "Industry", "iron_ingot", "create:andesite_alloy", (1, 12, 8)),
    (-1, -1, "Wizardry", "book", "ars_nouveau:worn_notebook", (2, 5, 11)),
    (-1, 1, "Occult arts", "bone", "occultism:dictionary_of_spirits", (3, 6, 9)),
    (1, 1, "Arms and armor", "shield", "silentgear:blueprint_package", (4, 10, 7)),
]

# Each of these shapeless recipes is always available. Only its bonus requires both paths.
# Adjacent paths, milestone, title, output, count, ingredients, practical use.
PROJECTS = [
    (1, 12, 2, "Warehouse sorters", "pipez:item_pipe", 8,
     "#c:plates/iron #c:plates/brass ae2:logic_processor minecraft:glass",
     "Use the pipes to send factory output to a buffer chest by the warehouse."),
    (12, 8, 1, "Airmail", "immersive_aircraft:propeller", 2,
     "create:propeller farmersdelight:canvas #c:plates/brass",
     "Fit out two aircraft for the supply route between the colony and the airfield."),
    (2, 5, 1, "Crystal electronics", "create:electron_tube", 3,
     "ae2:charged_certus_quartz_crystal ars_nouveau:source_gem #c:plates/iron minecraft:redstone",
     "Use the tubes to build Create controls for your imbuement line."),
    (5, 11, 2, "Academy rune press", "irons_spellbooks:blank_rune", 3,
     "minecolonies:ancienttome ars_nouveau:source_gem ae2:certus_quartz_crystal minecraft:obsidian",
     "Save a blank rune for an Upgrade Orb after your Aether expedition."),
    (3, 6, 1, "Spirit capacitors", "occultism:spirit_attuned_gem", 3,
     "malum:arcane_spirit powah:steel_energized minecraft:diamond",
     "Keep gems on hand for Occultism storage and the Afrit Essence recipe."),
    (6, 9, 2, "The colony mint", "malum:hallowed_gold_ingot", 3,
     "minecolonies:ancienttome evilcraft:condensed_blood malum:arcane_spirit minecraft:gold_ingot minecraft:gold_ingot",
     "Use the gold in the shared Afrit Essence recipe with an Infernal Spirit and a blaze rod."),
    (4, 10, 1, "Field workshop", "immersive_aircraft:industrial_gears", 2,
     "silentgear:crimson_iron_ingot #c:plates/brass create:cogwheel",
     "Stock a repair chest by the hangar so your squad can refit between hunts."),
    (10, 7, 2, "An arcane alloy", "irons_spellbooks:arcane_ingot", 2,
     "create:golden_sheet ars_nouveau:source_gem irons_spellbooks:arcane_essence minecraft:iron_ingot minecraft:iron_ingot",
     "Use these ingots in wizardry slots for Upgrade Orbs and Source Acceptors."),
]

# Changed tasks need fresh progress and claim records in existing saves.
REVISED = {
    2: (5,), 3: (3, 5), 4: (5,), 5: (2, 3, 4), 6: (3, 4), 7: (5,),
    8: (3,), 9: (3, 4, 5), 11: (1, 3, 4, 5), 12: (5,),
}

# Five milestone rewards per path. Quantities are FTB reward counts, never stack sizes.
SUPPLIES = {
    1: "redstone*12 gold_ingot*4 quartz*12 ender_pearl*4 iron_block*4",
    2: "lapis_lazuli*8 ink_sac*6 amethyst_shard*12 bookshelf*4 experience_bottle*16",
    3: "bone_meal*8 gold_ingot*3 soul_sand*8 obsidian*8 gilded_blackstone*8",
    4: "oak_log*16 iron_ingot*6 golden_carrot*8 experience_bottle*12 anvil",
    5: "copper_ingot*8 redstone*16 quartz*16 glowstone*6 redstone_block*6",
    6: "coal*12 iron_ingot*6 glass_pane*16 obsidian*8 gold_block*2",
    7: "lapis_lazuli*8 amethyst_shard*8 golden_carrot*8 experience_bottle*12 golden_apple*3",
    8: "leather*4 iron_ingot*6 firework_rocket*16 ender_pearl*6 lodestone",
    9: "spruce_log*16 bone_meal*16 ink_sac*8 obsidian*8 crying_obsidian*12",
    10: "copper_ingot*8 redstone*16 gunpowder*12 golden_carrot*12 iron_block*4",
    11: "paper*16 glass*12 lapis_lazuli*16 bookshelf*4 enchanting_table",
    12: "oak_log*16 iron_ingot*6 redstone*16 powered_rail*16 gold_block*2",
}


def uid(seed):
    # Keep original FTB identities regardless of a quest's new position or chapter.
    h = hashlib.sha256(f"vyxcraft:{seed}".encode()).hexdigest().upper()
    return "1234567"[int(h[0], 16) % 7] + h[1:16]


def stack(spec):
    name, _, amount = spec.partition("*")
    return {"type": "item", "item": {"id": name if ":" in name else "minecraft:" + name, "count": 1},
            "count": int(amount or 1)}


def build():
    quests, lang, refs = {}, {}, {}

    def add(key, title, subtitle, note, x, y, deps, target, xp, supply, *,
            section=CAMPAIGN, icon=None, shape="circle", size=1.0, minimum=0, hide=False):
        seed = f"{section}:{key.split('/')[-1]}"
        qid = uid("quest:" + seed)
        assert key not in quests
        if isinstance(target, str):
            tasks = [stack(t) for t in target.split()]
        else:
            tasks = [target]
        rewards = [{"type": "xp", "xp": xp}] + [stack(s) for s in supply.split()]
        for kind, entries in (("task", tasks), ("reward", rewards)):
            for idx, entry in enumerate(entries):
                entry["id"] = uid(f"{kind}:{seed}:{idx}")
        quest = dict(id=qid, icon={"id": icon or tasks[0]["item"]["id"]},
                     x=float(x), y=float(y), shape=shape, size=size, tasks=tasks, rewards=rewards)
        if minimum:
            quest["min_required_dependencies"] = minimum
        if hide:
            quest["hide_dependency_lines"] = True
        quests[key] = quest
        refs[key] = deps.split()
        lang[f"quest.{qid}.title"] = title
        lang[f"quest.{qid}.quest_subtitle"] = subtitle
        lang[f"quest.{qid}.quest_desc"] = note.split("|")

    add("welcome", "Welcome to Vyx-Craft", "Start here • Conquer all bosses & the Chaos Guardian",
        "Check this box to begin. To win Vyx-Craft, your team must defeat ALL 36 bosses on the Hunt Board AND conquer the Chaos Guardian in the End, then claim Champions of Vyx-Craft just below this quest.|"
        "Campaign • Follow the hexagons to the right. Reach the Moon, visit Mars or build the Fusion Crafting Core, then defeat the Chaos Guardian in the End and recover a Chaos Shard.|"
        "Hunt Board • Open the Hunt Board tab and check The hunt board before fighting. Complete all 36 boss contracts in any order and check Master Hunter.|"
        "Your twelve paths, Wild Hunts, The Ascendants, Combat Mastery, and the 26 mod guide tabs are optional. Follow the large hexagons for milestones, circles for side projects and diamonds for joint projects. Use EMI to look up each target.|"
        "Hold items before placing or spending them. Your team shares progress. Each player claims rewards separately.",
        0, 0, "", {"type": "checkmark"}, 5, "bread*3 torch*8", section=HOME,
        icon="vyx:tier_5_catalyst", shape="hexagon", size=1.7)
    add("materials", "A shared workbench", "Materials • Check EMI for variations",
        "Try a crafting table with planks from different forests. Oritech and Stellaris steel work together. Keep Biosteel for specialized machines.|"
        "Swap matching mangrove or scorched wood, planks, logs or polished End Stone at a stonecutter. Use the same process to switch back. The wood you pick determines the look of furniture.|"
        "To make a Skyroot Stick, place two Aether planks on a diagonal. To make a Skyroot Bucket, put a Skyroot Stick above the center of the wooden bowl pattern.",
        -3.75, 2, "welcome", "crafting_table", 10, "oak_log*4", section=HOME)
    add("stone_shop", "The stone workshop", "Materials • Building supplies",
        "Try combining stone, andesite and granite below an iron ingot to make a stonecutter. Solid stones also work in computers and repeaters. For pistons and levers, use the stone crafting materials shown in EMI.",
        -3.75, 4.5, "materials", "stonecutter", 20, "iron_ingot*2", section=HOME)
    add("controls", "Controls & Keybinds", "Getting started • Clean 60% & full keyboard layout",
        "Combat keys use plain letters or Left Alt only (never Shift or Ctrl) so sprinting and sneaking never trigger abilities: R Dodge Roll, G / Alt+G Simply Swords weapon abilities, V Cast Iron’s spell (Alt+V wheel, Alt+1..5 quick cast), X / [ / ] / ; Ars Nouveau spells & book, Z / ' / , armour abilities, and C Zoom.|"
        "Out-of-combat tools group into Shift / Ctrl / Alt families on one base key: B Bags & Satchels, H Accessories & HUD, J Quests / Teams / Claims, K Skills / Knowledge of Death / Apotheosis, M World Map & Minimap, N Waypoints, I Mekanism Modes, O AE2 & Shaders, U Relics & Artifacts, Y Draconic, and \\ Oritech Implants.|"
        "Raw-key mods (Ars Nouveau, Cataclysm, Oritech) stay on plain keys. Open Options -> Controls -> Key Binds in-game to rebind anything or assign rare keys left unbound by default (see docs/KEYBINDS.md for the full reference).",
        0, -2.5, "welcome", {"type": "checkmark"}, 10, "torch*8", section=HOME,
        icon="minecraft:writable_book", shape="square")
    add("backpack", "Pack your gear", "Getting started • Storage",
        "Craft a backpack before your first dungeon. Lootr gives each player a separate chest inventory.",
        0, -5, "welcome", "sophisticatedbackpacks:backpack", 20, "leather*3", section=HOME)
    add("relic_training", "Relic training", "Optional • Hunt supplies",
        "Collect a Relic Experience Bottle. Claim it before spending it on a relic. A Frostmaw crystal can make eight bottles.",
        -3.75, -2, "intro", "relics:relic_experience_bottle", 25, "lapis_lazuli*4", section=HUNTS)
    add("compasses", "Chart the frontier", "Getting started • Navigation",
        "Use Nature’s Compass to find biomes. Share dangerous locations with your party and mark them on Xaero’s map.",
        0, 5, "welcome", "naturescompass:naturescompass", 20, "paper*12", section=HOME)

    def visit(key, title, detail, dimension, icon, x, y, deps, xp, gift):
        add(key, title, "Campaign • Visit this dimension", detail, x, y, deps,
            {"type": "dimension", "dimension": dimension}, xp, gift, icon=icon,
            shape="hexagon", size=1.25, minimum=1 if " " in deps else 0)

    add("t1_key", "The Twilight Key", "Campaign • Forest route",
        "Combine a T1 trophy, a T1 catalyst, a diamond and two ender pearls. Drop the key in a Twilight portal pool.",
        4, -3, "welcome", "vyx:twilight_key", 60, "cooked_beef*4")
    visit("t1_tf_dim", "Twilight Forest", "Hunt the Naga and Lich. Bring back Fiery Ingots or Carminite for the next portals.",
          "twilightforest:twilight_forest", "twilightforest:naga_scale", 7, -3, "t1_key", 90, "arrow*16")
    add("t2_tf_climax", "Fire in the marsh", "Twilight • Optional",
        "Hunt the Hydra. Save Fiery Ingots for EvilCraft and the Hydra Trophy for Powah.",
        9.5, -4.5, "t1_tf_dim", "twilightforest:fiery_ingot", 120, "gold_ingot*4")
    visit("t2_nether", "The Nether", "Bring back Netherite Scrap for the realm slot and a Blazing Eye for the trophy slot.",
          "minecraft:the_nether", "minecraft:blaze_rod", 7, 0, "welcome", 90, "cobblestone*32")
    visit("t2_aether", "Aether and Deep Aether", "Light a glowstone frame with water. Collect Zanite, Gravitite and Skyjade for aircraft, AE2 and Iron’s spells.",
          "aether:the_aether", "aether:enchanted_gravitite", 7, 3, "welcome", 90, "water_bucket")
    add("aether_trophy", "Skyjade for the workshop", "Aether • Optional",
        "Collect Skyjade in the Deep Aether biomes. Pair it with a Medal of Honor and blank rune for three Upgrade Orbs.",
        9.5, 4.5, "t2_aether", "deep_aether:skyjade", 95, "golden_carrot*4")
    # The actual End portal checks the eyes. No particular eye should gate the book.
    add("routes", "Choose your next realm", "Campaign • Any one of the three first realms",
        "For the Undergarden or Eternal Starlight, combine four T2 realm materials, a T2 trophy and a T2 catalyst with the ingredients shown in EMI.|"
        "For the Otherside, take a Heart of the Deep to the Ancient City portal. A Warden can drop one. The backup recipe uses T3 materials.|"
        "You can also go straight to the End. Collect 12 different End Remastered Eyes. Eight have extra crafting recipes, so look for the others in structures or on hunts.",
        10, 0, "t1_tf_dim t2_nether t2_aether", {"type": "checkmark"}, 10, "torch*12",
        icon="endrem:magical_eye", minimum=1, shape="hexagon", size=1.4)
    add("t3_ug_cat", "Undergarden Catalyst", "Campaign • Deep mines",
        "Use gold and a diamond with the shared T2 ingredients. Activate a stone brick portal.",
        13, -3, "routes", "undergarden:catalyst", 100, "ladder*16")
    visit("t3_ug_dim", "The Undergarden", "Collect Cloggrum for prediction matrices, Froststeel for blades, and Utherium for Core 4.",
          "undergarden:undergarden", "undergarden:forgotten_ingot", 16, -3, "t3_ug_cat", 150, "torch*32")
    add("t3_es_eye", "Seeking Eye", "Campaign • Starlight",
        "Add amethyst and an Eye of Ender to the shared T2 ingredients. Follow the Seeking Eye to a portal.",
        13, 3, "routes", "eternal_starlight:seeking_eye", 100, "cooked_salmon*6")
    visit("t3_es_dim", "Eternal Starlight", "Bring Aethersent home for Powah and Thaumaturge. Thermal springstone powers the Ars Energistique shortcut.",
          "eternal_starlight:starlight", "eternal_starlight:aethersent_ingot", 16, 3, "t3_es_eye", 150, "amethyst_shard*12")
    add("t4_heart", "Heart of the Deep", "Campaign • Warden route",
        "Take the Heart from a Warden or craft one with a T3 trophy, realm materials, catalyst, sculk catalyst and echo shards.",
        13, -1, "routes", "deeperdarker:heart_of_the_deep", 160, "white_wool*24")
    visit("t4_otherside", "The Otherside", "Look for reinforced echo shards for pewter and manuscripts. Save soul crystals for Marid Essence.",
          "deeperdarker:otherside", "deeperdarker:reinforced_echo_shard", 16, -1, "t4_heart", 200, "golden_carrot*8")
    visit("t4_end", "The End", "Fill the portal with any 12 distinct End Remastered Eyes. Collect dragon breath and Enderscape Nebulite.",
          "minecraft:the_end", "enderscape:nebulite", 16, 1, "routes", 220, "ender_pearl*6")
    add("t5_rocket_station", "Rocket Station", "Campaign • End or Otherside",
        "Use a T4 trophy, two T4 realm materials, a T4 catalyst, steel and a crafting table. Prepare oxygen and a safe return before launching.",
        19, 0, "t4_end t4_otherside", "stellaris:rocket_station", 260, "iron_block*2", minimum=1, shape="hexagon")
    visit("t5_moon", "Moon landing", "Collect Desh. Your first space metals open Wyvern crafting. Continue to Mars or turn back to build a fusion workshop.",
          "stellaris:moon", "stellaris:desh_ingot", 22, 0, "t5_rocket_station", 300, "redstone_block*4")
    visit("t5_mars", "The red frontier", "Expand your mining network beyond the Moon. Keep Heavy Metal for Godforged Pearls.",
          "stellaris:mars", "stellaris:corronium_ingot", 25, -2, "t5_moon", 350, "gold_block*2")
    add("t5_draconic", "Awaken the forge", "Campaign • Fusion",
        "Use space metals and a T4 trophy for the Wyvern Core. Add a second trophy and T4 realm materials to make the Fusion Crafting Core.",
        25, 2, "t5_moon", "draconicevolution:crafting_core", 400, "experience_bottle*24", shape="hexagon")
    add("t5_chaos", "The Chaos Guardian", "Finale • Mars or fusion",
        "After Mars or fusion, enter the End even if you took the Otherside route to space. Prepare reliable flight, charged gear, ranged damage and a return plan. Mark a safe point well away from the Chaos Island.|Break the Guardian’s crystal defenses and defeat it. Mine the exposed Chaos Crystal at the island center and escape the implosion. Hold a Chaos Shard for team credit. Once Master Hunter (all 36 boss hunts) is also complete, check Champions of Vyx-Craft on the Campaign Map.",
        28, 0, "t5_draconic t5_mars", "draconicevolution:chaos_shard", 1000, "beacon", minimum=1, shape="hexagon", size=1.6)

    # Keep the original identities when moving hunts to their own chapter.
    total_hunts = len(BOUNTIES)
    add("intro", "The hunt board", f"Victory pillar • Open all {total_hunts} boss contracts",
        f"Check here before your first fight. All {total_hunts} boss contracts open together. Read each target carefully. The Warden and Ender Dragon require kills. Hold the other {total_hunts - 2} trophies before using them.|"
        "Mark dangerous lairs and come back with better gear. Difficulty estimates and crafting tiers can differ. Complete all six rows and check Master Hunter here — required alongside The Chaos Guardian to claim Champions of Vyx-Craft.",
        0, -9.0, "welcome", {"type": "checkmark"}, 5, "arrow*8", section=HUNTS,
        icon="minecraft:crossbow", shape="hexagon", size=1.3)
    boss_tier_map = {
        "b_fire_dragon": 2, "b_wither": 2, "b_ignis": 4, "b_ender_guardian": 4,
        "b_valkyrie_queen": 1, "b_sun_spirit": 1, "b_ur_ghast": 1, "b_snow_queen": 1,
        "b_sandworm": 1, "b_kraken": 1, "b_lord_pumpkinhead": 1, "b_krampus": 1,
        "b_underworld_knight": 2, "b_withered_abomination": 2, "b_scylla": 2,
    }
    for i, (key, (name, item, note)) in enumerate(BOUNTIES.items()):
        row, col = divmod(i, 6)
        kill = key in ("b_warden", "b_dragon")
        icon = {"b_warden": "minecraft:sculk_shrieker", "b_dragon": "minecraft:dragon_head"}.get(key)
        target = {"type": "kill", "entity": item, "value": 1} if kill else item
        level = boss_tier_map.get(key, min(4, i // 6))
        gift = ("farmersdelight:chicken_sandwich*2", "golden_carrot*6", "experience_bottle*8",
                "golden_apple*2", "diamond*3")[level]
        section = HUNTS + "_revised" if key in {"b_yeti", "b_eots", "b_ender_guardian"} else HUNTS
        add(key, name, f"Hunt {i+1}/{total_hunts} • " + ("Defeat the boss" if kill else "Hold the trophy"), note,
            (col - 2.5) * 2.5, (row - 2.5) * 2.5, "intro", target,
            (50, 90, 145, 230, 340)[level], gift, section=section, icon=icon,
            shape="diamond", hide=True)
    add("master_hunter", "Master Hunter", f"Victory pillar • All {total_hunts} boss contracts",
        f"Check this after all {total_hunts} boss contracts. If one is missing, look for an unfinished diamond and check its exact trophy or kill requirement.|"
        "Once you have also defeated The Chaos Guardian on the Campaign Map, check Champions of Vyx-Craft to claim victory.",
        0, 9.0, " ".join(BOUNTIES), {"type": "checkmark"}, 1000, "beacon",
        icon="minecraft:dragon_head", shape="hexagon", size=1.6, hide=True)
    add("victory", "Champions of Vyx-Craft", f"Victory • All {total_hunts} Bosses AND Chaos Guardian",
        f"True mastery of Vyx-Craft requires conquering BOTH pillars: finish all {total_hunts} boss contracts (Master Hunter on the Hunt Board) AND defeat The Chaos Guardian in the End (Chaos Shard on the right of this map).|"
        "Check this box once your team has conquered every boss and the Chaos Guardian. Display the dragon head above your base — each teammate claims their own reward, and your worlds remain open.",
        0, 2.5, "t5_chaos master_hunter", {"type": "checkmark"}, 500, "dragon_head",
        icon="minecraft:nether_star", shape="hexagon", size=1.65, hide=True)

    def path_key(n, key):
        return f"{n}/{key}"

    for dx, dy, name, material, guide, rows in WINGS:
        hub = "hub_" + str(rows[0])
        names = " • ".join(PATHS[n][1] for n in rows)
        add(hub, name, "Three open paths", names + "|Start with any of the three hexagons. Follow a row outward for its five milestones. Nearby circles are optional.|"
            "Diamonds between paths need both connected milestones and the displayed batch. You can use the recipes before accepting the quests.",
            dx * 2.75, dy * 14, "welcome", material, 10, guide, section=HOME, shape="gear", size=1.45)
        for row, n in enumerate(rows):
            slug, path, entries = PATHS[n]
            for key, (items, title, note) in entries.items():
                stage = int(key[-1])
                core = key.startswith("f")
                x = dx * (6.5 + (stage - 1) * 3.25)
                y = dy * (8 + row * 6)
                if core:
                    prev = hub if stage == 1 else path_key(n, f"f{stage - 1}")
                    xp = (25, 55, 100, 170, 300)[stage - 1]
                    gift = SUPPLIES[n].split()[stage - 1]
                    sub = f"{path} • {stage}/5"
                    if stage == 1:
                        title = path
                else:
                    prev = path_key(n, f"f{stage}")
                    x += dx * 1.375
                    y += -1.625 if key[-2] == "u" else 1.625
                    sub = f"{path} • Optional"
                    xp = 10 * stage
                    gift = ("farmersdelight:apple_pie_slice*2", "cooked_beef*3", "lapis_lazuli*5",
                            "experience_bottle*4", "golden_carrot*5")[stage - 1]
                identity = slug + "_shared" if core and stage in REVISED.get(n, ()) else slug
                add(path_key(n, key), title, sub, note, x, y, prev, items, xp, gift, section=identity,
                    shape="hexagon" if core else "circle", size=(1.4 if stage == 5 else 1.15) if core else 0.9)

    for a, b, stage, title, output, count, materials, note in PROJECTS:
        left, right = [path_key(n, f"f{stage}") for n in (a, b)]
        x, y = quests[left]["x"], (quests[left]["y"] + quests[right]["y"]) / 2
        add(f"joint_{a}_{b}", title, f"{PATHS[a][1]} + {PATHS[b][1]}",
            f"{note}|Check EMI for the shapeless batch recipe. Collect {count} at once by any method. The quest leaves the batch in your inventory.",
            x, y, f"{left} {right}", f"{output}*{count}", 95 if stage == 1 else 150,
            "farmersdelight:steak_and_potatoes*2 experience_bottle*4", shape="diamond", size=1.3)

    # Build all branching guide, combat, and hunt trees.
    groups = {HUNTS: ["intro", *BOUNTIES, "master_hunter"]}
    guide_titles = {}
    for tree in ALL_TREES:
        slug = tree["slug"]
        title = tree["title"]
        group = "guide_" + slug
        groups[group] = []
        for q in tree["quests"]:
            key = group + "/" + q["id"]
            dep_keys = [group + "/" + d for d in q.get("deps", [])]
            deps_str = " ".join(dep_keys) if dep_keys else "welcome"
            shape = q.get("shape", "circle")
            size = 1.35 if (shape == "hexagon" and not q.get("deps")) else (1.2 if shape == "hexagon" else 1.0)
            note = "|".join(q["desc"])
            add(key, q["title"], q["subtitle"], note, q["x"], q["y"], deps_str,
                q["item"], q["xp"], q["reward"], section=group,
                icon=q.get("icon"), shape=shape, size=size, hide=q.get("hide", False))
            groups[group].append(key)
            if isinstance(q["item"], str):
                first_item = q["item"].split()[0].partition("*")[0]
                if ":" not in first_item:
                    first_item = "minecraft:" + first_item
                guide_titles.setdefault(first_item, title)

    for key, deps in refs.items():
        q = quests[key]
        if deps:
            q["dependencies"] = [quests[d]["id"] for d in deps]
        if key.split("/")[0].isdigit():
            tabs = {guide_titles[t["item"]["id"]] for t in q["tasks"] if t["item"]["id"] in guide_titles}
            if tabs:
                lang["quest." + q["id"] + ".quest_desc"].append("For step-by-step instructions, see " + " and ".join(sorted(tabs)) + ".")

    group_ids = {}
    chapter_groups_data = []
    for gkey, gtitle in CHAPTER_GROUPS:
        gid = uid("chapter_group:" + gkey)
        group_ids[gkey] = gid
        lang[f"chapter_group.{gid}.title"] = gtitle
        chapter_groups_data.append({"id": gid, "title": gtitle})

    def chapter(filename, title, icon, keys, order, group_key="core"):
        cid = uid("chapter:" + filename)
        lang[f"chapter.{cid}.title"] = title
        return dict(id=cid, filename=filename, group=group_ids[group_key], icon={"id": icon},
                    autofocus_id=quests[keys[0]]["id"], default_quest_shape="circle",
                    default_hide_dependency_lines=False, order_index=order,
                    quest_links=[], quests=[quests[key] for key in keys])

    def link(key, x, y, origin=""):
        return dict(id=uid("link:" + origin + key), linked_quest=quests[key]["id"], x=float(x), y=float(y),
                    shape="hexagon", size=1.3, hide_dependency_lines=True)

    separate = {key for keys in groups.values() for key in keys}
    main = chapter(CAMPAIGN, "Campaign Map", "vyx:twilight_key",
                   [k for k in quests if k not in separate], 0, "core")
    board = chapter(HUNTS, "Hunt Board", "minecraft:crossbow", groups[HUNTS], 1, "core")
    main["quest_links"] = [link("intro", -3.75, 0), link("master_hunter", -7, 0)]
    board["quest_links"] = [link("welcome", -3, -9.0), link("victory", 3, 9.0)]
    chapters = [main, board]
    # Order chapters grouped cleanly by CHAPTER_GROUPS order
    group_order = {gk: idx for idx, (gk, _) in enumerate(CHAPTER_GROUPS)}
    ordered_trees = sorted(ALL_TREES, key=lambda t: group_order[t["group"]])
    for order, tree in enumerate(ordered_trees, 2):
        name = "guide_" + tree["slug"]
        guide = chapter(name, tree["title"], tree["icon"], groups[name], order, tree["group"])
        guide["quest_links"] = [link("welcome", -3.0, 0.0, name + ":")]
        chapters.append(guide)
    return chapters, lang, chapter_groups_data


def snbt(value, depth=0):
    indent = "\t" * depth
    if isinstance(value, (dict, list)):
        if isinstance(value, dict):
            start, end = "{", "}"
            lines = [f"{k}: {snbt(v, depth + 1)}" for k, v in value.items()]
        else:
            start, end = "[", "]"
            lines = [snbt(v, depth + 1) for v in value]
        if not lines or (sum(map(len, lines)) < 64 and all("\n" not in s for s in lines)):
            return start + " " + ", ".join(lines) + " " + end
        return start + "\n" + "".join(indent + "\t" + s + "\n" for s in lines) + indent + end
    if isinstance(value, float):
        return f"{value}d"
    return json.dumps(value, ensure_ascii=False)


def ftb_escape(value):
    """Escape literal '&' as '\\&' for FTB Library's TextComponentParser."""
    if isinstance(value, str):
        return re.sub(r"(?<!\\)&", r"\\&", value)
    if isinstance(value, list):
        return [ftb_escape(v) for v in value]
    if isinstance(value, dict):
        return {k: ftb_escape(v) for k, v in value.items()}
    return value


def render():
    chapters, lang, chapter_groups = build()
    safe_lang = ftb_escape(lang)
    safe_groups = [{"id": grp["id"], "title": ftb_escape(grp["title"])} for grp in chapter_groups]
    data = dict(version=13, default_autoclaim_rewards="disabled", default_consume_items=False,
                default_quest_disable_jei=False, default_quest_shape="circle", default_reward_team=False,
                detection_delay=20, drop_book_on_death=False, drop_loot_crates=False, emergency_items_cooldown=300,
                grid_scale=0.5, icon={"id": "vyx:tier_5_catalyst"}, lock_message="", fallback_locale="en_us",
                loot_crate_no_drop=dict(boss=0, monster=600, passive=4000), pause_game=False,
                progression_mode="linear", show_lock_icons=True)
    js = ["// Generated by scripts/generate-quests.py from the shared quest map.",
          "// Recipes are available to solo players and teams regardless of quest progress.",
          "ServerEvents.recipes(event => {"]
    for a, b, _, title, output, count, inputs, _ in PROJECTS:
        js += [f"  // {title}", f"  event.shapeless('{count}x {output}', ["]
        js += [f"    '{item}'," for item in inputs.split()]
        js.append(f"  ]).id('vyx:joint_{a}_{b}')")
    return {BOOK / "data.snbt": snbt(data) + "\n",
            BOOK / "chapter_groups.snbt": snbt({"chapter_groups": safe_groups}) + "\n",
            **{BOOK / "chapters" / (c["filename"] + ".snbt"): snbt(c) + "\n" for c in chapters},
            BOOK / "lang/en_us.snbt": snbt(safe_lang) + "\n",
            ROOT / "kubejs/server_scripts/vyx_joint_projects.js": "\n".join(js + ["})", ""])}


if __name__ == "__main__":
    for file, contents in render().items():
        file.parent.mkdir(exist_ok=True, parents=True)
        file.write_text(contents, encoding="utf-8")
    # Retire only the old pack-generated chapters. Leave local additions alone.
    for name in [HOME, *(row[0] for row in PATHS.values()), *RETIRED_GUIDES]:
        (BOOK / f"chapters/{name}.snbt").unlink(missing_ok=True)
    chapters, _, groups = build()
    print(f"Generated one book with {len(chapters)} tabs across {len(groups)} groups and {sum(len(c['quests']) for c in chapters)} quests.")
