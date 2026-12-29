#!/usr/bin/env python3
"""Generates all 15 FTB Quests chapters for Vyx-Craft (NeoForge 1.21.1 / v2101):
  - Main Progression (3 chapters): Welcome, Main Campaign (Realms & World), Boss Bounties & Remembrances
  - 12 Dedicated Playstyle Questbooks (each with a highlighted Central Focus Spine + full mod-by-mod exploration tracks + synergy accelerators)

Deterministic 16-hex-char IDs ensure re-running never breaks existing saves.
"""
import hashlib
import json
import os

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
QUEST_DIR = os.path.join(REPO_ROOT, "config", "ftbquests", "quests")
CHAPTER_DIR = os.path.join(QUEST_DIR, "chapters")

# Allowlist of all jar-verified mod item IDs used across chapters (plus vanilla minecraft:* and vyx:*)
VERIFIED_EXTRA_CHECKS = [
    "/tmp/vyx_id_scan/catalog.json",
    "/tmp/vyx_new_bosses/new_boss_catalog.json",
]
VALID_MOD_ITEMS_BY_NS = {}
for path in VERIFIED_EXTRA_CHECKS:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for v in data.values():
            if isinstance(v, dict) and "items" in v:
                for item in v["items"]:
                    if ":" in item:
                        ns = item.split(":")[0]
                        VALID_MOD_ITEMS_BY_NS.setdefault(ns, set()).add(item)

VYX_ITEMS = {
    "vyx:twilight_key",
    "vyx:tier_1_catalyst",
    "vyx:tier_2_catalyst",
    "vyx:tier_3_catalyst",
    "vyx:tier_4_catalyst",
    "vyx:tier_5_catalyst",
}

SEEN_IDS = set()
CHECKED_ITEMS = 0


def qid(seed: str) -> str:
    h = hashlib.sha256(f"vyxcraft:{seed}".encode("utf-8")).hexdigest().upper()
    first = "1234567"[int(h[0], 16) % 7]
    out = first + h[1:16]
    assert out not in SEEN_IDS, f"Hash collision on {seed} -> {out}"
    SEEN_IDS.add(out)
    return out


def validate_item(item_id: str):
    global CHECKED_ITEMS
    ns = item_id.split(":")[0]
    if ns == "minecraft" or item_id in VYX_ITEMS:
        return
    CHECKED_ITEMS += 1
    if ns in VALID_MOD_ITEMS_BY_NS and item_id not in VALID_MOD_ITEMS_BY_NS[ns]:
        raise ValueError(f"INVALID ITEM ID in FTB Quests: {item_id}")


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def render_task(ch_slug: str, q_key: str, idx: int, task: dict) -> str:
    tid = qid(f"task:{ch_slug}:{q_key}:{idx}")
    ttype = task["type"]
    lines = ["\t\t\t\t{", f'\t\t\t\t\tid: "{tid}"']
    if ttype == "item":
        validate_item(task["item"])
        cnt = task.get("count", 1)
        lines.append(f'\t\t\t\t\titem: {{ count: {cnt}, id: "{task["item"]}" }}')
        if "title" in task:
            lines.append(f'\t\t\t\t\ttitle: "{esc(task["title"])}"')
        lines.append('\t\t\t\t\ttype: "item"')
    elif ttype == "dimension":
        lines.append(f'\t\t\t\t\tdimension: "{task["dimension"]}"')
        if "title" in task:
            lines.append(f'\t\t\t\t\ttitle: "{esc(task["title"])}"')
        lines.append('\t\t\t\t\ttype: "dimension"')
    elif ttype == "checkmark":
        if "title" in task:
            lines.append(f'\t\t\t\t\ttitle: "{esc(task["title"])}"')
        lines.append('\t\t\t\t\ttype: "checkmark"')
    else:
        raise ValueError(f"Unsupported task type: {ttype}")
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def render_reward(ch_slug: str, q_key: str, idx: int, reward: dict) -> str:
    rid = qid(f"reward:{ch_slug}:{q_key}:{idx}")
    rtype = reward["type"]
    lines = ["\t\t\t\t{", f'\t\t\t\t\tid: "{rid}"']
    if rtype == "xp":
        lines.append('\t\t\t\t\ttype: "xp"')
        lines.append(f'\t\t\t\t\txp: {reward["xp"]}')
    elif rtype == "item":
        validate_item(reward["item"])
        cnt = reward.get("count", 1)
        lines.append(f'\t\t\t\t\titem: {{ count: {cnt}, id: "{reward["item"]}" }}')
        lines.append('\t\t\t\t\ttype: "item"')
    else:
        raise ValueError(f"Unsupported reward type: {rtype}")
    lines.append("\t\t\t\t}")
    return "\n".join(lines)


def build_chapter_snbt(ch: dict, group_id_map: dict) -> str:
    slug = ch["filename"]
    cid = qid(f"chapter:{slug}")
    validate_item(ch["icon"])
    q_ids = {q["key"]: qid(f"quest:{slug}:{q['key']}") for q in ch["quests"]}

    quest_blocks = []
    for q in ch["quests"]:
        icon = q.get("icon")
        if icon:
            validate_item(icon)
        lines = ["\t\t{"]
        if q.get("deps"):
            dep_str = ", ".join(f'"{q_ids[d]}"' for d in q["deps"])
            lines.append(f"\t\t\tdependencies: [{dep_str}]")
        if q.get("desc"):
            lines.append("\t\t\tdescription: [")
            for dline in q["desc"]:
                lines.append(f'\t\t\t\t"{esc(dline)}"')
            lines.append("\t\t\t]")
        if icon:
            lines.append(f'\t\t\ticon: {{ id: "{icon}" }}')
        lines.append(f'\t\t\tid: "{q_ids[q["key"]]}"')
        if q.get("min_deps"):
            lines.append(f'\t\t\tmin_required_dependencies: {q["min_deps"]}')
        if q.get("rewards"):
            lines.append("\t\t\trewards: [")
            for idx, r in enumerate(q["rewards"]):
                lines.append(render_reward(slug, q["key"], idx, r))
            lines.append("\t\t\t]")
        if q.get("shape"):
            lines.append(f'\t\t\tshape: "{q["shape"]}"')
        if q.get("size"):
            lines.append(f'\t\t\tsize: {q["size"]:.1f}d')
        if q.get("subtitle"):
            lines.append(f'\t\t\tsubtitle: "{esc(q["subtitle"])}"')
        lines.append("\t\t\ttasks: [")
        for idx, t in enumerate(q["tasks"]):
            lines.append(render_task(slug, q["key"], idx, t))
        lines.append("\t\t\t]")
        lines.append(f'\t\t\ttitle: "{esc(q["title"])}"')
        lines.append(f'\t\t\tx: {q["x"]:.1f}d')
        lines.append(f'\t\t\ty: {q["y"]:.1f}d')
        lines.append("\t\t}")
        quest_blocks.append("\n".join(lines))

    quests_joined = "\n".join(quest_blocks)
    return (
        "{\n"
        '\tdefault_hide_dependency_lines: false\n'
        '\tdefault_quest_shape: "circle"\n'
        f'\tfilename: "{slug}"\n'
        f'\tgroup: "{group_id_map[ch["group"]]}"\n'
        f'\ticon: {{ id: "{ch["icon"]}" }}\n'
        f'\tid: "{cid}"\n'
        f'\torder_index: {ch["order"]}\n'
        '\tquest_links: [ ]\n'
        f'\tquests: [\n{quests_joined}\n\t]\n'
        f'\ttitle: "{esc(ch["title"])}"\n'
        "}\n"
    )


def item_q(key, title, subtitle, desc, item, x, y, deps=None, xp=100, shape=None, size=None, bonus_item=None, count=1, min_deps=None):
    rewards = [{"type": "xp", "xp": xp}]
    if bonus_item:
        rewards.append({"type": "item", "item": bonus_item, "count": 1})
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "icon": item,
        "x": x,
        "y": y,
        "deps": deps or [],
        "min_deps": min_deps,
        "shape": shape,
        "size": size,
        "tasks": [{"type": "item", "item": item, "count": count}],
        "rewards": rewards,
    }


def dim_q(key, title, subtitle, desc, dimension, icon, x, y, deps=None, xp=200, shape="hexagon", size=1.2, min_deps=None):
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "icon": icon,
        "x": x,
        "y": y,
        "deps": deps or [],
        "min_deps": min_deps,
        "shape": shape,
        "size": size,
        "tasks": [{"type": "dimension", "dimension": dimension, "title": title}],
        "rewards": [{"type": "xp", "xp": xp}],
    }


def check_q(key, title, subtitle, desc, icon, x, y, deps=None, xp=50, shape="rsquare", bonus_item=None, min_deps=None, size=None):
    rewards = [{"type": "xp", "xp": xp}]
    if bonus_item:
        rewards.append({"type": "item", "item": bonus_item, "count": 1})
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "icon": icon,
        "x": x,
        "y": y,
        "deps": deps or [],
        "min_deps": min_deps,
        "shape": shape,
        "size": size,
        "tasks": [{"type": "checkmark", "title": title}],
        "rewards": rewards,
    }


def make_playstyle_chapter(
    filename, group, order, title, icon, intro_desc, starter_book,
    spine,       # 5 tuples: (title, desc_list, item_id) -> Central Focus Spine (y=0, hexagons)
    upper_track, # 5 tuples: (title, desc_list, item_id) -> Mod Exploration Track A (y=-2.0)
    lower_track, # 5 tuples: (title, desc_list, item_id) -> Mod Exploration Track B (y=+2.0)
    synergies,   # 3 tuples: (title, desc_list, item_id) -> Optional Synergy / Cross-Lane Bridges (y=-3.5, +3.5, +3.5)
):
    """Creates a 19-quest Playstyle Questbook with a bold Central Focus Spine + full mod-by-mod exploration tracks."""
    xs = [-4.0, -2.0, 0.0, 2.0, 4.0]
    tier_labels = [
        "Tier 1 — Frontier",
        "Tier 2 — Sky & Fire",
        "Tier 3 — Under-Realms",
        "Tier 4 — Abyss & Void",
        "Tier 5 — Orbit & Chaos",
    ]
    xps = [100, 200, 350, 550, 900]

    quests = [
        check_q(
            "start", f"Path of the {title}", "Center Spine = Core Focus | Side Tracks = Explore Every Mod",
            intro_desc + [
                "Follow the large center hexagons for your core focus, or branch up/down anytime to explore every supporting mod in your roster.",
            ],
            icon, -6.5, 0.0, xp=50, shape="hexagon", bonus_item=starter_book
        )
    ]

    # Central Focus Spine (y = 0.0, hexagon milestones)
    for i, (qt, qd, qi) in enumerate(spine):
        dep = ["start"] if i == 0 else [f"f{i}"]
        quests.append(
            item_q(f"f{i+1}", qt, f"Core Focus · {tier_labels[i]}", qd, qi, xs[i], 0.0, dep, xp=xps[i], shape="hexagon", size=1.15)
        )

    # Upper Mod Exploration Track (y = -2.0, parallel branches off core spine)
    for i, (qt, qd, qi) in enumerate(upper_track):
        dep = ["start"] if i == 0 else [f"f{i}"]
        quests.append(
            item_q(f"u{i+1}", qt, f"Mod Track · {tier_labels[i]}", qd, qi, xs[i], -2.0, dep, xp=int(xps[i] * 0.8))
        )

    # Lower Mod Exploration Track (y = +2.0, parallel branches off core spine)
    for i, (qt, qd, qi) in enumerate(lower_track):
        dep = ["start"] if i == 0 else [f"f{i}"]
        quests.append(
            item_q(f"l{i+1}", qt, f"Mod Track · {tier_labels[i]}", qd, qi, xs[i], 2.0, dep, xp=int(xps[i] * 0.8))
        )

    # Synergy Accelerators + Cross-Playstyle Dip
    syn_coords = [(-1.0, -3.5, ["u2"]), (1.0, 3.5, ["l3"]), (3.0, -3.5, ["f4"])]
    syn_subs = ["Synergy Accelerator (Optional)", "Synergy Accelerator (Optional)", "Explore Other Playstyles"]
    for idx, ((st, sd, si), (sx, sy, sdep)) in enumerate(zip(synergies, syn_coords)):
        quests.append(
            check_q(f"syn{idx+1}", st, syn_subs[idx], sd, si, sx, sy, sdep, xp=150 + idx * 50, shape="diamond")
        )

    return {
        "filename": filename,
        "group": group,
        "order": order,
        "title": title,
        "icon": icon,
        "quests": quests,
    }


