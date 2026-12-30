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
from hunt_notes import HUNTS as BOUNTIES, KILL_ICONS, OPTIONAL_TIERS, STORY_TIERS
from paths.registry import HYBRIDS, KEYSTONES, MAIN_PATHS, SPECIAL

HERE = Path(__file__).resolve().parent


def load_trees(folder, pattern):
    out = []
    for file in sorted((HERE / folder).glob(pattern)):
        out += runpy.run_path(str(file))["TREES"]
    return out


CHAPTER_GROUPS = [
    ("core", "Campaign & Hunts"),
    ("main", "The Five Paths"),
    ("hybrids", "Advanced Specializations"),
    ("engineering", "Mods • Technology"),
    ("transport", "Mods • Vehicles & Create"),
    ("magic", "Mods • Magic"),
    ("dark", "Mods • Dark Arts"),
    ("rpg", "Mods • Combat & Gear"),
    ("realms", "Mods • Worlds & Life"),
    ("endgame", "Mods • Endgame & Cosmos"),
]

PATH_TREES = load_trees("paths", "path_*.py")
# Old page slugs remain valid link targets and save seeds.
BRANCHES = {p["slug"]: p for p in PATH_TREES if p["slug"].removeprefix("path_") in SPECIAL}


def merge_branches(tree):
    """Translate each branch as a unit, keeping its dependencies and original FTB seeds.

    A few internal joins use hide to suppress crossing lines. Each branch stays
    visibly connected to the trunk, and all prerequisite checks still apply.
    """
    quests = list(tree["quests"])
    links = []
    same_page = {"path_" + spec for spec, *_ in tree["branches"]} | {tree["slug"]}
    seen_targets = set()
    for spec, anchor, dx, dy in tree["branches"]:
        slug = "path_" + spec
        branch = BRANCHES[slug]
        for i, q in enumerate(branch["quests"]):
            deps = [slug + "/" + dep for dep in q["deps"]] or [anchor]
            quests.append(dict(q, id=slug + "/" + q["id"], deps=deps,
                               title=q["title"] if i else f"{branch['title']} • {q['title']}",
                               x=dx + q["x"], y=dy + q["y"],
                               legacy=q.get("legacy", f"guide_{slug}:{q['id']}")))
        for hop in branch["links"]:
            target = hop["to"]
            if target in same_page or target in seen_targets:
                continue
            seen_targets.add(target)
            links.append(dict(hop, x=dx + hop["x"], y=dy + hop["y"], origin=slug))
        # The outermost column of each zone is reserved for that branch's Crests.
        right = dx + max(n["x"] for n in branch["quests"] + branch["links"]) + 2.5
        combos = [name for name, data in HYBRIDS.items() if spec in data[1:3]]
        for i, name in enumerate(combos):
            target = "hybrid_" + name
            if target in seen_targets:
                continue
            seen_targets.add(target)
            links.append(dict(to=target, x=right, y=dy + 2.5 * (i - (len(combos) - 1) / 2),
                              origin=slug))
    return dict(tree, quests=quests, links=links)


ALL_TREES = [merge_branches(t) if "branches" in t else t for t in PATH_TREES if t["slug"] not in BRANCHES]
ALL_TREES += load_trees("trees", "tree_*.py")


