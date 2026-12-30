#!/usr/bin/env python3
"""Build the shared FTB Quests 2101 book, its English text, and the matching crafting projects."""
import hashlib
import json
import re
import runpy
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from quest_paths import PATHS
from hunt_notes import HUNTS as BOUNTIES
from paths.registry import HYBRIDS, KEYSTONES, MAIN_PATHS, SPECIAL

# Every tree_*.py (one page per mod or topic) and path_*.py (main and specialized paths) is a page.
HERE = Path(__file__).resolve().parent


def load_trees(folder, pattern):
    out = []
    for file in sorted((HERE / folder).glob(pattern)):
        out += runpy.run_path(str(file))["TREES"]
    return out


CHAPTER_GROUPS = [
    ("core", "Campaign & Hunts"),
    ("main", "The Five Paths"),
    *((f"p_{slug}", f"Paths • {title.removeprefix('The ')}") for slug, (title, _, _) in MAIN_PATHS.items()),
    ("hybrids", "Subspecializations"),
    ("engineering", "Mods • Technology"),
    ("transport", "Mods • Vehicles & Create"),
    ("magic", "Mods • Magic"),
    ("dark", "Mods • Dark Arts"),
    ("rpg", "Mods • Combat & Gear"),
    ("realms", "Mods • Worlds & Life"),
    ("endgame", "Mods • Endgame & Cosmos"),
]

ALL_TREES = load_trees("paths", "path_*.py") + load_trees("trees", "tree_*.py")