def main():
    groups = [
        ("main", "Main Progression"),
        ("pure", "Pure Playstyles (1-4)"),
        ("hybrid", "Cross-Discipline Hybrids (5-8)"),
        ("colony_combat", "Colony & Combat Hybrids (9-12)"),
    ]
    group_id_map = {k: qid(f"group:{k}") for k, _ in groups}

    chapters = []

    # =========================================================================
    # CHAPTER 0A: WELCOME & PICK YOUR PLAYSTYLE
    # =========================================================================
    chapters.append({
        "filename": "00_welcome",
        "group": "main",
        "order": 0,
        "title": "Welcome to Vyx-Craft",
        "icon": "vyx:tier_5_catalyst",
        "quests": [
            check_q(
                "welcome", "Welcome to Vyx-Craft!", "NeoForge 1.21.1 — 12 Playstyles, 8 Realms, Zero Hard Mod Locks",
                [
                    "1. Main Campaign tracks all 8 Dimensions and World Progression (shared with your FTB Team).",
                    "2. Elden Hunts & Boss Remembrances tracks roaming Day-1 lethal threats and Boss Prestige unlocks.",
                    "3. Pick ANY of the 12 Playstyle Questbooks — follow the central Focus Spine or branch out into every mod in your roster!",
                    "4. Skipping any individual mod never breaks progression; combining sibling mods grants faster/2x synergy shortcuts.",
                ],
                "vyx:tier_5_catalyst", 0.0, 0.0, xp=50, shape="hexagon"
            ),
            check_q(
                "parties", "Form a Party (FTB Teams & Chunks)", "Share quests, claims, and chunk loading",
                [
                    "Open FTB Teams from the top-left inventory button to create or join a Party.",
                    "Party members share Main Campaign progress and can specialize in completely different Playstyle chapters!",
                ],
                "minecraft:white_banner", -2.5, 1.5, ["welcome"], xp=50
            ),
            item_q(
                "backpack", "Pack Your Gear", "Lootr + Sophisticated Backpacks + Waystones",
                [
                    "Dungeon chests use Lootr — every player gets their own private loot!",
                    "Craft a Sophisticated Backpack early and link Waystones as your party expands.",
                ],
                "sophisticatedbackpacks:backpack", 0.0, 2.0, ["welcome"], xp=100
            ),
            item_q(
                "compasses", "Chart the Frontier", "Find Terralith biomes & YUNG's/Cataclysm structures",
                [
                    "Use Nature's Compass and Explorer's Compass to locate Terralith biomes, YUNG's dungeons, and Cataclysm boss arenas.",
                ],
                "naturescompass:naturescompass", 2.5, 1.5, ["welcome"], xp=100
            ),
        ],
    })

    # =========================================================================
    # CHAPTER 0B: MAIN CAMPAIGN — BRANCHING REALMS, BOSSES & WORLD PROGRESSION
    # =========================================================================
    chapters.append({
        "filename": "00_main_campaign",
        "group": "main",
        "order": 1,
        "title": "Main Campaign: Realms & World",
        "icon": "vyx:twilight_key",
        "quests": [
            check_q(
                "t0_overworld", "Tier 1: Frontier Awakening", "Choose Your Route — Not Every Realm Is Mandatory!",
                [
                    "Vyx-Craft uses Branching World Progression: you do NOT need to visit every dimension to reach The End, Space, or Chaos!",
                    "However, EVERY dimension is required for specific mid/late mod progression lines (see EMI and the Vyx-Craft Playbook).",
                    "Defeat any Tier 1 Boss (#vyx:boss_t1) and pick at least ONE Tier 2 realm below to begin your climb!",
                ],
                "vyx:tier_1_catalyst", -6.5, 0.0, xp=100, shape="hexagon", size=1.3
            ),

            # === TIER 2 PARALLEL BRANCHES (Pick >= 1 of 3!) ===
            # Branch A (Top): Twilight Forest
            item_q("t1_key", "Branch A: Forge the Twilight Key", "Requires #vyx:boss_t1 + #vyx:tier_1_catalyst",
                   ["Defeat any Tier 1 Overworld Boss (Wroughtnaut, Automaton, Void Blossom, Yeti, Graveyard Lich, etc.) to forge the Twilight Key.",
                    "Required for: Powah Ender Core, EvilCraft Dark Power Gem, Waystones Warp Stone shortcuts."],
                   "vyx:twilight_key", -4.5, -3.0, ["t0_overworld"], xp=150, shape="hexagon"),
            dim_q("t1_tf_dim", "Enter The Twilight Forest", "Tier 2 Branch A (Optional for Main, Core for Powah/EvilCraft)",
                  ["Step into The Twilight Forest and progress Naga -> Lich -> Hydra -> Ur-Ghast for Fiery Ingots & Carminite."],
                  "twilightforest:twilight_forest", "twilightforest:naga_scale", -2.5, -3.0, ["t1_key"], xp=200),
            item_q("t2_tf_climax", "Twilight Climax: Hydra & Ur-Ghast", "Fiery Ingots & Carminite (#vyx:realm_t2)",
                   ["Claim Fiery Ingots & Carminite for Powah Ender Cores and EvilCraft Dark Power Gems."],
                   "twilightforest:fiery_ingot", -0.5, -3.0, ["t1_tf_dim"], xp=300, shape="diamond"),

            # Branch B (Center): Incendium Nether
            dim_q("t2_nether", "Branch B: Enter The Nether (Incendium)", "Tier 2 Branch B — Core Hub for Fire & Industry",
                  ["Brave Incendium's fiery biomes, BOMD Nether Gauntlet, Bosses' Rise Underworld Knight, and Cataclysm's Netherite Monstrosity."],
                  "minecraft:the_nether", "minecraft:blaze_rod", -2.5, 0.0, ["t0_overworld"], xp=250),

            # Branch C (Bottom): Aether + Deep Aether
            dim_q("t2_aether", "Branch C: Ascend to Aether & Deep Aether", "Tier 2 Branch C (Core for AE2, Iron's Orbs & Aircraft)",
                  ["Build a Glowstone portal frame and activate with Water. Harvest Gravitite, Zanite, Deep Aether Skyjade & Bio Crystals!"],
                  "aether:the_aether", "aether:enchanted_gravitite", -2.5, 3.0, ["t0_overworld"], xp=250),
            item_q("t2_aether_boss", "Sky Dungeons: Valkyrie & Eye of the Storm", "Victory Medal & Deep Aether Skyjade (#vyx:realm_t2)",
                   ["Conquer Silver/Gold Dungeons & Deep Aether's Brass Dungeon (Eye of the Storm) to unlock Iron's Upgrade Orbs & AE2 Fluix Pearls."],
                   "deep_aether:medal_of_honor", -0.5, 3.0, ["t2_aether"], xp=300, shape="diamond"),

            # === TIER 3 PARALLEL BRANCHES (Pick >= 1 of 3 — min_required_dependencies: 1!) ===
            # Branch 3A (Top): The Undergarden
            item_q("t3_ug_cat", "Tier 3A: Undergarden Catalyst", "Requires #vyx:realm_t2 + #vyx:boss_t2 + #vyx:tier_2_catalyst",
                   ["Unlocks The Undergarden (parallel to Eternal Starlight!). Required for Oritech Core 4, HNN Matrices & Simply Swords Runic Tablets."],
                   "undergarden:catalyst", 1.5, -3.0, ["t2_tf_climax", "t2_nether", "t2_aether_boss"], xp=300, shape="hexagon", min_deps=1),
            dim_q("t3_ug_dim", "Enter The Undergarden", "Tier 3 Branch A — Core for Oritech, HNN & Runic Blades",
                  ["Light a Stone Brick portal with your Undergarden Catalyst. Mine Cloggrum, Froststeel, Utherium & Forgotten Ingots."],
                  "undergarden:undergarden", "undergarden:forgotten_ingot", 3.5, -3.0, ["t3_ug_cat"], xp=350),

            # Branch 3B (Center): The Otherside (Deeper & Darker)
            item_q("t4_heart", "Tier 3B: Heart of the Deep", "Slay the Warden OR craft with #vyx:realm_t3 + #vyx:boss_t3",
                   ["Claim a Heart of the Deep from an Ancient City Warden (or via the Tier 3 backup recipe). Core for Dark Magic & Eldritch Spells!"],
                   "deeperdarker:heart_of_the_deep", 1.5, 0.0, ["t2_nether", "t3_ug_dim", "t3_es_dim"], xp=450, shape="hexagon", min_deps=1),
            dim_q("t4_otherside", "Enter The Otherside", "Tier 3/4 Branch B — Core for Eternal Stella, Marid 6x & Eldritch",
                  ["Activate the Ancient City portal for Reinforced Echo Shards, Soul Crystals & Warden Carapaces."],
                  "deeperdarker:otherside", "deeperdarker:reinforced_echo_shard", 3.5, 0.0, ["t4_heart"], xp=550),

            # Branch 3C (Bottom): Eternal Starlight
            item_q("t3_es_eye", "Tier 3C: Forge the Seeking Eye", "Requires #vyx:realm_t2 + #vyx:boss_t2 + #vyx:tier_2_catalyst",
                   ["Decoupled from Undergarden! Required for Powah Niotic, Thaumaturge Void Metal, Ars Energistique & Cataclysm Technomancy."],
                   "eternal_starlight:seeking_eye", 1.5, 3.0, ["t2_tf_climax", "t2_nether", "t2_aether_boss"], xp=300, shape="hexagon", min_deps=1),
            dim_q("t3_es_dim", "Enter Eternal Starlight", "Tier 3 Branch C — Core for Starlight Wizardry, Powah & Magitek",
                  ["Follow the Seeking Eye to a Starlight Portal and challenge the Starlight Golem & Lunar Monstrosity."],
                  "eternal_starlight:starlight", "eternal_starlight:aethersent_ingot", 3.5, 3.0, ["t3_es_eye"], xp=400),

            # === TIER 4 CONVERGENCE: THE END (Any 12 End Remastered Eyes!) ===
            item_q("t4_eyes", "Tier 4 Convergence: 12 Unique End Eyes", "Dungeon loot OR craftable Realm Eyes — ANY route converges here!",
                   ["Fill a YUNG's Better Stronghold portal with ANY 12 unique End Remastered Eyes.",
                    "Dungeon structures remain active AND 8 deterministic craftable Eyes exist across realms — visit only the realms your build loves!"],
                   "endrem:magical_eye", 6.0, 0.0, ["t2_nether", "t2_tf_climax", "t2_aether_boss", "t3_ug_dim", "t3_es_dim", "t4_otherside"], xp=500, shape="hexagon", size=1.2, min_deps=1),
            dim_q("t4_end", "Enter The End (Enderscape)", "Tier 4 Convergence — Dragon, Enderscape & Void Core",
                  ["Defeat the Ender Dragon and explore Enderscape for Nebulite (required for AE2 Quantum, Oritech Core 6 & Tesseracts)."],
                  "minecraft:the_end", "enderscape:nebulite", 8.0, 0.0, ["t4_eyes"], xp=700),

            # === TIER 5 ENDGAME: SPACE & CHAOS ===
            item_q("t5_rocket_station", "Tier 5: Build the Rocket Station", "Requires #vyx:realm_t4 + #vyx:boss_t4 + #vyx:tier_4_catalyst",
                   ["Defeat a Tier 4 Apex Boss (Warden, Harbinger, Ignis, Ender Guardian or Maledictus) and build Stellaris's Rocket Station!"],
                   "stellaris:rocket_station", 10.0, 0.0, ["t4_end", "t4_otherside"], xp=800, shape="hexagon", size=1.2, min_deps=1),
            dim_q("t5_moon", "Touchdown: The Moon", "Stellaris Tier 5 — Harvest Desh (Unlocks Draconic Wyvern)",
                  ["Launch to the Moon and mine Desh Ingots — Space metals unlock Draconic Evolution & Apotheosis Godforged Pearls!"],
                  "stellaris:moon", "stellaris:desh_ingot", 12.0, -1.5, ["t5_rocket_station"], xp=900),
            dim_q("t5_mars", "Red Frontier: Mars & Beyond", "Stellaris Tier 5 — Heavy Metal, Corronium & Neptunium",
                  ["Explore Mars, Venus & Mercury for Heavy Metal (Godforged Pearls), Corronium, Neptunium & Plutonium."],
                  "stellaris:mars", "stellaris:corronium_ingot", 14.0, -1.5, ["t5_moon"], xp=1000),
            item_q("t5_draconic", "Awaken Draconic Fusion", "Requires Space (#vyx:realm_t5) + #vyx:boss_t4 + #vyx:tier_4_catalyst",
                   ["Forge your Wyvern Core and Fusion Crafting Core to enter the Draconic Evolution endgame!"],
                   "draconicevolution:crafting_core", 12.5, 1.5, ["t5_moon"], xp=1200, shape="hexagon", size=1.2),
            item_q("t5_chaos", "Pack Finale: Slay the Chaos Guardian", "Ultimate Party Raid — Chaos Island",
                   ["Venture 10,000 blocks out in The End to a Chaos Island and defeat the scaled Chaos Guardian with your party!"],
                   "draconicevolution:chaos_shard", 16.0, 0.0, ["t5_draconic", "t5_mars"], xp=2500, shape="hexagon", size=1.5, min_deps=1),
        ],
    })

    # =========================================================================
    # CHAPTER 0C: ELDEN HUNTS & BOSS REMEMBRANCES (5 DANGER TIERS + 7 NEW BOSS MODS)
    # =========================================================================
    chapters.append({
        "filename": "00_boss_bounties",
        "group": "main",
        "order": 2,
        "title": "Elden Hunts & Boss Remembrances",
        "icon": "cataclysm:ignitium_ingot",
        "quests": [
            check_q(
                "intro", "Elden Ring-Style Scaled Boss Board", "26+ Scaled Bosses Across 5 Danger Tiers — Mark Lairs & Return Stronger!",
                [
                    "Every major boss in Vyx-Craft is scaled by Danger Tier (T1 1.20x HP -> T5 2.10x HP) and drops guaranteed Tier Catalysts, Apotheosis upgrades, Relic XP, Runic Tablets & Spell Ink!",
                    "Any boss kill in a tier satisfies that tier's #vyx:boss_t* progression gate — hunt the bosses you enjoy most.",
                    "Check EMI for 20+ Prestige Remembrance recipes using boss trophies!",
                ],
                "apotheosis:sigil_of_socketing", -6.5, 0.0, xp=50, shape="hexagon", size=1.3
            ),

            # === COLUMN 1: TIER 1 FRONTIER HUNTS (x = -4.0, 1.20x HP / 1.15x DMG) ===
            item_q("b_wroughtnaut", "T1 Hunt: Ferrous Wroughtnaut", "Underground Chambers (Mowzie's) · 1.20x HP",
                   ["Strike its back after vertical axe slams! Remembrance: 4x Apotheosis Sigils of Socketing."],
                   "mowziesmobs:wrought_helmet", -4.0, -3.5, ["intro"], xp=250, shape="diamond", bonus_item="apotheosis:sigil_of_socketing"),
            item_q("b_automaton", "T1 Hunt: Bronze Automaton", "Overworld Ruins (Mobs of Mythology) · 1.20x HP",
                   ["Mechanical colossus guarding Bronze & Gears. Remembrance: 3x Create Precision Mechanisms & Oritech Core 2 gate!"],
                   "mobs_of_mythology:automaton_head", -4.0, -2.1, ["intro"], xp=250, shape="diamond"),
            item_q("b_void_blossom", "T1 Hunt: Void Blossom", "Deep Overworld Caves (BOMD) · 1.20x HP",
                   ["Follow Void Lilies underground to fight the subterranean Void Blossom! Remembrance: 4x Ars Source Gem Blocks."],
                   "bosses_of_mass_destruction:void_thorn", -4.0, -0.7, ["intro"], xp=250, shape="diamond"),
            item_q("b_yeti", "T1 Hunt: Yeti & Pirate Captain", "Tundra / Seas (Bosses' Rise) · 1.20x HP",
                   ["Hunt Bosses' Rise's wandering Yeti or Pirate Captain! Remembrance: 4x Silent Gear Crimson Steel."],
                   "block_factorys_bosses:yeti_ice", -4.0, 0.7, ["intro"], xp=250, shape="diamond"),
            item_q("b_umvuthi", "T1 Hunt: Umvuthi the Sunbird", "Savanna Groves (Mowzie's) · 1.20x HP",
                   ["Defeat the Sunbird to claim the Sol Visage and satisfy #vyx:boss_t1."],
                   "mowziesmobs:sol_visage", -4.0, 2.1, ["intro"], xp=250, shape="diamond"),
            item_q("b_chaos_night", "T1 Hunt: Born in Chaos Nightmares", "Overworld Nights · Dark Metal & Spirits",
                   ["Survive Nightmare Stalkers and Missioners for Dark Metal & Ethereal Spirits."],
                   "born_in_chaos_v1:dark_metal_ingot", -4.0, 3.5, ["intro"], xp=200, shape="diamond"),

            # === COLUMN 2: TIER 2 SKY, FIRE & CRYPT HUNTS (x = -1.5, 1.35x HP / 1.25x DMG) ===
            item_q("b_graveyard_lich", "T2 Hunt: Corrupted Champion (Lich)", "The Graveyard Lich Prison · 1.35x HP",
                   ["Summon The Graveyard's Lich with the 3 Bone Staff pieces & Blood Vial! Core for EvilCraft Dark Power Gems & 4x Soul-Stained Steel."],
                   "graveyard:corruption", -1.5, -3.5, ["intro"], xp=350, shape="diamond"),
            item_q("b_night_lich", "T2 Hunt: Night Lich", "Cold Towers (BOMD) · 1.35x HP",
                   ["Follow Soul Stars to a Night Lich Tower! Drops Ancient Anima (Remembrance: 4x Iron's Legendary Ink)."],
                   "bosses_of_mass_destruction:ancient_anima", -1.5, -2.1, ["intro"], xp=400, shape="diamond"),
            item_q("b_eots", "T2 Hunt: Eye of the Storm", "Deep Aether Brass Dungeon · 1.35x HP",
                   ["Conquer Deep Aether's Brass Dungeon for Medal of Honor & Skyjade! Remembrance: 3x Iron's Upgrade Orbs."],
                   "deep_aether:medal_of_honor", -1.5, -0.7, ["intro"], xp=400, shape="hexagon"),
            item_q("b_cornelia", "T2 Hunt: Captain Cornelia", "Frozen Ocean Ship Graveyard (Aquamirae) · 1.35x HP",
                   ["Blow the Shell Horn in a Ship Graveyard! Remembrance: 2x Apothic Seashelves."],
                   "aquamirae:abyssal_amethyst", -1.5, 0.7, ["intro"], xp=350, shape="diamond"),
            item_q("b_frostmaw", "T2 Hunt: Frostmaw", "Snowy Biomes (Mowzie's) · 1.35x HP",
                   ["Steal the Ice Crystal from a sleeping Frostmaw! Remembrance: 8x Relic Experience Bottles."],
                   "mowziesmobs:ice_crystal", -1.5, 2.1, ["intro"], xp=350, shape="diamond", bonus_item="relics:relic_experience_bottle"),
            item_q("b_fire_dragon", "T2-3 Hunt: Ice & Fire Dragons", "Overworld Roosts & Caves (>700 blocks) · 1.30x HP",
                   ["Slay Fire, Ice, or Lightning Dragons for Dragon Hearts! Remembrance: 3x Oritech Fluxite / Legendary Ink / Powah Niotic!"],
                   "iceandfire:fire_dragon_heart", -1.5, 3.5, ["intro"], xp=450, shape="hexagon", bonus_item="iceandfire:bestiary"),

            # === COLUMN 3: TIER 3 UNDER-REALMS & HEAVY RAIDS (x = 1.0, 1.55x HP / 1.35x DMG) ===
            item_q("b_gauntlet", "T3 Hunt: Nether Gauntlet", "Nether Arenas (BOMD) · 1.55x HP",
                   ["Smash the Nether Gauntlet inside its Nether arena for Blazing Eyes (#vyx:boss_t2)."],
                   "bosses_of_mass_destruction:blazing_eye", 1.0, -3.5, ["b_graveyard_lich", "b_night_lich", "b_cornelia", "b_eots"], xp=500, shape="diamond", min_deps=1),
            item_q("b_infernal_dragon", "T3 Hunt: Underworld Knight & Infernal Dragon", "Nether Arenas (Bosses' Rise) · 1.55x HP",
                   ["Challenge Bosses' Rise's Underworld Knight & Infernal Dragon! Remembrance: 3x Fire Dragonsteel Ingots."],
                   "block_factorys_bosses:dragon_skull", 1.0, -2.1, ["b_graveyard_lich", "b_night_lich", "b_fire_dragon"], xp=550, shape="hexagon", min_deps=1),
            item_q("b_doppelganger", "T3 Hunt: Dark Doppelganger", "Overworld / Dark Sanctums · 1.55x HP",
                   ["Duel your lethal shadow mirror for Shadow Orbs & Doppelganger Rings! Remembrance: 2x Eldritch Manuscripts."],
                   "darkdoppelganger:shadow_orb", 1.0, -0.7, ["b_night_lich", "b_cornelia", "b_frostmaw"], xp=550, shape="hexagon", min_deps=1),
            item_q("b_legendary", "T3 Hunt: Legendary Monsters", "Overworld & Nether Arenas · 1.55x HP",
                   ["Slay Withered Abomination / Lava Eater / Ancient Guardian. Remembrance: 2x Simply Swords Runic Tablets!"],
                   "legendary_monsters:corrupted_soul", 1.0, 0.7, ["b_wroughtnaut", "b_automaton"], xp=500, shape="diamond", min_deps=1),
            item_q("b_remnant", "T3 Raid: Cataclysm Remnant & Maledictus", "Cursed Pyramid / Frosted Prison · 1.55x HP",
                   ["Conquer Ancient Remnant & Maledictus for Ancient Metal & Cursium Ingots."],
                   "cataclysm:ancient_metal_ingot", 1.0, 2.1, ["b_fire_dragon", "b_eots"], xp=650, shape="hexagon", min_deps=1),
            item_q("b_leviathan", "T3 Raid: Cataclysm The Leviathan", "Sunken City (Deep Ocean) · 1.55x HP",
                   ["Offer an Abyssal Sacrifice in the Sunken City to defeat The Leviathan."],
                   "cataclysm:abyssal_egg", 1.0, 3.5, ["b_cornelia", "b_yeti"], xp=700, shape="hexagon", min_deps=1),

            # === COLUMN 4: TIER 4 APEX CALAMITIES (x = 3.5, 1.85x HP / 1.50x DMG) ===
            item_q("b_wither", "T4 Raid: Wither: Reincarnated", "Overhauled Multi-Phase Wither · 1.30x HP + New AI",
                   ["Wither: Reincarnated transforms the vanilla Wither into a lethal multi-phase boss! Drops Nether Stars & Tier 3-4 Catalysts."],
                   "minecraft:nether_star", 3.5, -3.0, ["b_gauntlet", "b_infernal_dragon", "b_doppelganger"], xp=750, shape="hexagon", size=1.15, min_deps=1),
            item_q("b_obsidilith", "T4 Raid: Obsidilith", "End Rune Pillars (BOMD) · 1.85x HP",
                   ["Shatter the Obsidilith's runes in The End for Obsidian Hearts & Godforged Pearls."],
                   "bosses_of_mass_destruction:obsidian_heart", 3.5, -1.5, ["b_gauntlet", "b_doppelganger", "b_legendary"], xp=800, shape="hexagon", size=1.15, min_deps=1),
            item_q("b_harbinger", "T4 Raid: The Harbinger", "Ancient Factory · 1.85x HP",
                   ["Claim Witherite Ingots — unlocks Cataclysm Technomancy Orbs & 2x Wyvern Core Remembrance!"],
                   "cataclysm:witherite_ingot", 3.5, 0.0, ["b_remnant", "b_infernal_dragon"], xp=850, shape="hexagon", size=1.2, min_deps=1),
            item_q("b_ignis", "T5 Apex Raid: Ignis", "Burning Arena (Nether) · 2.10x HP / 1.65x DMG",
                   ["Challenge Ignis for Ignitium Ingots! Remembrance: 2x Apotheosis Godforged Pearls."],
                   "cataclysm:ignitium_ingot", 3.5, 1.5, ["b_remnant", "b_leviathan"], xp=950, shape="hexagon", size=1.2, min_deps=1),
            item_q("b_ender_guardian", "T5 Apex Raid: Ender Guardian", "Ruined Citadel (The End) · 2.10x HP / 1.65x DMG",
                   ["Conquer the Ruined Citadel for Void Cores (unlocks 2x Wyvern Core Remembrance)."],
                   "cataclysm:void_core", 3.5, 3.0, ["b_leviathan", "b_obsidilith"], xp=950, shape="hexagon", size=1.2, min_deps=1),

            # === COLUMN 5: TIER 5 ULTIMATE CALAMITY (x = 6.0) ===
            item_q("b_chaos_guardian", "T5 Ultimate Calamity: Chaos Guardian", "Chaos Island (10,000 blocks in The End) · 1.25x Shielded HP",
                   ["Defeat at least 2 Tier 4-5 Apex Bosses, assemble your party with maxed Apotheosis/Draconic/Cataclysm gear, and claim a Chaos Shard!"],
                   "draconicevolution:chaos_shard", 6.0, 0.0, ["b_wither", "b_obsidilith", "b_harbinger", "b_ignis", "b_ender_guardian"], xp=2500, shape="hexagon", size=1.5, min_deps=2),
        ],
    })

    # =========================================================================
    # 12 PLAYSTYLE QUESTBOOKS (Central Focus Spine + 2 Mod Exploration Tracks + 3 Synergy/Cross-Lane Nodes)
    # =========================================================================

    # 1. Industrial Artificer (Pure Tech)
    chapters.append(make_playstyle_chapter(
        "01_industrial_artificer", "pure", 0, "Industrial Artificer", "create:precision_mechanism",
        ["Pure Energy & Mechanical Tech: Create -> Powah & AE2 -> Oritech & HNN -> Stellaris -> Draconic Evolution."],
        None,
        spine=[
            ("Create Brass & Precision", ["Build Waterwheel/Windmill lines and stamp Precision Mechanisms."], "create:precision_mechanism"),
            ("AE2 Digital Network", ["Stand up an ME Controller and link Sophisticated Storage via Storage Buses."], "ae2:controller"),
            ("Oritech Multiblock Industry", ["Build Oritech Foundries, Oil Refineries, and Enderic Laser quarries."], "oritech:machine_core_2"),
            ("Quantum Nuclear Grid", ["Power an AE2 Quantum Bridge with Oritech Plutonium & Powah Nitro."], "ae2:quantum_entangled_singularity"),
            ("Draconic Energy Core & Fusion", ["Master Wyvern -> Draconic -> Chaotic Fusion Crafting & Energy Cores."], "draconicevolution:energy_core"),
        ],
        upper_track=[
            ("Sophisticated Storage", ["Build a Storage Controller & Upgradeable Chests (plugs into AE2 later!)."], "sophisticatedstorage:controller"),
            ("Powah! Wireless Power", ["Craft Energized Steel and a Powah Player Transmitter for wireless gear charging."], "powah:steel_energized"),
            ("Hostile Neural Networks", ["Run lag-free Simulation Chambers & Loot Fabricators for mob/boss drops."], "hostilenetworks:sim_chamber"),
            ("Oritech Promethium Exo-Suit", ["Forge an endgame Oritech Exo-Suit & Jetpack powered cross-dimension."], "oritech:exo_chestplate"),
            ("Stellaris Orbital Rockets", ["Build Rocket Engines and harvest Desh, Corronium & Neptunium across space."], "stellaris:rocket_engine"),
        ],
        lower_track=[
            ("Pipez & Immersive Machinery", ["Automate sorting with Pipez and tunnel rapidly with a Tunnel Digger."], "pipez:universal_pipe"),
            ("Create Trains & Blaze Burners", ["Unlock the Brass Age, Blaze Burners, and Create freight rail lines."], "create:track"),
            ("Tesseract & CC: Tweaked", ["Link outposts with Tesseracts and automate factories via CC: Tweaked."], "tesseract:tesseract"),
            ("AE2 Wireless Universal Terminal", ["Carry your entire ME Storage & Autocrafting grid into every dimension."], "ae2wtlib:wireless_universal_terminal"),
            ("Chaos-Tier Awakened Cores", ["Automate Awakened & Chaotic Cores to conquer the Chaos Guardian."], "draconicevolution:awakened_core"),
        ],
        synergies=[
            ("Create -> 2x AE2 & Oritech Cores", ["EMI Shortcut: Precision Mechanisms stamp 2x AE2 Processors; Brass Casing + Energized Steel craft 2x Oritech Machine Cores!"], "ae2:engineering_processor"),
            ("Powah + Tech T3 -> 2x Tesseracts", ["EMI Shortcut: Powah Ender Core + any Tech T3 milestone crafts 2x Tesseracts!"], "powah:ender_core"),
            ("Dip Into Magic or Colony?", ["Curious about Ars Energistique (ME Source) or MineColonies Warehouse automation? Check Techno-Arcanist (#5) or Industrial Governor (#12)!"], "arseng:source_acceptor"),
        ],
    ))

    # 2. Grand Archmage (Pure Wizardry)
    chapters.append(make_playstyle_chapter(
        "02_grand_archmage", "pure", 1, "Grand Archmage", "ars_nouveau:archmage_spell_book",
        ["Pure Wizardry & Arcane Research: Ars Nouveau <-> Thaumaturge <-> Iron's Spells <-> Cataclysm: Spellbooks + Apotheosis."],
        "ars_nouveau:worn_notebook",
        spine=[
            ("Ars Nouveau Imbuement", ["Craft a Novice Spell Book, Imbuement Chamber, and Source Gems."], "ars_nouveau:source_gem"),
            ("Thaumium & Apprentice Magic", ["Forge Thaumaturge Thaumium and upgrade to an Apprentice & Diamond Spellbook."], "thaumaturge:ingot_thaumium"),
            ("Archmage Spell Book", ["Defeat the Wilden Chimera for a Wilden Tribute and craft the Archmage Spell Book."], "ars_nouveau:archmage_spell_book"),
            ("Cataclysm: Spellbooks", ["Claim Cataclysm boss trophies to craft Ignis, Desert, or Codex of Malice spellbooks."], "cataclysm_spellbooks:ignis_spell_book"),
            ("Chaos-Parity Grand Archmage", ["Pair Perfect Apotheosis Spell Gems, Archmage robes & Cataclysm: Spellbooks against Chaos."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("Ars Familiars (Starbuncles/Golems)", ["Automate logistics & crystal farming with Starbuncles, Whirlisprigs & Amethyst Golems."], "ars_nouveau:starbuncle_charm"),
            ("Drygmy Boss-Drop Shrines", ["Use Drygmy Charms around Containment Jars to farm passive mob & boss drops."], "ars_nouveau:drygmy_charm"),
            ("Thaumaturge Void Metal", ["Push Thaumaturge alchemy into Void Metal and arcane catalysts."], "thaumaturge:ingot_void"),
            ("Apothic Enchanting Library", ["Build an Apothic Library with End/Sculk shelves to store and max every enchant."], "apothic_enchanting:library"),
            ("Stellaris Astral Voyages", ["Use Wizardry T4 catalysts to launch to the Moon & Mars with zero tech factories."], "stellaris:desh_ingot"),
        ],
        lower_track=[
            ("Iron's Scroll Forge & Crucible", ["Craft an Iron's Scroll Forge and a Thaumaturge Crucible."], "irons_spellbooks:scroll_forge"),
            ("Iron's Arcane Anvil & Spells", ["Upgrade scrolls and craft a Netherite Spellbook at the Arcane Anvil."], "irons_spellbooks:arcane_anvil"),
            ("Upgrade Orbs & Legendary Ink", ["Synthesize Legendary Ink and Upgrade Orbs to specialize your spell schools."], "irons_spellbooks:upgrade_orb"),
            ("Eldritch Manuscripts", ["Plunder Ancient Cities & The Otherside for Eldritch Manuscripts and Ward spells."], "irons_spellbooks:eldritch_manuscript"),
            ("Godforged Arcane Relics", ["Socket Perfect Gems and level up Relics for endgame spell survivability."], "apotheosis:godforged_pearl"),
        ],
        synergies=[
            ("Ars + Thaumaturge -> 4x Arcane Essence", ["EMI Shortcut: Source Gem + Essentia Crystal yields 4x Iron's Arcane Essence and deterministic Epic/Legendary Ink!"], "irons_spellbooks:legendary_ink"),
            ("Wizardry -> 2x Apothic Endshelf & Orbs", ["EMI Shortcut: Combine Ars + Thaumaturge for 2x Apothic Endshelves and 2x Upgrade Orbs."], "apothic_enchanting:endshelf"),
            ("Dip Into Tech or Colony?", ["Want ME Source storage or a living Wizard Academy? Explore Techno-Arcanist (#5) or Arcane Citadel Archon (#11)!"], "minecolonies:blockhutenchanter"),
        ],
    ))

    # 3. Dread Occultist (Pure Dark Magic)
    chapters.append(make_playstyle_chapter(
        "03_dread_occultist", "pure", 2, "Dread Occultist", "malum:spirit_altar",
        ["Pure Dark & Forbidden Magic: EvilCraft <-> Malum <-> Occultism <-> Forbidden & Arcanus."],
        "occultism:dictionary_of_spirits",
        spine=[
            ("Malum Spirit Altar", ["Harvest spirits with a Crude Scythe and build your first Spirit Altar."], "malum:spirit_altar"),
            ("Soul-Stained Steel & Djinni", ["Forge Malum Soul-Stained Steel and bind Occultism Djinni Crushers (3x ore)."], "malum:soul_stained_steel_ingot"),
            ("Dimensional Mineshaft & Stella", ["Bind Dimensional Mineshafts for Iesnium and forge an unbreakable Eternal Stella!"], "forbidden_arcanus:eternal_stella"),
            ("Marid 6x & Hephaestus Tier 5", ["Bind a Marid Crusher (6x ore!) and ascend your Hephaestus Forge to Tier 5."], "occultism:marid_essence"),
            ("Chaos Guardian Dominion", ["Face the Chaos Guardian in unbreakable Malignant/Draco Arcanus gear with Demon Familiars."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("EvilCraft Blood Extractor", ["Mine Dark Gems and craft a Blood Extractor, Blood Infuser & Blood Chest."], "evilcraft:blood_extractor"),
            ("EvilCraft Spirit Furnace & Broom", ["Fuel a Spirit Furnace with blood and take flight on an EvilCraft Broom."], "evilcraft:broom"),
            ("Malum Malignant Pewter", ["Advance Malum soul alchemy into Malignant Pewter and runic trinkets."], "malum:malignant_pewter_ingot"),
            ("Malum Void Salts & Otherside", ["Channel Warden/Void energies into Void Salts and EvilCraft Vengeance Essence."], "malum:void_salts"),
            ("Dark Spaceflight (Marid 6x)", ["Use Dark T4 catalysts to reach Stellaris planets and multiply Space ores 6x!"], "stellaris:desh_ingot"),
        ],
        lower_track=[
            ("Occultism Foliot 2x & Chalk", ["Craft White Chalk and summon a Foliot Crusher for early 2x ore doubling."], "occultism:chalk_white"),
            ("Hephaestus Forge & Storage", ["Build Hephaestus Forge T1 and an Occultism Dimensional Storage Controller."], "forbidden_arcanus:hephaestus_forge_tier_1"),
            ("Iesnium & Draco Arcanus", ["Smelt Iesnium Ingots and forge Draco Arcanus armor in your Hephaestus Forge."], "occultism:iesnium_ingot"),
            ("Dark Nether Star", ["Infuse a Dark Nether Star at Hephaestus Forge Tier 5 for ultimate dark rituals."], "forbidden_arcanus:dark_nether_star"),
            ("Indestructible Godforged Gear", ["Combine Eternal Stella + Perfect Apotheosis Gems for immortal dark combat."], "apotheosis:godforged_pearl"),
        ],
        synergies=[
            ("EvilCraft + Malum -> 2x Wicked Spirits", ["EMI Shortcut: Crushed Dark Gem + Condensed Blood + Hex Ash yields 2x Wicked Spirits & faster Afrit Essence!"], "malum:wicked_spirit"),
            ("Dark Quartet -> Deterministic Eternal Stella", ["EMI Shortcut: Iesnium + Malignant Pewter + Dark Power Gem + Stellarite crafts Eternal Stella deterministically!"], "forbidden_arcanus:stellarite_piece"),
            ("Dip Into Tech or Colony?", ["Want Occultism 6x Crushers piped into AE2/Oritech, or a Blood Cult MineColony? Check #6 Soulforge Mechanist or #9 Sanguine Cult!"], "evilcraft:spiked_plate"),
        ],
    ))

    # 4. Warlord & Colony Sovereign (Pure Bruiser & Colony)
    chapters.append(make_playstyle_chapter(
        "04_warlord_colony_sovereign", "pure", 3, "Warlord & Colony Sovereign", "simplyswords:netherite_greathammer",
        ["Pure Bruiser, Martial & Colony: MineColonies + Farmer's Delight + Better Combat + Simply Swords + Silent Gear + Apotheosis + Boss Hunts."],
        "silentgear:blueprint_package",
        spine=[
            ("Found Your Stronghold", ["Deploy a MineColonies Supply Camp, place your Town Hall, and start a Farmer's Delight kitchen."], "minecolonies:blockhuttownhall"),
            ("Barracks & Runic Arms", ["Build Colony Barracks, reforge gear at an Apotheosis Table, and forge Runic weapons."], "apotheosis:reforging_table"),
            ("Dragonsteel & Cataclysm", ["Forge Ice & Fire Dragonsteel and claim Ancient Metal from Cataclysm bosses."], "iceandfire:dragonsteel_fire_ingot"),
            ("Godforged Mythic Arsenal", ["Claim Ignitium/Cursium/Witherite and socket Perfect Apotheosis Gems."], "apotheosis:godforged_pearl"),
            ("Chaos Slayer Sovereign", ["Wield Perfect-Mythic Cataclysm, Dragonsteel & Silent Gear to slay the Chaos Guardian."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("Simply Swords & Better Combat", ["Craft a Simply Swords Halberd/Greathammer and master Better Combat combos."], "simplyswords:diamond_halberd"),
            ("Silent Gear Crimson Steel", ["Use Blueprints and a Salvager to forge custom-alloy Crimson Steel weapons & tools."], "silentgear:crimson_steel_ingot"),
            ("Simply Swords Uniques", ["Hunt or forge Unique Legendary weapons like Emberblade or Watcher Claymore."], "simplyswords:emberblade"),
            ("Tyrian Steel & Cataclysm Arms", ["Forge Tyrian Steel Silent Gear and claim The Incinerator from Ignis."], "silentgear:tyrian_steel_ingot"),
            ("Star-Lord's Crusade", ["Use Bruiser T4 catalysts to launch into Stellaris Space for Corronium & Neptunium."], "stellaris:corronium_ingot"),
        ],
        lower_track=[
            ("Farmer's Delight Combat Feasts", ["Cook high-saturation Farmer's Delight feasts to sustain long boss raids."], "farmersdelight:cooking_pot"),
            ("Colony University & Dragons", ["Build a Colony University and slay your first Stage 1-3 Dragon for Dragonbone."], "minecolonies:blockhutuniversity"),
            ("Relics & Artifacts Mastery", ["Equip Artifacts and level up Relics skill trees with Relic XP Bottles."], "relics:relic_experience_bottle"),
            ("Maxed T5 Colony Logistics", ["Scale Barracks, Blacksmith & Warehouse to Tier 5 for effortless supply lines."], "minecolonies:blockhutbarracks"),
            ("Unbreakable Eternal Arsenal", ["Make your favorite Mythic weapon permanently unbreakable via Eternal Stella."], "forbidden_arcanus:eternal_stella"),
        ],
        synergies=[
            ("Boss Trophies -> 2x Sigils & 8x Gem Dust", ["EMI Shortcut: Convert Bruiser T1/T2 boss trophies directly into Apotheosis Gem Dust & Sigils of Socketing!"], "apotheosis:sigil_of_socketing"),
            ("Deterministic Runic Tablets", ["EMI Shortcut: Combine Bruiser T2 alloys/drops + Deepslate + Diamond to craft Simply Swords Runic Tablets!"], "simplyswords:runic_tablet"),
            ("Dip Into Tech or Magic?", ["Want Powered Exo-Armor or Spell-Imbued Swords? Check #10 Mecha Warlord or #7 Arcane Spellblade!"], "cataclysm:meat_shredder"),
        ],
    ))

    # 5. Techno-Arcanist (Wizardry + Tech Hybrid)
    chapters.append(make_playstyle_chapter(
        "05_techno_arcanist", "hybrid", 0, "Techno-Arcanist (Magitek)", "arseng:source_acceptor",
        ["Wizardry + Tech Hybrid: Create + Create: Thaumaturgy + Ars Creo + Ars Nouveau + Thaumaturge + Ars Energistique + AE2 + Powah + Oritech + CC: Tweaked."],
        "ars_nouveau:worn_notebook",
        spine=[
            ("Starbuncle Clockwork (Ars Creo)", ["Power early Create machinery with an Ars Creo Starbuncle Wheel."], "ars_creo:starbuncle_wheel"),
            ("Ars Energistique (ME Source)", ["Digitize Ars Source into AE2 ME Source Cells and autocraft arcane rituals!"], "arseng:source_acceptor"),
            ("Oritech Magitek Grid", ["Link Oritech multiblocks, Drygmys, and CC: Tweaked Lua automation."], "oritech:machine_core_2"),
            ("Quantum Void Resonance", ["Extend ME Storage & ME Source across Otherside and The End with Quantum Bridges."], "ae2:quantum_entangled_singularity"),
            ("Astral Magitek Singularity", ["Automate Stellaris Rockets & Draconic Fusion via AE2 + CC: Tweaked + Arcane catalysts."], "draconicevolution:awakened_core"),
        ],
        upper_track=[
            ("Ars Imbuement & Thaumaturge", ["Grow Sourceberries, craft Source Gems, and start a Thaumaturge Crucible."], "ars_nouveau:imbuement_chamber"),
            ("Drygmys & Thaumium", ["Automate boss drops with Drygmys and smelt Thaumaturge Thaumium."], "thaumaturge:ingot_thaumium"),
            ("Archmage & Legendary Spells", ["Craft the Archmage Spell Book, Void Metal, and Iron's Upgrade Orbs."], "ars_nouveau:archmage_spell_book"),
            ("Cataclysm Technomancy", ["Forge Cataclysm: Spellbooks and Technomancy Upgrade Orbs."], "cataclysm_spellbooks:technomancy_upgrade_orb"),
            ("Eldritch Chaos Archmage", ["Unleash maxed Cataclysm: Spellbooks & Ars utility from a Draconic shield rig."], "draconicevolution:chaos_shard"),
        ],
        lower_track=[
            ("Create Brass & Mechanisms", ["Build Create kinetic lines and stamp Precision Mechanisms."], "create:precision_mechanism"),
            ("Powah! Wireless Charging", ["Power your factory and charge Magitek gear wirelessly via Powah."], "powah:player_transmitter_hardened"),
            ("CC: Tweaked & Oritech Exo-Suit", ["Script stock control in CC: Tweaked and equip an Oritech Exo-Suit."], "computercraft:computer_advanced"),
            ("HNN & Powah Nitro", ["Pair Hostile Neural Networks boss models with Powah Nitro power."], "powah:crystal_nitro"),
            ("Stellaris Magitek Starships", ["Build Rocket Engines and explore Moon, Mars, Venus & Mercury."], "stellaris:rocket_engine"),
        ],
        synergies=[
            ("Magitek 2x Source Acceptor", ["EMI Shortcut: Combine Wizardry T2 + Tech T2 + Fluix Pearl for 2x Ars Energistique Source Acceptors!"], "arseng:me_source_jar"),
            ("Ars + Thaumaturge -> 4x Arcane Essence", ["EMI Shortcut: Skip spell salvage RNG with 4x Arcane Essence & deterministic Legendary Ink!"], "irons_spellbooks:legendary_ink"),
            ("Dip Into Colony or Dark?", ["Want a Wizard City or Demon Crushers in your ME network? Check #11 Arcane Citadel or #6 Soulforge Mechanist!"], "occultism:iesnium_ingot"),
        ],
    ))

    # 6. Soulforge Mechanist (Dark Magic + Tech Hybrid)
    chapters.append(make_playstyle_chapter(
        "06_soulforge_mechanist", "hybrid", 1, "Soulforge Mechanist", "occultism:iesnium_ingot",
        ["Dark Magic + Tech Hybrid: EvilCraft + Malum + Occultism + Forbidden & Arcanus piped straight into Create, Pipez, AE2, Oritech, Powah, HNN & Draconic."],
        "occultism:dictionary_of_spirits",
        spine=[
            ("Blood-Belted Foliot 2x", ["Feed Create belts into an Occultism Foliot Crusher (2x) alongside EvilCraft Blood Infusers."], "evilcraft:blood_infuser"),
            ("Djinni -> AE2 Storage Bridge", ["Hook Occultism Dimensional Storage & Djinni Crushers (3x) straight into AE2 + Powah."], "occultism:storage_controller"),
            ("Eternal Stella Exo-Rig", ["Pipe Dimensional Mineshafts into Oritech and make your Exo-Armor unbreakable with Eternal Stella!"], "forbidden_arcanus:eternal_stella"),
            ("Marid 6x -> Oritech Nuclear", ["Feed Marid 6x Crusher outputs into Oritech Nuclear & Particle Accelerators over AE2 Quantum."], "oritech:plutonium_pellet"),
            ("Soul-Fueled Chaotic Reactor", ["Power Draconic Fusion & Energy Cores with dark-industrial throughput and slay Chaos."], "draconicevolution:chaotic_core"),
        ],
        upper_track=[
            ("Malum Spirit Altar & Pipez", ["Harvest Malum spirits and route EvilCraft/Malum drops via Pipez."], "pipez:universal_pipe"),
            ("Soul-Stained Brass & Forge", ["Forge Soul-Stained Steel and erect a Tier 1-2 Hephaestus Forge."], "malum:soul_stained_steel_ingot"),
            ("Iesnium & Malignant Pewter", ["Mine Iesnium via Dimensional Mineshafts and alloy Malignant Pewter."], "occultism:iesnium_ingot"),
            ("Hephaestus Forge Tier 5", ["Upgrade your Hephaestus Forge to Tier 5 and synthesize Dark Nether Stars."], "forbidden_arcanus:hephaestus_forge_tier_5"),
            ("Orbital Marid 6x Refining", ["Launch to Stellaris planets and multiply Desh, Corronium & Neptunium 6x!"], "stellaris:neptunium_ingot"),
        ],
        lower_track=[
            ("Create & Sophisticated Storage", ["Set up early Create crushing/pressing and a Sophisticated Storage Controller."], "create:andesite_alloy"),
            ("Powah! & Easy Mob Farm", ["Power machines with Powah and feed EvilCraft Blood from an Easy Mob Farm."], "powah:energizing_orb"),
            ("Hostile Neural Networks & Tesseract", ["Run HNN Simulation Chambers and pipe Mineshaft ores across realms via Tesseract."], "hostilenetworks:sim_chamber"),
            ("Oritech Exo-Suit & Powah Nitro", ["Equip an Eternal-Stella Oritech Exo-Suit charged by Powah Nitro."], "oritech:exo_chestplate"),
            ("Draconic Energy Core", ["Anchor your Soulforge megabase with a Draconic Energy Core."], "draconicevolution:energy_core"),
        ],
        synergies=[
            ("Blood + Spirits -> 4x HNN Matrices", ["EMI Shortcut: EvilCraft Condensed Blood + Malum Wicked Spirit crafts 4x HNN Prediction Matrices!"], "hostilenetworks:prediction_matrix"),
            ("Dark T3 + Tech T2 -> 2x Oritech Core 4", ["EMI Shortcut: Combine Dark T3 (Iesnium/Malignant/Afrit) + Tech T2 for 2x Oritech Machine Core 4!"], "oritech:machine_core_4"),
            ("Dip Into Colony or Wizardry?", ["Want a MineColony feeding your Blood Extractors? Check #9 Sanguine Cult Sovereign or #5 Techno-Arcanist!"], "evilcraft:spiked_plate"),
        ],
    ))

    # 7. Arcane Spellblade (Magic + Bruiser Hybrid)
    chapters.append(make_playstyle_chapter(
        "07_arcane_spellblade", "hybrid", 2, "Arcane Spellblade", "ars_nouveau:enchanters_sword",
        ["Magic + Bruiser Hybrid: Better Combat + Simply Swords + Silent Gear + Iron's Spells + Cataclysm: Spellbooks + Ars Enchanter's Sword + Malum Scythes + Apotheosis."],
        "ars_nouveau:worn_notebook",
        spine=[
            ("Enchanter's Sword & Spellbook", ["Craft an Ars Enchanter's Sword and Copper Iron's Spellbook for melee+spell weaving."], "ars_nouveau:enchanters_sword"),
            ("Runic Blades & Netherite Book", ["Upgrade to Runic Simply Swords / Soul-Stained Scythes and a Netherite Spellbook."], "irons_spellbooks:netherite_spell_book"),
            ("Dragonsteel & Starlight Spells", ["Forge Dragonsteel weapons paired with Legendary Ink & Archmage reactive spells."], "iceandfire:dragonsteel_lightning_ingot"),
            ("Cataclysm Spellblade Apex", ["Combine Cataclysm melee weapons with Cataclysm: Spellbooks & Perfect Gems."], "cataclysm_spellbooks:codex_of_malice_spell_book"),
            ("Chaos Duelist", ["Weave endgame Cataclysm: Spellbooks, Ars shields & Eternal Stella Uniques against Chaos."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("Malum Scythe & Simply Swords", ["Try Better Combat combos with a Malum Crude Scythe or Simply Swords Halberd."], "malum:crude_scythe"),
            ("Silent Gear & Apotheosis", ["Build an Apotheosis Reforging Table and alloy Silent Gear blades."], "apotheosis:reforging_table"),
            ("Simply Swords Uniques & Stella", ["Claim Unique Legendary blades and make them unbreakable with Eternal Stella."], "simplyswords:emberblade"),
            ("The Incinerator & Godforged", ["Slay Ignis for The Incinerator and socket Perfect Spell+Melee Gems."], "cataclysm:the_incinerator"),
            ("Star-Forged Nomad", ["Take your Backpack & Waystone arsenal to Stellaris planets for Heavy Metal & Corronium."], "stellaris:heavy_metal_ingot"),
        ],
        lower_track=[
            ("Nomad Backpacks & Lootr", ["Live on the road with upgraded Sophisticated Backpacks and Waystones."], "sophisticatedbackpacks:diamond_backpack"),
            ("Compact Drygmy & Mob Outpost", ["Set up a tiny Waystone camp with Drygmys + Easy Mob Farm for passive drops."], "easy_mob_farm:monster_plains_cave_farm"),
            ("Iron's Upgrade Orbs & Relics", ["Craft Cooldown/Spell Upgrade Orbs and level up Relics skill trees."], "irons_spellbooks:cooldown_upgrade_orb"),
            ("Eldritch & Abyssal Magic", ["Harvest Otherside Eldritch Manuscripts and Ward/Blink spells."], "irons_spellbooks:eldritch_manuscript"),
            ("Wyvern & Draconic Mobility", ["Optionally weave Wyvern/Draconic flight into your endgame Spellblade kit."], "draconicevolution:wyvern_core"),
        ],
        synergies=[
            ("Boss Drops -> Runic Tablets & Sigils", ["EMI Shortcut: Bruiser T2 boss trophies craft Simply Swords Runic Tablets & 2x Sigils of Socketing!"], "simplyswords:runic_tablet"),
            ("Wizardry T2 -> 2x Upgrade Orbs", ["EMI Shortcut: Combine Wizardry T2 + Blank Rune for 2x Iron's Upgrade Orbs!"], "irons_spellbooks:upgrade_orb"),
            ("Dip Into Tech or Colony?", ["Want an Exo-Suit or a Wizard Citadel? Check #10 Mecha Warlord or #11 Arcane Citadel Archon!"], "oritech:exo_chestplate"),
        ],
    ))

    # 8. Sky-Captain & Realm Expeditionist
    chapters.append(make_playstyle_chapter(
        "08_sky_captain_expeditionist", "hybrid", 3, "Sky-Captain Expeditionist", "immersive_aircraft:airship",
        ["Aerial/Exploration + Colony + Light Tech/Magic Hybrid: Immersive Aircraft + Man of Many Planes + Immersive Machinery + Create Trains + MineColonies + Waystones + Dragons + Stellaris."],
        "iceandfire:bestiary",
        spine=[
            ("First Wings (Airship/Biplane)", ["Craft an Immersive Aircraft Airship or Biplane and chart Terralith & Seven Seas."], "immersive_aircraft:airship"),
            ("Sky Warship & Dragon Mounts", ["Upgrade to a Warship/Scarlet Biplane and tame Hippogryphs or Dragons for Aether skies."], "immersive_aircraft:warship"),
            ("Tesseract Drop-Box Camps", ["Deploy Waystone + Tesseract forward camps in Undergarden & Eternal Starlight."], "tesseract:tesseract"),
            ("Void Charting & Wireless ME", ["Carry an AE2 Wireless Universal Terminal & Enderscape Mirror across Otherside & End."], "ae2wtlib:wireless_universal_terminal"),
            ("Stellaris Pioneer Fleet", ["Graduate from Airships to Stellaris Rockets and plant Waystones across the solar system!"], "stellaris:rocket"),
        ],
        upper_track=[
            ("Compasses & Waystones", ["Craft Nature's/Explorer's Compasses and link a global Waystone network."], "waystones:waystone"),
            ("Copperfin & Tunnel Digger", ["Explore sunken oceans in a Copperfin submarine and bore tunnels with a Tunnel Digger."], "immersive_machinery:copperfin"),
            ("Dragonsteel Fleet & Relics", ["Equip Ice Dragonsteel armor, Better Tridents, and maxed mobility Relics."], "iceandfire:dragonsteel_ice_ingot"),
            ("Enderscape Mirror & Eyes", ["Chart Enderscape's outer islands and assemble all 12 End Remastered Eyes."], "enderscape:mirror"),
            ("Draconic Flight Commander", ["Upgrade from Space Suits to Wyvern -> Draconic flight and lead the Chaos raid."], "draconicevolution:wyvern_core"),
        ],
        lower_track=[
            ("Backpacks & Expedition Rations", ["Pack Farmer's Delight feasts into a Netherite-bound Sophisticated Backpack."], "farmersdelight:roast_chicken_block"),
            ("Create Trains & Colony Harbor", ["Link a MineColonies home harbor to Create freight rail lines."], "create:track"),
            ("Man of Many Planes", ["Expand your hangar with Scarlet Biplanes and Economy Planes."], "man_of_many_planes:scarlet_biplane"),
            ("Netherite Backpack Logistics", ["Upgrade to a Netherite Backpack with Magnet, Feeding & Inception upgrades."], "sophisticatedbackpacks:netherite_backpack"),
            ("Off-World Waystone Network", ["Connect Moon, Mars, Venus & Mercury outposts straight back to your home colony."], "stellaris:desh_ingot"),
        ],
        synergies=[
            ("Tech T1 -> 2x Aircraft Engines & Hulls", ["EMI Shortcut: Tech T1 crafts 2x Aircraft Engines; Realm T2 + Tech T1 crafts 2x Hull Reinforcements!"], "immersive_aircraft:hull_reinforcement"),
            ("Powah Ender Core -> 2x Warp Stones", ["EMI Shortcut: Powah Ender Core + Amethyst crafts 2x Waystones Warp Stones!"], "waystones:warp_stone"),
            ("Dip Into Full Industry or Colony?", ["Ready to turn your harbor into an automated Spaceport? Check #12 Industrial Governor or #4 Warlord Sovereign!"], "minecolonies:blockhutwarehouse"),
        ],
    ))

    # 9. Sanguine Cult Sovereign (Occultist Colony)
    chapters.append(make_playstyle_chapter(
        "09_sanguine_cult_sovereign", "colony_combat", 0, "Sanguine Cult Sovereign", "evilcraft:spiked_plate",
        ["Occultist Colony: MineColonies + Farmer's Delight + EvilCraft + Malum + Occultism + Forbidden & Arcanus — colony herds, raids & citadels fuel Blood, Spirits & 6x Crushers."],
        "occultism:dictionary_of_spirits",
        spine=[
            ("Cult Citadel & Spiked Plates", ["Found your MineColony + Herders/Guards alongside EvilCraft Spiked Plates & Blood Extractors."], "evilcraft:spiked_plate"),
            ("Barracks Kill-Chambers & Furnace", ["Build Barracks + Warehouse; bleed colony raids into Spirit Furnaces & Hephaestus T1-2."], "evilcraft:spirit_furnace"),
            ("Iesnium Mineshafts & Stella", ["Pipe Dimensional Mineshafts into your Warehouse and forge Eternal Stella for unbreakable gear."], "forbidden_arcanus:eternal_stella"),
            ("Marid 6x & Ancient Tomes", ["Scale to Marid 6x Crushers, Enchanter Ancient Tomes & Hephaestus Forge Tier 5."], "occultism:marid_essence"),
            ("Chaos Hegemony", ["March on the Chaos Guardian with unbreakable Mythic dark gear, Familiars & cult banquets."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("EvilCraft Blood & Foliot 2x", ["Feed Miner ores to a Foliot Crusher (2x) and condense blood in Blood Infusers."], "evilcraft:condensed_blood"),
            ("Malum Soul-Stained Garrison", ["Forge Soul-Stained Steel weapons & armor for your dark vanguard."], "malum:soul_stained_steel_ingot"),
            ("Malignant Pewter & Iesnium", ["Smelt Iesnium Ingots and alloy Malum Malignant Pewter."], "occultism:iesnium_ingot"),
            ("Dark Nether Star & Void Salts", ["Infuse Dark Nether Stars and Otherside Void Salts for Tier 4 dark catalysis."], "forbidden_arcanus:dark_nether_star"),
            ("Astral Blood Tithe (Space)", ["Reach Stellaris planets via Dark T4 catalysts and multiply Space ores 6x with Marids."], "stellaris:desh_ingot"),
        ],
        lower_track=[
            ("Town Hall & Farmer's Delight", ["Place your Town Hall and keep the cult fed with Farmer's Delight banquets."], "minecolonies:blockhuttownhall"),
            ("Colony Enchanter & Barracks", ["Unlock Barracks Guards and Enchanter Ancient Tomes."], "minecolonies:blockhutbarracks"),
            ("Ancient Tome Dark Rituals", ["Use Colony Ancient Tomes to accelerate Occultism gems and Apothic shelves."], "minecolonies:ancienttome"),
            ("Hephaestus T5 & Apotheosis", ["Max out Hephaestus Forge Tier 5 and Perfect-Gem Mythic dark weapons."], "forbidden_arcanus:hephaestus_forge_tier_5"),
            ("Draconic Blood Ascension", ["Optionally catalyze Wyvern/Draconic modules with your cult's infinite dark output."], "draconicevolution:wyvern_core"),
        ],
        synergies=[
            ("Ancient Tomes -> 4x Spirit Gems", ["EMI Shortcut: MineColonies Ancient Tomes + Dark T1 craft 4x Occultism Spirit Attuned Gems!"], "occultism:spirit_attuned_gem"),
            ("Dark Colony -> Deterministic Eternal Stella", ["EMI Shortcut: Iesnium + Malignant Pewter + Dark Power Gem + Stellarite crafts Eternal Stella deterministically!"], "evilcraft:dark_power_gem"),
            ("Dip Into Tech Automation?", ["Want to pipe your Marid Crushers & Blood Farms into AE2/Oritech? Check #6 Soulforge Mechanist!"], "oritech:machine_core_4"),
        ],
    ))

    # 10. Mecha Warlord (Tech + Bruiser Hybrid)
    chapters.append(make_playstyle_chapter(
        "10_mecha_warlord", "colony_combat", 1, "Mecha Warlord", "cataclysm:meat_shredder",
        ["Tech + Bruiser Hybrid: Better Combat + Simply Swords + Silent Gear + Create + Powah + Oritech Exo-Armor + Cataclysm Harbinger Tech Weapons + Draconic Evolution."],
        "silentgear:blueprint_package",
        spine=[
            ("Clockwork War-Forge", ["Build a compact Create Press + Silent Gear forge and don a Create Copper Backtank."], "create:copper_backtank"),
            ("Powah Wireless Field Charging", ["Build a Powah Player Transmitter so your powered gear charges automatically mid-raid!"], "powah:player_transmitter_hardened"),
            ("Oritech Exo-Armor & Jetpack", ["Forge an Oritech Exo-Suit + Jetpack charged cross-dimension by Powah Blazing/Niotic."], "oritech:exo_jetpack"),
            ("Harbinger Tech Arsenal", ["Defeat Cataclysm's The Harbinger to wield Witherite, Meat Shredder & Laser Gatling!"], "cataclysm:meat_shredder"),
            ("Chaotic Dreadnought Mech", ["Ascend to Draconic Evolution Wyvern -> Draconic -> Chaotic modular armor & crush Chaos!"], "draconicevolution:awakened_draconium_ingot"),
        ],
        upper_track=[
            ("Simply Swords & Tunnel Digger", ["Wield Better Combat heavy weapons and strip-mine with an Immersive Tunnel Digger."], "immersive_machinery:tunnel_digger"),
            ("Netherite Backtank & Infernal Forge", ["Upgrade to a Netherite Backtank, Dragonbone, and Cataclysm's Infernal Forge."], "cataclysm:infernal_forge"),
            ("Dragonsteel & Silent Gear", ["Forge Stage 4-5 Dragonsteel and custom Silent Gear alloys."], "iceandfire:dragonsteel_fire_ingot"),
            ("Laser Gatling & Perfect Gems", ["Pair the Harbinger Laser Gatling with Perfect Apotheosis Gems."], "cataclysm:laser_gatling"),
            ("Stellaris Shock-Trooper", ["Launch to Stellaris planets for Heavy Metal & Corronium to fuel your apex mech."], "stellaris:heavy_metal_ingot"),
        ],
        lower_track=[
            ("Sophisticated Raid Backpack", ["Equip an upgradeable Backpack with auto-feeding and magnet upgrades."], "sophisticatedbackpacks:backpack"),
            ("Apotheosis Reforging & Runic", ["Reforge weapons at an Apotheosis Table and craft Runic Simply Swords."], "apotheosis:reforging_table"),
            ("AE2 Wireless Field Armory", ["Pull spare ammo, potions, and weapons straight from an AE2 Wireless Terminal."], "ae2wtlib:wireless_universal_terminal"),
            ("Oritech Exo-Suit & Powah Nitro", ["Upgrade your Exo-Suit and feed it limitless Powah Nitro wireless energy."], "oritech:exo_chestplate"),
            ("Draconic Fusion Weapons", ["Unlock Draconic Fusion Crafting for endgame Chaotic modules & Staff of Power."], "draconicevolution:crafting_core"),
        ],
        synergies=[
            ("Tech + Bruiser -> 3x Enderic Compound", ["EMI Shortcut: Combine Tech T2 + Bruiser T2 + Ender Pearl for 3x Oritech Enderic Compound!"], "oritech:enderic_compound"),
            ("Boss Trophies -> 2x Sigils & Runic", ["EMI Shortcut: Turn boss trophies into 2x Apotheosis Sigils of Socketing & Simply Swords Runic Tablets!"], "apotheosis:sigil_of_socketing"),
            ("Dip Into Magic or Colony?", ["Want an unbreakable Eternal Stella on your Exo-Suit, or a Warlord Fortress? Check #6 Soulforge or #4 Warlord!"], "forbidden_arcanus:eternal_stella"),
        ],
    ))

    # 11. Arcane Citadel Archon (Wizardry / Magic Colony)
    chapters.append(make_playstyle_chapter(
        "11_arcane_citadel_archon", "colony_combat", 2, "Arcane Citadel Archon", "minecolonies:blockhutenchanter",
        ["Wizardry / Magic Colony: MineColonies (University, Enchanter, Alchemist, Barracks) + Ars Nouveau (Familiars & Spell Turrets) + Thaumaturge + Iron's Spells + Cataclysm: Spellbooks + Apotheosis."],
        "ars_nouveau:worn_notebook",
        spine=[
            ("Found the Arcane Academy", ["Place your MineColonies Town Hall + Farmer's Delight kitchen alongside Ars Imbuement."], "minecolonies:blockhuttownhall"),
            ("University, Enchanter & Alchemist", ["Unlock Colony University, Enchanter (Ancient Tomes!) and Alchemist + Drygmy shrines."], "minecolonies:blockhutenchanter"),
            ("Archmage Citadel Sanctum", ["Upgrade to a Tier 4-5 Citadel with Archmage Spell Book, Void Metal & Legendary Spells."], "ars_nouveau:archmage_spell_book"),
            ("Void Conclave & Eldritch Tomes", ["Combine Otherside Eldritch Manuscripts, Cataclysm: Spellbooks & Perfect Spell Gems."], "irons_spellbooks:eldritch_manuscript"),
            ("Grand Archon of Chaos", ["Lead your party against the Chaos Guardian backed by citadel banquets, brews & endgame magic."], "draconicevolution:chaos_shard"),
        ],
        upper_track=[
            ("Spell Turret Ramparts", ["Mount Ars Basic Spell Turrets onto Colony Guard Towers for automated defense."], "ars_nouveau:basic_spell_turret"),
            ("Apothic Academy Library", ["Build an Apothic Enchanting Library & Hellshelves/Seashelves inside your academy."], "apothic_enchanting:library"),
            ("Cataclysm Grimoires", ["Hunt Cataclysm bosses with colony feasts to forge Desert & Ignis Spellbooks."], "cataclysm_spellbooks:desert_spell_book"),
            ("Godforged Archon Robes", ["Socket Perfect Apotheosis Spell & Ward Gems for Draconic-parity survivability."], "apotheosis:godforged_pearl"),
            ("Astral Waystone Observatories", ["Plant Waystone observatories across Stellaris planets funded by your T5 Citadel."], "stellaris:desh_ingot"),
        ],
        lower_track=[
            ("Starbuncles & Iron's Scroll Forge", ["Pair Starbuncle delivery helpers with an Iron's Scroll Forge & Thaumaturge Crucible."], "irons_spellbooks:scroll_forge"),
            ("Colony Alchemist & Thaumium", ["Brew raid potions at your Colony Alchemist and smelt Thaumaturge Thaumium."], "minecolonies:blockhutalchemist"),
            ("Ancient Tomes & Upgrade Orbs", ["Turn Colony Ancient Tomes into Iron's Epic/Legendary Ink and Upgrade Orbs."], "minecolonies:ancienttome"),
            ("Tier 5 Citadel Garrison", ["Max out Barracks, Warehouse & Enchanter to keep your whole party supplied."], "minecolonies:blockhutbarracks"),
            ("Relics & Enderscape Mastery", ["Max out Relics skill trees and collect Enderscape Nebulite for endgame rituals."], "enderscape:nebulite"),
        ],
        synergies=[
            ("Ancient Tomes -> 2x Epic Ink", ["EMI Shortcut: MineColonies Ancient Tomes + Wizardry T1 craft 2x Iron's Spells Epic Ink directly!"], "irons_spellbooks:epic_ink"),
            ("Wizardry -> 2x Apothic Endshelf & Orbs", ["EMI Shortcut: Ars + Thaumaturge yield 4x Arcane Essence, 2x Upgrade Orbs & 2x Apothic Endshelves!"], "apothic_enchanting:endshelf"),
            ("Dip Into Magitek?", ["Want AE2 ME Source cells & Create automating your Wizard Citadel? Check #5 Techno-Arcanist or #12 Industrial Governor!"], "arseng:source_acceptor"),
        ],
    ))

    # 12. Industrial Governor / Factory Tycoon (Tech Colony)
    chapters.append(make_playstyle_chapter(
        "12_industrial_governor", "colony_combat", 3, "Industrial Governor", "minecolonies:blockhutwarehouse",
        ["Tech Colony: MineColonies (Warehouse, Couriers, Miners, Mechanic, Smeltery) + Create Trains + AE2 Warehouse Automation + Powah + Oritech + CC: Tweaked + Stellaris Spaceport."],
        None,
        spine=[
            ("Frontier Company Town", ["Deploy your MineColonies Town Hall & Warehouse supplied by Create waterwheels & Pipez."], "minecolonies:blockhutwarehouse"),
            ("Create Freight Rail Metropolis", ["Run Create Trains hauling raw resources directly into your Tier 3 Colony Warehouse."], "create:track"),
            ("AE2 Automated Civic Grid", ["Bridge AE2 Pattern Providers & Oritech multiblocks straight into your Colony Warehouse!"], "ae2:pattern_provider"),
            ("Oritech Nuclear & Quantum", ["Energize your metropolis with Oritech Plutonium, Powah Nitro & AE2 Quantum Bridges."], "powah:crystal_nitro"),
            ("Colony Spaceport & Energy Core", ["Launch Stellaris Rockets from your city Spaceport and anchor it with a Draconic Energy Core!"], "stellaris:rocket_launch_pad"),
        ],
        upper_track=[
            ("Structurize & Domum Industry", ["Scale city building with a Structurize Build Tool & Domum Architect's Cutter."], "domum_ornamentum:architectscutter"),
            ("Powah! Civic Power Grid", ["Electrify districts and wireless Player Transmitters with Powah Energized Steel."], "powah:steel_energized"),
            ("CC: Tweaked City Dashboards", ["Monitor Warehouse inventory, rail schedules & reactors on CC: Tweaked computers."], "computercraft:computer_normal"),
            ("Oritech Nuclear Plant", ["Scale up to an Oritech Nuclear Reactor & Particle Accelerator."], "oritech:plutonium_pellet"),
            ("Draconic Metropolis Core", ["Build a Draconic Energy Core and lead the final Chaos Guardian expedition."], "draconicevolution:energy_core"),
        ],
        lower_track=[
            ("Sophisticated Storage & Pipez", ["Sort colony output via Pipez into a Sophisticated Storage Controller."], "sophisticatedstorage:controller"),
            ("AE2 Storage Bus Bridge", ["Attach an AE2 Storage Bus to your Warehouse & Sophisticated racks."], "ae2:storage_bus"),
            ("HNN & Auto-Supplied Barracks", ["Stream Hostile Neural Networks loot & Tesseract drops straight into Barracks restocks."], "hostilenetworks:loot_fabricator"),
            ("Oritech Exo-Suit & Wireless ME", ["Equip an Oritech Exo-Suit & AE2 Wireless Universal Terminal to govern from anywhere."], "oritech:exo_chestplate"),
            ("Off-World Space Colonies", ["Establish Moon, Mars, Venus & Mercury outposts shipping Desh & Corronium home."], "stellaris:rocket_station"),
        ],
        synergies=[
            ("Create + Powah -> 2x Oritech Cores", ["EMI Shortcut: Create Brass Casing + Powah Energized Steel craft 2x Oritech Cores; Precision Mechanisms stamp 2x AE2 Processors!"], "oritech:machine_core_2"),
            ("Warehouse Bus & 2x Rocket Engines", ["EMI Shortcut: Sophisticated + Pipez craft 2x AE2 Storage Buses; Tech T4 + Realm T4 craft 2x Stellaris Rocket Engines!"], "stellaris:rocket_engine"),
            ("Dip Into Magic or Combat?", ["Want Arcane Turrets or Harbinger Mech gear defending your city? Check #11 Arcane Citadel or #10 Mecha Warlord!"], "ars_nouveau:basic_spell_turret"),
        ],
    ))

    # Write files cleanly
    os.makedirs(CHAPTER_DIR, exist_ok=True)
    for existing in os.listdir(CHAPTER_DIR):
        if existing.endswith(".snbt"):
            os.remove(os.path.join(CHAPTER_DIR, existing))

    data_snbt = (
        "{\n"
        '\tdefault_autoclaim_rewards: "disabled"\n'
        "\tdefault_consume_items: false\n"
        "\tdefault_quest_disable_jei: false\n"
        '\tdefault_quest_shape: "circle"\n'
        "\tdefault_reward_team: false\n"
        "\tdetection_delay: 20\n"
        "\tdrop_book_on_death: false\n"
        "\tdrop_loot_crates: false\n"
        "\temergency_items_cooldown: 300\n"
        "\tgrid_scale: 0.5d\n"
        '\ticon: { id: "vyx:tier_5_catalyst" }\n'
        '\tlock_message: ""\n'
        "\tloot_crate_no_drop: {\n"
        "\t\tboss: 0\n"
        "\t\tmonster: 600\n"
        "\t\tpassive: 4000\n"
        "\t}\n"
        "\tpause_game: false\n"
        '\tprogression_mode: "linear"\n'
        "\tshow_lock_icons: true\n"
        '\ttitle: "Vyx-Craft"\n'
        "\tversion: 13\n"
        "}\n"
    )
    with open(os.path.join(QUEST_DIR, "data.snbt"), "w", encoding="utf-8") as f:
        f.write(data_snbt)

    cg_entries = [f'\t\t{{ id: "{group_id_map[k]}", title: "{esc(t)}" }}' for k, t in groups]
    cg_snbt = "{\n\tchapter_groups: [\n" + "\n".join(cg_entries) + "\n\t]\n}\n"
    with open(os.path.join(QUEST_DIR, "chapter_groups.snbt"), "w", encoding="utf-8") as f:
        f.write(cg_snbt)

    total_quests = 0
    for ch in chapters:
        snbt = build_chapter_snbt(ch, group_id_map)
        out = os.path.join(CHAPTER_DIR, f"{ch['filename']}.snbt")
        with open(out, "w", encoding="utf-8") as f:
            f.write(snbt)
        total_quests += len(ch["quests"])

    print(
        f"Generated {len(chapters)} FTB Quests chapters ({total_quests} total quests, "
        f"{len(SEEN_IDS)} unique hex IDs, {CHECKED_ITEMS} mod item references)!"
    )


if __name__ == "__main__":
    main()