def cross_links():
    """Return links from mod guides to the specific branches and Crest pages using them."""
    pages = {t["slug"]: t for t in ALL_TREES}
    extra = {slug: [] for slug in pages}
    for page in PATH_TREES:
        for hop in page.get("links", []):
            if not hop["to"].startswith(("path_", "main_", "hybrid_")):
                extra[hop["to"]].append(page["slug"])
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
    *("guide_path_" + slug for slug in SPECIAL),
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
            tasks = [target.copy()]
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

    add("welcome", "Welcome to Vyx-Craft", "Start here • 15 Story Bosses and the Chaos Guardian",
        "Check here, then open the Hunt Board before your first fight. Complete the 15 rounded squares and check Story Champion. The 27 diamonds are optional and count toward Master Hunter.|"
        "Follow the Campaign Map to the Stellaris Moon. Visit Mars or build the Fusion Crafting Core, defeat the Chaos Guardian in the End and hold a Chaos Shard. With both victories, claim Champions of Vyx-Craft here.|"
        "Explore The Five Paths and the mod guides freely. Hold quest items before spending them.",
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
        "Progression runs across five tiers (T1–T5) linked by craftable Tier Catalysts (check EMI for solo and multi-path recipes). Cross-mod or teammate elemental hits trigger Elemental Resonance combos.|"
        "Follow a Crest link at the end of a branch to an Advanced Specialization. Combine two Specializations from different paths, forge the Crest and right-click it to attune. Only one Crest can be active. Boss kills trigger Boss Echoes that feed the mod gear you carry, and 15 optional Ascendants wait on their own ladder.|"
        "Dimensional Surges strike visited realms, plus a 1 in 8 Blood Moon chance each Overworld night after day 3. Sleep to end a Blood Moon, or run /vyxsurge off to opt out.",
        -5.0, -5, "welcome", {"type": "checkmark"}, 15, "experience_bottle*4 torch*8", section=HOME,
        icon="vyx:tier_1_catalyst", shape="square")
    add("relic_training", "Relic training", "Optional • Hunt supplies",
        "Collect a Relic Experience Bottle. Claim it before spending it on a relic. A Frostmaw crystal can make eight bottles.",
        3, -11, "intro", "relics:relic_experience_bottle", 25, "lapis_lazuli*4", section=HUNTS)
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
    add("t5_chaos", "The Chaos Guardian", "Victory pillar • Hold a Chaos Shard after Mars or fusion",
        "After Mars or fusion, enter the End even if you took the Otherside route to space. Bring reliable flight, charged gear and a ranged weapon. Mark a safe return point well away from the Chaos Island.|"
        "Break the Guardian’s crystal defenses and defeat it. Mine the Chaos Crystal at the island center and escape the implosion. Hold a Chaos Shard for team credit.|"
        "Claim Story Champion for the 15 Main Story Bosses, then check Champions of Vyx-Craft. The other 27 hunts are optional.",
        28, 0, "t5_draconic t5_mars", "draconicevolution:chaos_shard", 1000, "beacon", minimum=1, shape="hexagon", size=1.6)

    add("intro", "The Hunt Board", "15 Main Story Bosses • 27 optional hunts",
        "Check here to open all 42 contracts at once. The three rows of rounded squares above Story Champion are the 15 Main Story Bosses. Complete them in any order. Check each contract for a kill or a trophy to hold before spending it.|"
        "Claim Story Champion and defeat the Chaos Guardian on the Campaign Map to win. Story tiers suggest an order and can differ from combat difficulty.|"
        "The 27 diamonds below are optional. Many supply gear or materials for specific Specializations. Finish all 42 contracts for the Master Hunter badge.",
        0, -11, "welcome", {"type": "checkmark"}, 5, "arrow*8", section=HUNTS,
        icon="minecraft:crossbow", shape="hexagon", size=1.3)

    def contracts(tiers, story):
        keys = []
        columns, top = (5, -8) if story else (9, 3)
        for tier, row_keys in enumerate(tiers, 1):
            for key in row_keys:
                name, item, note = BOUNTIES[key]
                row, col = divmod(len(keys), columns)
                keys.append(key)
                icon = KILL_ICONS.get(key)
                target = {"type": "kill", "entity": item, "value": 1} if icon else item
                label = f"Story Boss {len(keys)}/15" if story else "Optional Hunt"
                subtitle = f"{label} • T{tier} • " + ("Defeat the boss" if icon else "Hold the trophy")
                gift = ("farmersdelight:chicken_sandwich*2", "golden_carrot*6", "experience_bottle*8",
                        "golden_apple*2", "diamond*3")[tier - 1]
                # These three contracts received replacement IDs in an earlier release.
                section = HUNTS + "_revised" if key in {"b_yeti", "b_eots", "b_ender_guardian"} else HUNTS
                add(key, name, subtitle, note, (col - (columns - 1) / 2) * 2.5, top + row * 2.5,
                    "intro", target, (50, 90, 145, 230, 340)[tier - 1], gift, section=section,
                    icon=icon, shape="rsquare" if story else "diamond", hide=True)
        return keys

    story = contracts(STORY_TIERS, True)
    optional = contracts(OPTIONAL_TIERS, False)
    add("story_champion", "Story Champion", "Victory pillar • All 15 Main Story Bosses",
        "Check here once all 15 rounded squares above are complete. Follow the link to the Campaign Map and defeat the Chaos Guardian if you still need a Chaos Shard.|"
        "Claim Champions of Vyx-Craft when both pillars are complete. The 27 diamonds below are optional hunts for Master Hunter.",
        0, 0, " ".join(story), {"type": "checkmark"}, 500, "golden_apple*4", section=HUNTS,
        icon="minecraft:golden_helmet", shape="hexagon", size=1.5, hide=True)
    # Master Hunter keeps its original Campaign seed even though it appears on the Hunt Board.
    add("master_hunter", "Master Hunter", "Optional • 100% Hunt Board completion",
        "Complete all 42 contracts to earn this badge. Check the 15 rounded squares and 27 diamonds for any missing kills or trophies.|"
        "You can claim Champions of Vyx-Craft with Story Champion and the Chaos Guardian alone. Return for this challenge whenever your team is ready.",
        0, 11, " ".join(BOUNTIES), {"type": "checkmark"}, 1000, "beacon",
        icon="minecraft:dragon_head", shape="hexagon", size=1.6, hide=True)
    add("victory", "Champions of Vyx-Craft", "Victory • Story Champion and the Chaos Guardian",
        "Claim Story Champion on the Hunt Board for all 15 Main Story Bosses. Defeat the Chaos Guardian in the End and hold a Chaos Shard to complete the Campaign Map.|"
        "Check here to win and display the dragon head above your base. Your world stays open for the 27 optional hunts and the Master Hunter badge.",
        0, 2.5, "t5_chaos story_champion", {"type": "checkmark"}, 500, "dragon_head",
        icon="minecraft:nether_star", shape="hexagon", size=1.65, hide=True)

    groups = {HUNTS: ["intro", *story, "story_champion", *optional, "master_hunter"]}
    for tree in ALL_TREES:
        slug = tree["slug"]
        group = "guide_" + slug
        groups[group] = []
        for q in tree["quests"]:
            key = group + "/" + q["id"]
            dep_keys = [group + "/" + d for d in q.get("deps", [])]
            deps_str = " ".join(dep_keys) if dep_keys else "welcome"
            shape = q.get("shape", "circle")
            size = 1.35 if (shape == "hexagon" and not q.get("deps")) else (1.2 if shape == "hexagon" else 1.0)
            paragraphs = q["desc"]
            # Keep the two mod-guide references to the campaign in sync with this book.
            if slug == "wild_hunts" and q["id"] == "wh_intro":
                paragraphs = ["Open all 44 Wild Hunts here. These extra hunts run from Tier 1 to Tier 5 "
                              "and do not count toward the 42 Hunt Board contracts.", *paragraphs[1:]]
            if slug == "fusion" and q["id"] == "de_grand_convergence":
                paragraphs = [*paragraphs[:-1], "Claim Story Champion for the 15 Main Story Bosses, then "
                              "return to the Campaign Map with a Chaos Shard for Champions of Vyx-Craft."]
            note = "|".join(paragraphs)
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

    def link(key, x, y, origin="", legacy_key=None):
        return dict(id=uid("link:" + origin + (legacy_key or key)), linked_quest=quests[key]["id"], x=float(x), y=float(y),
                    shape="hexagon", size=1.3, hide_dependency_lines=True)

    separate = {key for keys in groups.values() for key in keys}
    main = chapter(CAMPAIGN, "Campaign Map", "vyx:twilight_key",
                   [k for k in quests if k not in separate], 0, "core")
    board = chapter(HUNTS, "Hunt Board", "minecraft:crossbow", groups[HUNTS], 1, "core")
    main["quest_links"] = [
        link("intro", -3.75, 0),
        link("story_champion", -7, 0),
        link(groups["guide_combat_mastery"][0], -7.5, -5.0, "main:"),
        link(groups["guide_path_crossroads"][0], -7.5, -2.5, "main:"),
        link(groups["guide_ascendants"][0], -5.0, -7.5, "main:"),
    ]
    board["quest_links"] = [link("welcome", -3, -11), link("victory", 3, 0)]
    chapters = [main, board]
    # Order chapters grouped cleanly by CHAPTER_GROUPS order
    group_order = {gk: idx for idx, (gk, _) in enumerate(CHAPTER_GROUPS)}
    # Crossroads joins the five paths, so it comes after them.
    ordered_trees = sorted(ALL_TREES, key=lambda t: (group_order[t["group"]], t["slug"] == "path_crossroads"))
    entries = {t["slug"]: groups["guide_" + t["slug"]][0] for t in ALL_TREES}
    old_entries = {}
    for spec, (parent, *_) in SPECIAL.items():
        slug = "path_" + spec
        root = BRANCHES[slug]["quests"][0]["id"]
        entries[slug] = f"guide_main_{parent}/{slug}/{root}"
        old_entries[slug] = f"guide_{slug}/{root}"
    more = cross_links()
    for order, tree in enumerate(ordered_trees, 2):
        name = "guide_" + tree["slug"]
        guide = chapter(name, tree["title"], tree["icon"], groups[name], order, tree["group"])
        guide["quest_links"] = [link("welcome", -3.0, 0.0, name + ":")]
        # Several branches can link to the same mod guide from different positions.
        for hop in tree.get("links", []) + more[tree["slug"]]:
            origin = "guide_" + hop.get("origin", tree["slug"]) + ":"
            target = hop["to"]
            guide["quest_links"].append(link(entries[target], hop["x"], hop["y"], origin, old_entries.get(target)))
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
    """Generate the player guide from the path and Crest registry."""
    out = ["# Vyx-Craft paths", "",
           "Generated by `scripts/generate-quests.py` from `scripts/paths/registry.py`.", "",
           f"Each of the **{len(MAIN_PATHS)} Main Paths** has six Specialization branches on the same page. "
           f"Explore any of the **{len(SPECIAL)} Specializations** and follow the Crest links at the ends of their branches "
           f"to discover **{len(HYBRIDS)} Advanced Specializations**.", ""]
    for slug, (title, tagline, specials) in MAIN_PATHS.items():
        out += [f"## {title}", "", tagline + ".", "", "| Specialization | Focus | Leads to |", "| :--- | :--- | :--- |"]
        for s_slug, s_title, focus, _ in specials:
            leads = ", ".join(h[0] for h in HYBRIDS.values() if s_slug in h[1:3])
            out.append(f"| **{s_title}** | {focus} | {leads} |")
        out.append("")
    out += ["## Advanced Specializations", "",
            "Combine two Specializations from different Main Paths. Follow their shared page to forge a Crest and right-click it to attune. You can have one Crest active at a time. Right-click it again to remove it.", "",
            "| Advanced Specialization | Joins | Play style | Always on | Trait |", "| :--- | :--- | :--- | :--- | :--- |"]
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
    crests = ["// Generated by scripts/generate-quests.py from the Advanced Specialization pages.",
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