def cross_links():
    """Rows of jump links under each page: a path to its subspecializations, a mod page to the paths that use it."""
    pages = {t["slug"]: t for t in ALL_TREES}
    extra = {slug: [] for slug in pages}
    for slug, (_, a, b, *_) in HYBRIDS.items():
        if "hybrid_" + slug in pages:
            extra["path_" + a].append("hybrid_" + slug)
            extra["path_" + b].append("hybrid_" + slug)
    for slug, page in pages.items():
        if slug.startswith(("path_", "hybrid_")):
            for hop in page.get("links", []):
                if not hop["to"].startswith(("path_", "main_", "hybrid_")):
                    extra[hop["to"]].append(slug)
    out = {}
    for slug, targets in extra.items():
        page = pages[slug]
        have = {h["to"] for h in page.get("links", [])}
        targets = [t for t in dict.fromkeys(targets) if t not in have]
        nodes = page["quests"] + page.get("links", [])
        left, top = min(n["x"] for n in nodes), max(n["y"] for n in nodes) + 3
        out[slug] = [{"to": t, "x": left + 2.5 * (i % 8), "y": top + 2.5 * (i // 8)} for i, t in enumerate(targets)]
    return out


RETIRED_GUIDES = (
    "guide_silent_gear_combat",
    "guide_immersive_aircraft_flight",
    # Split into one page per mod.
    "guide_malum_evilcraft",
    "guide_dragons_mythos",
    "guide_relics_artifacts",
    "guide_powah_oritech_power",
    "guide_thaumaturge_arcanus",
)

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "config/ftbquests/quests"
CAMPAIGN = "00_main_campaign"
HUNTS = "00_boss_bounties"
HOME = "00_welcome"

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
            section=CAMPAIGN, icon=None, shape="circle", size=1.0, minimum=0, hide=False, legacy=None):
        # legacy: seed of the quest this one replaces, so finished progress carries over.
        seed = legacy or f"{section}:{key.split('/')[-1]}"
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
        "Check this box to begin. To win Vyx-Craft, defeat all 36 Hunt Board bosses AND the Chaos Guardian in the End, then claim Champions of Vyx-Craft below.|"
        "Campaign • Follow the hexagons right. Reach the Stellaris Moon, visit Mars or build the Fusion Crafting Core, then claim a Chaos Shard in the End.|"
        "Hunt Board • Open the Hunt Board tab, check The hunt board, complete all 36 contracts in any order, and check Master Hunter.|"
        "Paths & Mods • Explore The Five Paths or any mod page freely. Nothing locks you in. Hold items before spending them.",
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
    add("controls", "Controls: Combat & Magic", "Getting started • Plain & Left Alt combat layout",
        "Combat keys use plain letters or Left Alt only so sprinting and sneaking never misfire: R Dodge Roll, G / Alt+G Simply Swords abilities, C Zoom, Alt+C Slider Slam, Z / ' / , armor abilities.|"
        "Magic: V cast Iron's spell (Alt+V wheel, Alt+1..5 quick cast), X / [ / ] / ; Ars Nouveau slots, book & HUD, and Period (.) Goety Focus Wheel.|"
        "Factions: Alt+Q Vampire Feed or Werewolf Bite, Alt+E Vision or Leap, Alt+R Action Wheel, Shift+0 Select Skills (Vampirism Menu), and Ctrl+0 Vampirism Skill Screen.",
        0, -2.5, "welcome", {"type": "checkmark"}, 10, "torch*8", section=HOME,
        icon="minecraft:writable_book", shape="square")
    add("controls_tools", "Controls: Tools & Flight", "Getting started • Tool families & flight keys",
        "Flight & tech: Space Create Jetpack & Pneumatic Jet Boots, F6 Pneumatic Armor, Alt+` Ender IO Travel Staff, Ctrl+` Ad Astra Suit Flight, F8 Mobile Packages, F9 Physics Rotate (Shift Tracks, Ctrl Aero Cam, Alt Radar), F12 Steam 'n' Rails.|"
        "Shift / Ctrl / Alt tool families: B Bags, H Accessories & HUD, J Quests / Teams / Claims, K Skills / Tombstone / Apotheosis, M Map, N Waypoints, I / L Mekanism (Alt+I Module Tweaker), O AE2 & Shaders, U / P Relics & Artifacts, Y Draconic, \\ Oritech.|"
        "Rebind anything in Options -> Controls -> Key Binds, or see docs/KEYBINDS.md.",
        2.0, -2.5, "controls", {"type": "checkmark"}, 10, "torch*8", section=HOME,
        icon="minecraft:compass", shape="square")
    add("backpack", "Your Sovereign Pack", "Getting started • Starter backpack & loot",
        "Every player starts with an indestructible 120-slot Sovereign Pack (4x stacks, crafting grid, sleeping bag). Press B to open it.|"
        "Inside are your questbook, an Eccentric Tome holding all 26 mod guidebooks, compasses, Waystones, a Create wrench, goggles, and starter tools. Lootr chests give each player their own separate loot.",
        0, -5, "welcome", {"type": "checkmark"}, 20, "bread*4 torch*8", section=HOME,
        icon="sophisticatedbackpacks:netherite_backpack", shape="square")
    add("team_play", "Play as a team", "Getting started • Parties, claims & sleep",
        "Press Shift+J to open FTB Teams and create or join a party. Press Ctrl+J to open FTB Chunks to claim and chunk-load your base — claimed chunks also block Dimensional Surge waves.|"
        "Quest progress is shared across your team, while every player claims their own rewards. Everyone online in the Overworld must sleep to skip the night.|"
        "Campfire Feasts: right-click a lit campfire or stove with a cooked meal, then let friends sneak nearby within 30 seconds for a 10-minute Raid Meal buff. Waystone Contracts: sneak and right-click a Waystone with Warp Dust to start a 12-minute team job.",
        -2.5, -5, "welcome", {"type": "checkmark"}, 15, "cooked_beef*4 torch*8", section=HOME,
        icon="minecraft:red_bed", shape="square")
    add("world_systems", "How this world works", "Getting started • Pack systems overview",
        "Progression runs across five tiers (T1–T5) linked by Tier Catalysts (dropped by bosses or craftable as a backup in EMI). Cross-mod or teammate elemental hits trigger Elemental Resonance combos.|"
        "Finish a Subspecialization page and right-click its Crest to attune one passive build at a time. Boss kills trigger Boss Echoes that feed the mod gear you carry, and 15 optional Ascendants wait on their own ladder.|"
        "Dimensional Surges strike visited realms, plus a 1 in 8 Blood Moon chance each Overworld night after day 3. Sleep to end a Blood Moon, or run /vyxsurge off to opt out.",
        -5.0, -5, "welcome", {"type": "checkmark"}, 15, "experience_bottle*4 torch*8", section=HOME,
        icon="vyx:tier_1_catalyst", shape="square")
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
        "Needs a T4 trophy, two T4 realm materials, a T4 catalyst, steel, a crafting table, an Astral Sorcery Starmetal Ingot (there is a boss-route recipe if you skip Astral), and a Resonating Gem or Nether Star. Press R in EMI for the exact recipe.|"
        "This campaign counts the Stellaris Moon and Mars. Ad Astra has its own page as an optional second way to space. Prepare oxygen and a safe return before launching.",
        19, 0, "t4_end t4_otherside", "stellaris:rocket_station", 260, "iron_block*2", minimum=1, shape="hexagon")
    visit("t5_moon", "Moon landing", "Collect Desh. Your first space metals open Wyvern crafting. Continue to Mars or turn back to build a fusion workshop.",
          "stellaris:moon", "stellaris:desh_ingot", 22, 0, "t5_rocket_station", 300, "redstone_block*4")
    visit("t5_mars", "The red frontier", "Expand your mining network beyond the Moon. Keep Desh for Godforged Pearls.",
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

    # Build all branching guide, combat, and hunt trees.
    groups = {HUNTS: ["intro", *BOUNTIES, "master_hunter"]}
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
                icon=q.get("icon"), shape=shape, size=size, hide=q.get("hide", False),
                minimum=q.get("min", 0), legacy=q.get("legacy"))
            groups[group].append(key)

    for key, deps in refs.items():
        q = quests[key]
        if deps:
            q["dependencies"] = [quests[d]["id"] for d in deps]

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
    main["quest_links"] = [
        link("intro", -3.75, 0),
        link("master_hunter", -7, 0),
        link(groups["guide_combat_mastery"][0], -7.5, -5.0, "main:"),
        link(groups["guide_path_crossroads"][0], -7.5, -2.5, "main:"),
        link(groups["guide_ascendants"][0], -5.0, -7.5, "main:"),
    ]
    board["quest_links"] = [link("welcome", -3, -9.0), link("victory", 3, 9.0)]
    chapters = [main, board]
    # Order chapters grouped cleanly by CHAPTER_GROUPS order
    group_order = {gk: idx for idx, (gk, _) in enumerate(CHAPTER_GROUPS)}
    # Crossroads joins the five paths, so it comes after them.
    ordered_trees = sorted(ALL_TREES, key=lambda t: (group_order[t["group"]], t["slug"] == "path_crossroads"))
    more = cross_links()
    for order, tree in enumerate(ordered_trees, 2):
        name = "guide_" + tree["slug"]
        guide = chapter(name, tree["title"], tree["icon"], groups[name], order, tree["group"])
        guide["quest_links"] = [link("welcome", -3.0, 0.0, name + ":")]
        # Links jump to the first quest of another page: {"to": <page slug>, "x": .., "y": ..}
        for hop in tree.get("links", []) + more[tree["slug"]]:
            guide["quest_links"].append(link(groups["guide_" + hop["to"]][0], hop["x"], hop["y"], name + ":"))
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


def paths_doc():
    """docs/PATHS.md: every path, subspecialization and keystone, straight from the registry."""
    out = ["# Vyx-Craft paths", "",
           "Generated by `scripts/generate-quests.py` from `scripts/paths/registry.py`. Each entry has its own page in the questbook.", "",
           f"Pick one of **{len(MAIN_PATHS)} main paths**, specialize in any of **{len(SPECIAL)} specialized paths**, "
           f"then join two of them in one of **{len(HYBRIDS)} subspecializations**. Nothing is locked: you can follow several at once and change your mind.", ""]
    for slug, (title, tagline, specials) in MAIN_PATHS.items():
        out += [f"## {title}", "", tagline + ".", "", "| Specialized path | Focus | Leads to |", "| :--- | :--- | :--- |"]
        for s_slug, s_title, focus, _ in specials:
            leads = ", ".join(h[0] for h in HYBRIDS.values() if s_slug in h[1:3])
            out.append(f"| **{s_title}** | {focus} | {leads} |")
        out.append("")
    out += ["## Subspecializations", "",
            "Finish the page, craft its Crest and right-click it to attune. You can have one Crest active at a time. Right-click it again to remove it.", "",
            "| Subspecialization | Joins | Play style | Always on | Trait |", "| :--- | :--- | :--- | :--- | :--- |"]
    for title, a, b, style, bonus, trait in HYBRIDS.values():
        out.append(f"| **{title}** | {SPECIAL[a][1]} + {SPECIAL[b][1]} | {style} | {bonus} | {trait} |")
    out += ["", "## Keystones", "", "Each keystone is crafted from a pairing of mods, and late recipes of those mods need it. Check EMI for the recipe.", "",
            "| Keystone | Joins |", "| :--- | :--- |"]
    out += [f"| **{title}** | {mods} |" for title, mods in KEYSTONES.values()]
    return "\n".join(out) + "\n"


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
    crests = ["// Generated by scripts/generate-quests.py from the subspecialization pages.",
              "ServerEvents.recipes(event => {"]
    for tree in ALL_TREES:
        if tree["group"] == "hybrids":
            name = tree["slug"].removeprefix("hybrid_")
            crests += [f"  event.shapeless('vyx:crest_{name}', {json.dumps(tree['crest'])}).id('vyx:crest/{name}')"]
    return {BOOK / "data.snbt": snbt(data) + "\n",
            ROOT / "docs/PATHS.md": paths_doc(),
            ROOT / "kubejs/server_scripts/vyx_crest_recipes.js": "\n".join(crests + ["})", ""]),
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
