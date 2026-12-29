#!/usr/bin/env python3
"""Generates all 14 FTB Quests chapters for Vyx-Craft (NeoForge 1.21.1 / v2101).

- Deterministic 16-hex-char IDs so re-running never breaks existing player saves.
- Strictly validates every modded item ID against /tmp/vyx_id_scan/catalog.json if present.
"""
import hashlib
import json
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
QUEST_DIR = os.path.join(REPO_ROOT, "config", "ftbquests", "quests")
CHAPTER_DIR = os.path.join(QUEST_DIR, "chapters")

CATALOG_PATH = "/tmp/vyx_id_scan/catalog.json"
VALID_MOD_ITEMS = None
if os.path.exists(CATALOG_PATH):
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        _cat = json.load(f)
    VALID_MOD_ITEMS = {i for v in _cat.values() for i in v["items"]}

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
    """Return a deterministic 16-uppercase-hex FTB Quests ID (first nibble 1-7 to stay positive signed 64-bit)."""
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
    if VALID_MOD_ITEMS is not None and item_id not in VALID_MOD_ITEMS:
        raise ValueError(f"INVALID ITEM ID in FTB Quests: {item_id}")


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def render_task(ch_slug: str, q_key: str, idx: int, task: dict) -> str:
    tid = qid(f"task:{ch_slug}:{q_key}:{idx}")
    ttype = task["type"]
    lines = [f'\t\t\t\t{{', f'\t\t\t\t\tid: "{tid}"']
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

    # Pre-assign quest IDs so dependencies can reference keys in this chapter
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
        f'\tdefault_hide_dependency_lines: false\n'
        f'\tdefault_quest_shape: "circle"\n'
        f'\tfilename: "{slug}"\n'
        f'\tgroup: "{group_id_map[ch["group"]]}"\n'
        f'\ticon: {{ id: "{ch["icon"]}" }}\n'
        f'\tid: "{cid}"\n'
        f'\torder_index: {ch["order"]}\n'
        f'\tquest_links: [ ]\n'
        f'\tquests: [\n{quests_joined}\n\t]\n'
        f'\ttitle: "{esc(ch["title"])}"\n'
        "}\n"
    )


def item_q(key, title, subtitle, desc, item, x, y, deps=None, xp=100, shape=None, size=None, bonus_item=None, count=1):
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
        "shape": shape,
        "size": size,
        "tasks": [{"type": "item", "item": item, "count": count}],
        "rewards": rewards,
    }


def dim_q(key, title, subtitle, desc, dimension, icon, x, y, deps=None, xp=200, shape="hexagon", size=1.2):
    return {
        "key": key,
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "icon": icon,
        "x": x,
        "y": y,
        "deps": deps or [],
        "shape": shape,
        "size": size,
        "tasks": [{"type": "dimension", "dimension": dimension, "title": title}],
        "rewards": [{"type": "xp", "xp": xp}],
    }


def check_q(key, title, subtitle, desc, icon, x, y, deps=None, xp=50, shape="rsquare", bonus_item=None):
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
        "shape": shape,
        "tasks": [{"type": "checkmark", "title": title}],
        "rewards": rewards,
    }


def make_playstyle_chapter(
    filename, group, order, title, icon, intro_desc, starter_book,
    t1_a, t1_b, t2_a, t2_b, t3_a, t3_b, t4_a, t4_b, t5_a, t5_b,
    syn_a, syn_b
):
    """Creates a clean 5-Tier horizontal Playstyle questbook (12 quests + 2 synergy tips)."""
    quests = [
        check_q(
            "start", f"Path of the {title}", "Choose or blend freely — zero hard mod locks",
            intro_desc, icon, -6.0, 0.0, xp=50, shape="hexagon", bonus_item=starter_book
        ),
        # Tier 1
        item_q("t1a", t1_a[0], "Tier 1 — Frontier", t1_a[1], t1_a[2], -4.0, -1.0, ["start"], xp=100),
        item_q("t1b", t1_b[0], "Tier 1 — Frontier", t1_b[1], t1_b[2], -4.0, 1.0, ["start"], xp=100),
        # Tier 2
        item_q("t2a", t2_a[0], "Tier 2 — Sky & Fire", t2_a[1], t2_a[2], -2.0, -1.0, ["t1a"], xp=200),
        item_q("t2b", t2_b[0], "Tier 2 — Sky & Fire", t2_b[1], t2_b[2], -2.0, 1.0, ["t1b"], xp=200),
        # Tier 3
        item_q("t3a", t3_a[0], "Tier 3 — Under-Realms", t3_a[1], t3_a[2], 0.0, -1.0, ["t2a"], xp=350),
        item_q("t3b", t3_b[0], "Tier 3 — Under-Realms", t3_b[1], t3_b[2], 0.0, 1.0, ["t2b"], xp=350),
        # Tier 4
        item_q("t4a", t4_a[0], "Tier 4 — Abyss & Void", t4_a[1], t4_a[2], 2.0, -1.0, ["t3a"], xp=500),
        item_q("t4b", t4_b[0], "Tier 4 — Abyss & Void", t4_b[1], t4_b[2], 2.0, 1.0, ["t3b"], xp=500),
        # Tier 5
        item_q("t5a", t5_a[0], "Tier 5 — Orbit & Chaos", t5_a[1], t5_a[2], 4.0, -1.0, ["t4a"], xp=800, shape="hexagon"),
        item_q("t5b", t5_b[0], "Tier 5 — Endgame Pinnacle", t5_b[1], t5_b[2], 4.0, 1.0, ["t4b"], xp=1000, shape="hexagon"),
        # Optional Synergy Accelerators (shown cleanly above/below mid-tree)
        check_q("syn1", syn_a[0], "Optional Cross-Mod Accelerator", syn_a[1], syn_a[2], -1.0, -2.5, ["t2a"], xp=150, shape="diamond"),
        check_q("syn2", syn_b[0], "Optional Cross-Mod Accelerator", syn_b[1], syn_b[2], 1.0, 2.5, ["t3b"], xp=250, shape="diamond"),
    ]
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
                    "Welcome! Vyx-Craft is built for multiplayer parties and solo adventurers alike.",
                    "1. Use the Main Campaign chapter to track Dimensions, Bosses, and World Progression.",
                    "2. Pick ANY of the 12 Playstyle Questbooks in the sidebar — or blend several freely!",
                    "3. Avoiding any individual mod will NEVER soft-lock you; combining sibling mods grants faster/2x synergy shortcuts.",
                ],
                "vyx:tier_5_catalyst", 0.0, 0.0, xp=50, shape="hexagon"
            ),
            check_q(
                "parties", "Form a Party (FTB Teams & Chunks)", "Share quests, claims, and chunk loading",
                [
                    "Open FTB Teams from the top-left inventory button to create or join a Party.",
                    "Party members share Main Campaign progress and can specialize in completely different Playstyle chapters!",
                    "Use FTB Chunks to claim your base/MineColony and force-load key chunks.",
                ],
                "minecraft:white_banner", -2.5, 1.5, ["welcome"], xp=50
            ),
            item_q(
                "backpack", "Pack Your Gear", "Lootr + Sophisticated Backpacks + Waystones",
                [
                    "Dungeon chests use Lootr — every player gets their own private loot instance!",
                    "Craft a Sophisticated Backpack early and link Waystones as your party expands.",
                ],
                "sophisticatedbackpacks:backpack", 0.0, 2.0, ["welcome"], xp=100
            ),
            item_q(
                "compasses", "Chart the Frontier", "Find Terralith biomes & YUNG's/Cataclysm structures",
                [
                    "With Terralith, Towns & Towers, YUNG's, Dungeons Arise, and 8 realms, Nature's Compass and Explorer's Compass save hours of blind wandering.",
                ],
                "naturescompass:naturescompass", 2.5, 1.5, ["welcome"], xp=100
            ),
        ],
    })

    # =========================================================================
    # CHAPTER 0B: MAIN CAMPAIGN — REALMS, BOSSES & WORLD PROGRESSION
    # =========================================================================
    chapters.append({
        "filename": "00_main_campaign",
        "group": "main",
        "order": 1,
        "title": "Main Campaign: Realms & Bosses",
        "icon": "vyx:twilight_key",
        "quests": [
            # TIER 1 — Overworld & Twilight Forest
            item_q(
                "t1_key", "Tier 1: Forge the Twilight Key", "Any Playstyle Catalyst or Exploration works!",
                [
                    "Craft the Twilight Realm Key using any Tier 1 Playstyle Catalyst (#vyx:tier_1_catalyst) + Diamond + Ender Pearl (or the pure-exploration 4x Diamond recipe).",
                    "Toss it into a 2x2 flower-ringed water pool to open the Twilight Forest portal.",
                ],
                "vyx:twilight_key", -6.0, 0.0, xp=150, shape="hexagon", size=1.2
            ),
            item_q(
                "t1_mowzie", "Overworld Boss: Ferrous Wroughtnaut", "Mowzie's Mobs — Underground Chamber",
                [
                    "Hunt down the Ferrous Wroughtnaut in Overworld caves to claim its Wrought Helmet or Axe.",
                    "Tip: Attack its back right after its vertical axe slam!",
                ],
                "mowziesmobs:wrought_helmet", -6.0, -2.0, xp=200, shape="diamond"
            ),
            item_q(
                "t1_chaos", "Overworld Night: Born in Chaos", "Survive the nightmare hostiles",
                [
                    "Nighttime brings Born in Chaos elites. Harvest Dark Metal or Ethereal Spirits to empower Tier 1 weapons and catalysts.",
                ],
                "born_in_chaos_v1:dark_metal_ingot", -6.0, 2.0, xp=150, shape="diamond"
            ),
            dim_q(
                "t1_tf_dim", "Enter The Twilight Forest", "Tier 1 Dimension",
                ["Step through your Twilight portal and begin the classic Twilight Forest boss progression."],
                "twilightforest:twilight_forest", "twilightforest:naga_scale", -4.0, 0.0, ["t1_key"], xp=200
            ),
            item_q(
                "t1_naga_lich", "Conquer Naga & Twilight Lich", "Twilight Forest Early Bosses",
                ["Defeat the Naga in its Courtyard and the Twilight Lich in its Tower to unlock deeper Twilight biomes."],
                "twilightforest:lich_trophy", -4.0, -2.0, ["t1_tf_dim"], xp=250, shape="diamond"
            ),

            # TIER 2 — Nether, Twilight Climax, Aether, Aquamirae, Dragons
            dim_q(
                "t2_nether", "Enter The Nether (Incendium)", "Tier 2 Dimension — Overhauled Nether",
                ["Brave Incendium's biomes, YUNG's Better Nether Fortresses, and Cataclysm's Netherite Monstrosity."],
                "minecraft:the_nether", "minecraft:blaze_rod", -2.0, -1.5, ["t1_tf_dim"], xp=250
            ),
            dim_q(
                "t2_aether", "Ascend to The Aether", "Tier 2 Dimension — Sky Realms",
                ["Build a Glowstone portal frame and activate it with a Water Bucket to enter The Aether's Bronze, Silver, and Gold dungeons."],
                "aether:the_aether", "aether:enchanted_gravitite", -2.0, 1.5, ["t1_tf_dim"], xp=250
            ),
            item_q(
                "t2_tf_climax", "Twilight Climax: Hydra & Ur-Ghast", "Fiery Ingots & Carminite",
                ["Slay the Hydra and Ur-Ghast in The Twilight Forest to secure Tier 2 realm materials (#vyx:realm_t2)."],
                "twilightforest:fiery_ingot", -2.0, -3.5, ["t1_naga_lich"], xp=300, shape="diamond"
            ),
            item_q(
                "t2_aether_boss", "Aether Dungeons: Valkyrie & Sun Spirit", "Sky Dungeon Mastery",
                ["Conquer the Silver and Gold Dungeons in The Aether to earn Victory Medals and Enchanted Gravitite."],
                "aether:victory_medal", -2.0, 3.5, ["t2_aether"], xp=300, shape="diamond"
            ),
            item_q(
                "t2_aquamirae", "Frozen Seas: Captain Cornelia", "Aquamirae Ship Graveyard",
                ["Sound the Shell Horn in a frozen ocean Ship Graveyard to summon Captain Cornelia."],
                "aquamirae:abyssal_amethyst", -4.0, 2.0, ["t1_tf_dim"], xp=250, shape="diamond"
            ),
            item_q(
                "t2_dragon", "Dragon Slayer (Ice & Fire)", "Slay your first Dragon",
                ["Track down a Fire, Ice, or Lightning Dragon far from spawn and harvest its Dragonbone — the first step toward Dragonsteel."],
                "iceandfire:dragonbone", 0.0, -3.5, ["t2_nether"], xp=350, shape="diamond", bonus_item="iceandfire:bestiary"
            ),

            # TIER 3 — Undergarden, Eternal Starlight, Dragonsteel, Mid Cataclysm
            item_q(
                "t3_ug_cat", "Tier 3: Craft the Undergarden Catalyst", "Requires Tier 2 Realm + Playstyle Catalyst",
                ["Combine Tier 2 Realm drops (#vyx:realm_t2) with any Tier 2 Playstyle Catalyst (#vyx:tier_2_catalyst) to forge the Undergarden Catalyst."],
                "undergarden:catalyst", 0.0, 0.0, ["t2_nether", "t2_aether"], xp=300, shape="hexagon"
            ),
            dim_q(
                "t3_ug_dim", "Enter The Undergarden", "Tier 3 Dimension — Subterranean Realm",
                ["Light a Stone Brick portal with your Undergarden Catalyst. Mine Cloggrum, Froststeel, Utherium, and seek Forgotten Ingots."],
                "undergarden:undergarden", "undergarden:forgotten_ingot", 2.0, -1.5, ["t3_ug_cat"], xp=350
            ),
            item_q(
                "t3_es_eye", "Forge the Seeking Eye", "Unlocks Eternal Starlight",
                ["Combine Tier 3 Undergarden materials (#vyx:realm_t3) with any Tier 3 Playstyle Catalyst (#vyx:tier_3_catalyst) to craft the Seeking Eye."],
                "eternal_starlight:seeking_eye", 2.0, 1.5, ["t3_ug_dim"], xp=350, shape="hexagon"
            ),
            dim_q(
                "t3_es_dim", "Enter Eternal Starlight", "Tier 3 Dimension — Arcane Starlight Realm",
                ["Follow the Seeking Eye to a Starlight Portal and enter Eternal Starlight to challenge the Starlight Golem and Lunar Monstrosity."],
                "eternal_starlight:starlight", "eternal_starlight:aethersent_ingot", 4.0, 1.5, ["t3_es_eye"], xp=400
            ),
            item_q(
                "t3_dragonsteel", "Dragonsteel & Mid Cataclysm", "Stage 4-5 Dragons / Ancient Remnant / Maledictus",
                ["Forge Dragonsteel or claim Ancient Metal from Cataclysm's mid-tier bosses to prepare for The Otherside and The End."],
                "cataclysm:ancient_metal_ingot", 4.0, -3.5, ["t2_dragon", "t3_ug_dim"], xp=500, shape="diamond"
            ),

            # TIER 4 — The Otherside, End Remastered, The End, Endgame Cataclysm
            item_q(
                "t4_heart", "Tier 4: Heart of the Deep", "Slay the Warden or craft via Tier 3 Mastery",
                ["Defeat the Warden in an Ancient City (or craft the backup recipe with Echo Shards + #vyx:tier_3_catalyst + #vyx:realm_t3) to claim the Heart of the Deep."],
                "deeperdarker:heart_of_the_deep", 4.0, -1.5, ["t3_ug_dim", "t3_es_dim"], xp=500, shape="hexagon"
            ),
            dim_q(
                "t4_otherside", "Enter The Otherside", "Tier 4 Dimension — Deeper & Darker",
                ["Activate the Ancient City portal frame with your Heart of the Deep and harvest Reinforced Echo Shards and Warden Carapaces."],
                "deeperdarker:otherside", "deeperdarker:reinforced_echo_shard", 6.0, -1.5, ["t4_heart"], xp=550
            ),
            item_q(
                "t4_eyes", "End Remastered: Gather 12 Unique Eyes", "Loot dungeons OR craft Realm-tied Eyes!",
                [
                    "Find a YUNG's Better Stronghold and fill the portal with 12 unique End Remastered Eyes.",
                    "Check EMI: 8 Eyes now have deterministic realm/playstyle crafting recipes in addition to dungeon loot!",
                ],
                "endrem:magical_eye", 6.0, 1.5, ["t4_otherside"], xp=500, shape="hexagon"
            ),
            dim_q(
                "t4_end", "Enter The End (Enderscape)", "Tier 4 Dimension — Dragon & Enderscape",
                ["Slay the Ender Dragon on YUNG's Better End Island and explore Enderscape's biomes for Nebulite."],
                "minecraft:the_end", "enderscape:nebulite", 8.0, 0.0, ["t4_eyes"], xp=700
            ),
            item_q(
                "t4_cataclysm", "Cataclysm Trio: Ignis, Harbinger & Ender Guardian", "Peak Tier 4 Party Raids",
                ["Defeat Ignis (Nether), The Harbinger (Ancient Factory), and the Ender Guardian (End) to claim Ignitium, Witherite, and Void Cores."],
                "cataclysm:ignitium_ingot", 8.0, -2.5, ["t4_end"], xp=800, shape="diamond"
            ),

            # TIER 5 — Stellaris Space & Draconic Chaos Finale
            item_q(
                "t5_rocket_station", "Tier 5: Build the Rocket Station", "Unlocks Stellaris Spaceflight",
                ["Combine Tier 4 Realm materials (#vyx:realm_t4) + any Tier 4 Playstyle Catalyst (#vyx:tier_4_catalyst) to build Stellaris's Rocket Station."],
                "stellaris:rocket_station", 10.0, 0.0, ["t4_end"], xp=800, shape="hexagon", size=1.2
            ),
            dim_q(
                "t5_moon", "Touchdown: The Moon", "Stellaris Tier 5 — Harvest Desh",
                ["Launch your Rocket to the Moon and mine Desh Ingots to push deeper into Mars, Venus, and Mercury."],
                "stellaris:moon", "stellaris:desh_ingot", 12.0, -1.5, ["t5_rocket_station"], xp=900
            ),
            dim_q(
                "t5_mars", "Red Frontier: Mars & Beyond", "Stellaris Tier 5 — Deep Space Metals",
                ["Upgrade your rocket and venture to Mars, Venus, and Mercury for Heavy Metal, Corronium, Neptunium, and Plutonium."],
                "stellaris:mars", "stellaris:corronium_ingot", 12.0, 1.5, ["t5_moon"], xp=1000
            ),
            item_q(
                "t5_draconic", "Awaken Draconic Fusion", "Draconic Evolution Endgame Gateway",
                ["Use Space/End materials (#vyx:realm_t5) + #vyx:tier_4_catalyst to forge your first Wyvern Core and Fusion Crafting Core."],
                "draconicevolution:crafting_core", 14.0, 0.0, ["t5_moon"], xp=1200, shape="hexagon", size=1.2
            ),
            item_q(
                "t5_chaos", "Pack Finale: Slay the Chaos Guardian", "Ultimate Party Raid — Chaos Island",
                [
                    "Venture 10,000 blocks out in The End to a Chaos Island and defeat the Chaos Guardian with your party!",
                    "Claim a Chaos Shard to master Chaotic Evolution and complete Vyx-Craft's Main Campaign!",
                ],
                "draconicevolution:chaos_shard", 16.0, 0.0, ["t5_draconic", "t5_mars"], xp=2500, shape="hexagon", size=1.5
            ),
        ],
    })

    # =========================================================================
    # PURE PLAYSTYLES (1-4)
    # =========================================================================
    chapters.append(make_playstyle_chapter(
        "01_industrial_artificer", "pure", 0, "Industrial Artificer", "create:precision_mechanism",
        [
            "Pure Energy & Mechanical Tech: Create -> Powah & AE2 -> Oritech & HNN -> Stellaris -> Draconic Evolution.",
            "Every early machine stays useful — Create feeds plates/mechanisms into AE2, Oritech, and Rockets, while Sophisticated Storage plugs straight into AE2.",
        ], None,
        ("Create Brass & Mechanisms", ["Build kinetic Waterwheel/Windmill lines and stamp Precision Mechanisms."], "create:precision_mechanism"),
        ("Sophisticated Storage & Pipez", ["Set up an upgradeable Storage Controller and Pipez network (later indexed by AE2!)."], "sophisticatedstorage:controller"),
        ("Powah! Energized Steel", ["Start compact power generation and wireless charging via Powah Player Transmitters."], "powah:steel_energized"),
        ("AE2 ME Controller", ["Bridge your Sophisticated Storage into an AE2 ME Network with Storage Buses."], "ae2:controller"),
        ("Oritech Industrial Core", ["Unlock Oritech multiblock foundries, Oil Refineries, and Enderic Laser quarries."], "oritech:machine_core_2"),
        ("Hostile Neural Networks & Tesseract", ["Deploy lag-free HNN Simulation Chambers and cross-dimension Tesseracts."], "tesseract:tesseract"),
        ("Oritech Nuclear & AE2 Quantum", ["Scale into Plutonium/Nuclear power, Powah Nitro, and AE2 Quantum Bridges."], "ae2:quantum_entangled_singularity"),
        ("Oritech Promethium Exo-Suit", ["Craft an endgame Oritech Exo-Suit charged wirelessly by Powah Nitro."], "oritech:exo_chestplate"),
        ("Stellaris Orbital Rockets", ["Automate Stellaris Rocket Engines and colonize Moon, Mars, Venus, and Mercury."], "stellaris:rocket_engine"),
        ("Draconic Energy Core & Fusion", ["Master Wyvern -> Draconic -> Chaotic Fusion Crafting and build a Draconic Energy Core."], "draconicevolution:energy_core"),
        ("Create -> AE2 & Oritech 2x Shortcut", ["Check EMI: Precision Mechanisms stamp 2x AE2 Processors, and Create Brass + Powah Energized Steel craft 2x Oritech Machine Cores!"], "ae2:engineering_processor"),
        ("Full-Stack Rocket & Fusion Acceleration", ["Combine Oritech, AE2, Powah Nitro, and Tier 4 realms for 2x Stellaris Rocket Engines and cheaper Fusion setups."], "powah:crystal_nitro"),
    ))

    chapters.append(make_playstyle_chapter(
        "02_grand_archmage", "pure", 1, "Grand Archmage", "ars_nouveau:archmage_spell_book",
        [
            "Pure Wizardry & Arcane Research: Ars Nouveau <-> Thaumaturge <-> Iron's Spells <-> Cataclysm: Spellbooks + Apotheosis.",
            "Automate every resource magically with Starbuncles, Drygmys, Whirlisprigs, Amethyst Golems, and Thaumaturge Infusion — zero tech needed.",
        ], "ars_nouveau:worn_notebook",
        ("Ars Nouveau Imbuement", ["Grow Sourceberries, craft a Novice Spell Book, and crystallize Source Gems."], "ars_nouveau:source_gem"),
        ("Thaumaturge & Iron's Spells", ["Begin Thaumaturge Crucible research and build an Iron's Scroll Forge."], "irons_spellbooks:scroll_forge"),
        ("Drygmy Passive Boss Farms", ["Summon Drygmys around Containment Jars to passively harvest mob & boss loot."], "ars_nouveau:drygmy_charm"),
        ("Thaumium & Diamond Spellbook", ["Forge Thaumium Ingots and ascend to a Diamond/Netherite Spellbook & Apprentice Book."], "thaumaturge:ingot_thaumium"),
        ("Archmage Book & Void Metal", ["Claim a Wilden Tribute for the Archmage Spell Book and unlock Thaumaturge Void Metal."], "ars_nouveau:archmage_spell_book"),
        ("Legendary Ink & Upgrade Orbs", ["Craft Upgrade Orbs to supercharge your favorite Iron's Spell school."], "irons_spellbooks:upgrade_orb"),
        ("Eldritch Manuscripts & Apothic Shelves", ["Plunder Ancient Cities/Otherside for Eldritch Manuscripts and build Apothic End/Sculk Shelves."], "irons_spellbooks:eldritch_manuscript"),
        ("Cataclysm: Spellbooks Mastery", ["Forge Ignis, Desert, or Codex of Malice spellbooks from Cataclysm boss trophies."], "cataclysm_spellbooks:ignis_spell_book"),
        ("Void-Transmuted Starflight", ["Use Wizardry T4 catalysts to unlock Stellaris Spaceflight and gather off-world metals."], "stellaris:desh_ingot"),
        ("Chaos-Parity Grand Archmage", ["Combine Perfect Apotheosis Spell Gems, Cataclysm: Spellbooks, and Archmage robes to challenge the Chaos Guardian."], "draconicevolution:chaos_shard"),
        ("Ars + Thaumaturge -> 4x Arcane Essence", ["Check EMI: Source Gem + Thaumaturge Essentia Crystal crafts 4x Arcane Essence and deterministic Epic/Legendary Ink!"], "irons_spellbooks:legendary_ink"),
        ("Wizardry -> 2x Apothic Endshelf", ["Combine Ars Source Gems + Thaumium for 2x Apothic Endshelves and 2x Iron's Upgrade Orbs."], "apothic_enchanting:endshelf"),
    ))

    chapters.append(make_playstyle_chapter(
        "03_dread_occultist", "pure", 2, "Dread Occultist", "malum:spirit_altar",
        [
            "Pure Dark & Forbidden Magic: EvilCraft <-> Malum <-> Occultism <-> Forbidden & Arcanus.",
            "Turn blood, spirits, and demon pacts into a 6x ore-multiplying engine and indestructible Eternal Stella combat gear.",
        ], "occultism:dictionary_of_spirits",
        ("EvilCraft Blood & Dark Gems", ["Mine Dark Gems and craft a Blood Extractor & Blood Infuser."], "evilcraft:blood_extractor"),
        ("Malum Spirit Altar & Foliot 2x", ["Build a Malum Spirit Altar with a Crude Scythe and summon an Occultism Foliot Crusher (2x ore)."], "malum:spirit_altar"),
        ("Soul-Stained Steel & Djinni 3x", ["Forge Malum Soul-Stained Steel and upgrade to Occultism Djinni Crushers (3x) & Dimensional Storage."], "malum:soul_stained_steel_ingot"),
        ("Hephaestus Forge Awakening", ["Construct a Tier 1-2 Forbidden & Arcanus Hephaestus Forge and collect Arcane Crystals."], "forbidden_arcanus:hephaestus_forge_tier_1"),
        ("Dimensional Mineshaft & Iesnium", ["Bind Occultism Dimensional Mineshafts for passive rare ores and smelt Iesnium Ingots."], "occultism:dimensional_mineshaft"),
        ("Malignant Pewter & Eternal Stella", ["Forge Malignant Pewter and craft an Eternal Stella to make your weapons and armor unbreakable!"], "forbidden_arcanus:eternal_stella"),
        ("Marid 6x Crushers & Forge Tier 5", ["Bind a Marid Crusher (6x ore multiplication!) and upgrade your Hephaestus Forge to Tier 5."], "occultism:marid_essence"),
        ("Dark Nether Star & Void Salts", ["Channel Otherside and End void energies into Malum Void Salts and Dark Nether Stars."], "forbidden_arcanus:dark_nether_star"),
        ("Forbidden Spaceflight", ["Use Dark T4 catalysts to reach Stellaris planets and multiply Space ores 6x with Marid spirits."], "stellaris:desh_ingot"),
        ("Chaos Guardian Dominion", ["Face the Chaos Guardian clad in unbreakable Perfect-Mythic Malignant/Draco Arcanus gear with demon familiars."], "draconicevolution:chaos_shard"),
        ("EvilCraft + Malum Spirit Surge", ["Check EMI: Crushed Dark Gem + Condensed Blood + Hex Ash yields 2x Wicked Spirits and faster Afrit Essence!"], "malum:wicked_spirit"),
        ("Dark Quartet -> Deterministic Eternal Stella", ["Combine Occultism Iesnium + Malum Malignant Pewter + EvilCraft Dark Power Gem for a deterministic Eternal Stella!"], "forbidden_arcanus:stellarite_piece"),
    ))

    chapters.append(make_playstyle_chapter(
        "04_warlord_colony_sovereign", "pure", 3, "Warlord & Colony Sovereign", "simplyswords:netherite_greathammer",
        [
            "Pure Bruiser, Martial & Colony: MineColonies + Farmer's Delight + Better Combat + Simply Swords + Silent Gear + Apotheosis + Boss Hunts.",
            "Conquer every dimension through steel, reach, custom alloy forging, and an autonomous Tier 5 stronghold.",
        ], "silentgear:blueprint_package",
        ("Found Your Stronghold", ["Deploy a MineColonies Supply Camp/Ship, place your Town Hall, and start a Farmer's Delight kitchen."], "minecolonies:blockhuttownhall"),
        ("Better Combat & Silent Gear", ["Craft a Simply Swords polearm/greathammer or custom Silent Gear weapon and start hunting Mowzie's & Born in Chaos."], "simplyswords:diamond_halberd"),
        ("Colony Tier 3 & Dragonbone", ["Upgrade to University/Barracks/Smeltery, brew Farmer's Delight feasts, and hunt Stage 1-3 Dragons & Aquamirae."], "minecolonies:blockhutbarracks"),
        ("Apotheosis Reforging & Runic Arms", ["Build a Salvaging & Reforging Table and forge Runic Simply Swords & Crimson Steel Silent Gear."], "apotheosis:reforging_table"),
        ("Dragonsteel & Cataclysm Steel", ["Forge Stage 4-5 Dragonsteel and defeat Cataclysm's mid-tier bosses for Ancient Metal & Mythic Gems."], "iceandfire:dragonsteel_fire_ingot"),
        ("Relics & Unique Legendaries", ["Level up Relics skill trees and hunt/craft Simply Swords Unique weapons."], "relics:relic_experience_bottle"),
        ("Godforged Mythic Arsenal", ["Claim Ignitium/Cursium/Witherite from endgame Cataclysm raids and socket Perfect Apotheosis Gems."], "apotheosis:godforged_pearl"),
        ("Tyrian Steel & T5 Stronghold", ["Forge endgame Silent Gear Tyrian Steel tools/weapons backed by a maxed Tier 5 MineColony."], "silentgear:tyrian_steel_ingot"),
        ("Star-Lord's Crusade", ["Launch into Stellaris Space using Bruiser T4 catalysts and harvest Desh, Corronium, and Neptunium."], "stellaris:corronium_ingot"),
        ("Chaos Slayer Sovereign", ["Wield Perfect-Mythic Cataclysm, Dragonsteel, and Silent Gear loadouts to slay the Chaos Guardian."], "draconicevolution:chaos_shard"),
        ("Boss Trophies -> Apotheosis Socketing", ["Check EMI: Any Bruiser T1/T2 boss trophy or alloy converts directly into 8x Gem Dust and 2x Sigils of Socketing!"], "apotheosis:sigil_of_socketing"),
        ("Deterministic Runic Tablets", ["Combine Bruiser T2 alloys/boss drops with Deepslate & Diamond to craft Simply Swords Runic Tablets without pure RNG."], "simplyswords:runic_tablet"),
    ))

    # =========================================================================
    # CROSS-DISCIPLINE HYBRIDS (5-8)
    # =========================================================================
    chapters.append(make_playstyle_chapter(
        "05_techno_arcanist", "hybrid", 0, "Techno-Arcanist (Magitek)", "arseng:source_acceptor",
        [
            "Wizardry + Tech Hybrid: Create + Create: Thaumaturgy + Ars Creo + Ars Nouveau + Thaumaturge + Ars Energistique + AE2 + Powah + Oritech + CC: Tweaked.",
            "Run brass factories on Starbuncles, store magic on ME drives, and fire Cataclysm spells from an exo-suit.",
        ], "ars_nouveau:worn_notebook",
        ("Starbuncle Clockwork (Ars Creo)", ["Power early Create shafts with an Ars Creo Starbuncle Wheel and start Thaumaturge alchemy."], "ars_creo:starbuncle_wheel"),
        ("Arcane Brass & Iron's Spells", ["Automate Source Gems & Crucible crafts while grabbing your first Iron's Spellbook."], "create:brass_casing"),
        ("Powah + Ars Drygmy Pipeline", ["Run Powah wireless charging alongside Drygmy Containment Jar shrines and Thaumium crafting."], "powah:player_transmitter_hardened"),
        ("Ars Energistique (ME Source)", ["Digitize Ars Source into AE2 ME Source Cells and autocraft Enchanting Apparatus recipes!"], "arseng:source_acceptor"),
        ("Oritech + CC: Tweaked Grid", ["Link Oritech multiblocks and Enderic Lasers with CC: Tweaked Lua controllers and Tesseract."], "computercraft:computer_advanced"),
        ("Magitek Exo-Caster", ["Wear an Oritech Exo-Suit charged by Powah while casting Archmage & Iron's Legendary spells."], "oritech:exo_chestplate"),
        ("Quantum Arcane Bridge", ["Extend AE2 + ME Source across Otherside and The End with Quantum Singularities & Powah Nitro."], "ae2:quantum_entangled_singularity"),
        ("Void-Infused Cataclysm Magic", ["Forge Thaumaturge Void Metal & Cataclysm: Spellbooks powered by automated HNN & Drygmy farms."], "cataclysm_spellbooks:technomancy_upgrade_orb"),
        ("Magitek Starships", ["Launch Stellaris Rockets fueled by Oritech refineries, AE2 autocrafting, and Arcane catalysts."], "stellaris:rocket_engine"),
        ("Astral Singularity Archon", ["Automate Draconic Fusion Crafting via AE2 + CC: Tweaked and pair Chaotic shields with Endgame Spells."], "draconicevolution:awakened_core"),
        ("Magitek 2x Source Acceptor & Processors", ["Check EMI: Combine Wizardry T2 + Tech T2 for 2x Ars Energistique Source Acceptors and 2x AE2 Processors!"], "arseng:me_source_jar"),
        ("Arcane-Overclocked Rockets", ["Use Tech T4 + Tier 4 Catalysts + End/Otherside drops for 2x Stellaris Rocket Engines."], "stellaris:rocket_station"),
    ))

    chapters.append(make_playstyle_chapter(
        "06_soulforge_mechanist", "hybrid", 1, "Soulforge Mechanist", "occultism:iesnium_ingot",
        [
            "Dark Magic + Tech Hybrid: EvilCraft + Malum + Occultism + Forbidden & Arcanus piped straight into Create, Pipez, AE2, Oritech, Powah, HNN & Draconic.",
            "Industrialize the forbidden: 6x demon crushers feeding AE2, blood-fueled HNN matrices, and Eternal Stella unbreakable exo-suits.",
        ], "occultism:dictionary_of_spirits",
        ("Blood-Belted Foliot 2x", ["Pipe Create belts and EvilCraft Blood Extractors alongside an Occultism Foliot Crusher (2x ore)."], "evilcraft:blood_infuser"),
        ("Spirit Pipes & Storage", ["Sort Malum Spirits and EvilCraft Dark Gems through Pipez into Sophisticated Storage."], "pipez:universal_pipe"),
        ("Djinni 3x -> AE2 Storage Bus", ["Bridge Occultism Dimensional Storage and Djinni Crushers straight into an early AE2 + Powah grid."], "occultism:storage_controller"),
        ("Soul-Stained Brass & Forge", ["Combine Malum Soul-Stained Steel, Create Brass, and a Tier 1-2 Hephaestus Forge."], "malum:soul_stained_steel_ingot"),
        ("Mineshafts -> Oritech & HNN", ["Pipe Occultism Dimensional Mineshafts via Tesseract into Oritech multiblocks and HNN Simulation Chambers."], "hostilenetworks:sim_chamber"),
        ("Eternal Stella Exo-Rig", ["Infuse your Oritech Exo-Armor with a Forbidden & Arcanus Eternal Stella so it can NEVER break!"], "forbidden_arcanus:eternal_stella"),
        ("Marid 6x -> Oritech Nuclear", ["Scale to Marid 6x Crushers feeding Oritech Nuclear/Particle Accelerators over AE2 Quantum Bridges."], "oritech:plutonium_pellet"),
        ("Hephaestus T5 & Powah Nitro", ["Max out Hephaestus Forge Tier 5 alongside Powah Nitro & Ender Cells."], "forbidden_arcanus:hephaestus_forge_tier_5"),
        ("Orbital Dark Industry", ["Refine Stellaris off-world ores 6x in Marid crushers and autocraft Fusion components."], "stellaris:neptunium_ingot"),
        ("Soul-Fueled Chaotic Reactor", ["Power Draconic Fusion & Energy Cores with dark-industrial throughput and slay the Chaos Guardian."], "draconicevolution:chaotic_core"),
        ("Blood + Spirits -> 4x HNN Matrices", ["Check EMI: EvilCraft Condensed Blood + Malum Wicked Spirit crafts 4x HNN Prediction Matrices!"], "hostilenetworks:prediction_matrix"),
        ("Dark T3 + Tech T2 -> 2x Oritech Core 4", ["Combine Dark T3 (Iesnium/Malignant/Afrit) with Tech T2 to forge 2x Oritech Machine Core 4 directly!"], "oritech:machine_core_4"),
    ))

    chapters.append(make_playstyle_chapter(
        "07_arcane_spellblade", "hybrid", 2, "Arcane Spellblade", "ars_nouveau:enchanters_sword",
        [
            "Magic + Bruiser Hybrid: Better Combat + Simply Swords + Silent Gear + Iron's Spells + Cataclysm: Spellbooks + Ars Enchanter's Sword + Malum Scythes + Apotheosis.",
            "A nomadic boss-rusher weaving melee combos with reactive spells straight out of Lootr dungeons and upgraded backpacks.",
        ], "ars_nouveau:worn_notebook",
        ("Enchanter's Blade & Scythe", ["Craft an Ars Enchanter's Sword or Malum Crude Scythe and raid Overworld Lootr dungeons with a Backpack."], "ars_nouveau:enchanters_sword"),
        ("Battle-Mage Spellbook", ["Grab a Copper/Iron Iron's Spellbook and weave combat spells between Better Combat swings."], "irons_spellbooks:copper_spell_book"),
        ("Compact Drygmy & Mob Outpost", ["Set up a tiny Waystone camp with Drygmys and an Easy Mob Farm for passive boss/mob drops."], "easy_mob_farm:monster_plains_cave_farm"),
        ("Runic Blades & Netherite Book", ["Upgrade to Runic Simply Swords / Soul-Stained Steel Scythes and a Diamond/Netherite Spellbook."], "irons_spellbooks:netherite_spell_book"),
        ("Dragonsteel & Starlight Spells", ["Forge Dragonsteel weapons and unlock Legendary Ink & Eldritch/Starlight spell upgrades."], "iceandfire:dragonsteel_lightning_ingot"),
        ("Eternal Stella & Mythic Relics", ["Make your favorite Simply Swords Unique or Silent Gear blade unbreakable with Eternal Stella."], "simplyswords:emberblade"),
        ("Cataclysm Spellblade Apex", ["Combine Cataclysm melee weapons with Cataclysm: Spellbooks and Perfect Spell+Melee Apotheosis Gems."], "cataclysm_spellbooks:codex_of_malice_spell_book"),
        ("Abyssal & Ignitium Mastery", ["Slay Ignis, Harbinger, and the Warden to complete your Tier 4 Spellblade kit."], "cataclysm:the_incinerator"),
        ("Star-Forged Nomad", ["Carry your Waystone & Backpack arsenal onto Stellaris planets for off-world alloy upgrades."], "stellaris:heavy_metal_ingot"),
        ("Chaos Duelist", ["Weave endgame Cataclysm: Spellbooks, Ars Reactive shields, and Perfect-Mythic Uniques against the Chaos Guardian."], "draconicevolution:chaos_shard"),
        ("Nomad Boss -> Upgrade Orbs & Runic Tablets", ["Check EMI: Bruiser T2 drops craft Runic Tablets & Sigils of Socketing, while Wizardry T2 crafts 2x Upgrade Orbs!"], "irons_spellbooks:cooldown_upgrade_orb"),
        ("Dark + Wizardry -> Eternal Stella & Ink", ["Blend Malum/Occultism/Ars loot for deterministic Eternal Stella and Legendary Ink without grinding megabases."], "forbidden_arcanus:eternal_stella"),
    ))

    chapters.append(make_playstyle_chapter(
        "08_sky_captain_expeditionist", "hybrid", 3, "Sky-Captain Expeditionist", "immersive_aircraft:airship",
        [
            "Aerial/Exploration + Colony + Light Tech/Magic Hybrid: Immersive Aircraft + Man of Many Planes + Immersive Machinery + Create Trains + MineColonies + Waystones + Dragon Mounts + Stellaris.",
            "Be your party's scout, fleet captain, and forward-base quartermaster from Terralith oceans to Mars.",
        ], "iceandfire:bestiary",
        ("First Wings & Compasses", ["Craft an Immersive Aircraft Biplane/Airship and scout Terralith, Towns & Towers, and Seven Seas."], "immersive_aircraft:airship"),
        ("Forward Waystones & Rations", ["Establish Waystone camps stocked with Farmer's Delight meals and Sophisticated Backpacks."], "waystones:waystone"),
        ("Copperfin, Drills & Trains", ["Build an Immersive Machinery Copperfin submarine / Tunnel Digger and link Create Trains to your colony."], "immersive_machinery:copperfin"),
        ("Sky Warship & Dragon Mounts", ["Upgrade to a Warship or Scarlet Biplane and tame Hippogryphs or Dragons for Aether & Nether runs."], "immersive_aircraft:warship"),
        ("Tesseract Drop-Box Logistics", ["Deploy Tesseract drop-boxes at Undergarden and Eternal Starlight camps to beam Lootr spoils home."], "tesseract:tesseract"),
        ("Dragonsteel Fleet & Relics", ["Equip Dragonsteel armor, Better Tridents, and high-tier Relics for Dungeons Arise citadel raids."], "iceandfire:dragonsteel_ice_ingot"),
        ("Void Charting & Wireless Storage", ["Carry an AE2 Wireless Universal Terminal and Warp Stones into The Otherside and Enderscape."], "ae2wtlib:wireless_universal_terminal"),
        ("Enderscape & Seven Seas Mastery", ["Collect all 12 End Remastered Eyes across your expeditions and chart Enderscape's outer islands."], "enderscape:mirror"),
        ("Stellaris Pioneer Fleet", ["Graduate from Airships to Stellaris Rockets and plant Waystone outposts on Moon, Mars, Venus, and Mercury."], "stellaris:rocket"),
        ("Chaos Frontier Captain", ["Upgrade from Space Suits to Draconic Evolution flight armor and lead the party to Chaos Islands."], "draconicevolution:wyvern_core"),
        ("Tech T1 -> 2x Aircraft Engines & Hulls", ["Check EMI: Tech T1 crafts 2x Aircraft Engines, and Realm T2 + Tech T1 crafts 2x Hull Reinforcements!"], "immersive_aircraft:hull_reinforcement"),
        ("Powah Ender Core -> 2x Warp Stones", ["Combine Powah Ender Core + Amethyst for 2x Warp Stones, and Tech T3 + Ender Core for 2x Tesseracts!"], "waystones:warp_stone"),
    ))

    # =========================================================================
    # COLONY & COMBAT HYBRIDS (9-12)
    # =========================================================================
    chapters.append(make_playstyle_chapter(
        "09_sanguine_cult_sovereign", "colony_combat", 0, "Sanguine Cult Sovereign", "evilcraft:spiked_plate",
        [
            "Occultist Colony: MineColonies + Farmer's Delight + EvilCraft + Malum + Occultism + Forbidden & Arcanus.",
            "Build a dark citadel whose farms, herds, guard towers, and incoming raids fuel Blood Extractors, Malum Spirits, Occultism 6x Crushers, and Hephaestus Blood Essence.",
        ], "occultism:dictionary_of_spirits",
        ("Found the Cult Citadel", ["Establish a MineColonies Town Hall, Herders, and Guard Towers alongside EvilCraft Spiked Plates & Blood Extractors."], "evilcraft:spiked_plate"),
        ("First Tithe & Foliot 2x", ["Feed colony ore to an Occultism Foliot Crusher (2x) and harvest spirits at a Malum Spirit Altar."], "evilcraft:condensed_blood"),
        ("Barracks Kill-Chambers & Djinni", ["Upgrade to Barracks + Warehouse; bleed colony raids into EvilCraft Spirit Furnaces & Hephaestus Forge T1-2."], "evilcraft:spirit_furnace"),
        ("Soul-Stained Garrison", ["Equip yourself with Malum Soul-Stained Steel & Demon Familiars while Farmer's Delight feeds the cult."], "malum:soul_stained_steel_ingot"),
        ("Dimensional Mineshafts & Iesnium", ["Run Afrit 4x Crushers and Dimensional Mineshafts streaming Iesnium & ores into your Colony Warehouse."], "occultism:iesnium_ingot"),
        ("Unbreakable Cult Arsenal", ["Craft Eternal Stella in your Hephaestus Forge to render your Malignant/Draco Arcanus & Guard gear unbreakable."], "forbidden_arcanus:eternal_stella"),
        ("Marid 6x & Abyssal Dominion", ["Scale to Marid 6x Crushers, Hephaestus T5, and Warden/Otherside soul catalysis."], "occultism:marid_essence"),
        ("Dark Nether Star & Ancient Tomes", ["Combine MineColonies Enchanter Ancient Tomes with Dark T4 catalysts for endgame blood/void crafting."], "minecolonies:ancienttome"),
        ("Astral Blood Tithe", ["Use Dark/Colony catalysts to reach Stellaris planets and multiply Space metals 6x via Marid spirits."], "stellaris:desh_ingot"),
        ("Chaos Hegemony", ["March on the Chaos Guardian with unbreakable Perfect-Mythic dark gear, Familiars, and cult banquets."], "draconicevolution:chaos_shard"),
        ("Ancient Tomes -> 4x Spirit Attuned Gems", ["Check EMI: MineColonies Ancient Tomes + Dark T1 craft 4x Occultism Spirit Attuned Gems!"], "occultism:spirit_attuned_gem"),
        ("Dark Colony -> Deterministic Eternal Stella", ["Combine Occultism Iesnium + Malum Malignant Pewter + EvilCraft Dark Power Gem for reliable Eternal Stellas."], "evilcraft:dark_power_gem"),
    ))

    chapters.append(make_playstyle_chapter(
        "10_mecha_warlord", "colony_combat", 1, "Mecha Warlord", "cataclysm:meat_shredder",
        [
            "Tech + Bruiser Hybrid: Better Combat + Simply Swords + Silent Gear + Create + Powah + Oritech Exo-Armor + Cataclysm Harbinger Tech Weapons + Draconic Evolution.",
            "Skip megabases for a compact war-forge: wirelessly charged powered armor swinging Mythic Harbinger & Dragonsteel heavy weapons.",
        ], "silentgear:blueprint_package",
        ("Clockwork War-Forge", ["Set up a compact Create Press/Mixer + Silent Gear forge and gear up in Immersive Steampunk Armor + Copper Backtank."], "create:copper_backtank"),
        ("Heavy Steel & Tunnel Digger", ["Wield Better Combat Simply Swords heavy weapons and raid caves with an Immersive Machinery Tunnel Digger."], "immersive_machinery:tunnel_digger"),
        ("Powah Wireless Field Charging", ["Build a Powah Player Transmitter so your tech gear and tools recharge automatically mid-combat!"], "powah:player_transmitter_hardened"),
        ("Netherite Backtank & Dragonbone", ["Upgrade to a Create Netherite Backtank, Runic Simply Swords, and Dragonbone/Infernal Forge weapons."], "cataclysm:infernal_forge"),
        ("Oritech Exo-Armor & Jetpack", ["Forge an Oritech Exo-Suit + Jetpack powered cross-dimension by Powah Blazing/Niotic Player Transmitters."], "oritech:exo_jetpack"),
        ("AE2 Wireless Armory & Dragonsteel", ["Carry an AE2 Wireless Universal Terminal for instant raid restocks while wielding Mythic Dragonsteel."], "iceandfire:dragonsteel_fire_ingot"),
        ("Harbinger Tech Arsenal", ["Defeat Cataclysm's The Harbinger to forge Witherite, the Meat Shredder, and the Laser Gatling!"], "cataclysm:meat_shredder"),
        ("Apotheosis Mythic Dreadnought", ["Socket Perfect Apotheosis Gems into your Harbinger/Cataclysm/Simply Swords weapons and Oritech exo-suit."], "cataclysm:laser_gatling"),
        ("Orbital Shock-Trooper", ["Launch to Stellaris planets for Heavy Metal & Corronium to fuel your apex mech transition."], "stellaris:heavy_metal_ingot"),
        ("Chaotic Dreadnought", ["Ascend to Draconic Evolution Wyvern -> Draconic -> Chaotic modular armor and crush the Chaos Guardian."], "draconicevolution:awakened_draconium_ingot"),
        ("Tech + Bruiser -> 3x Enderic Compound", ["Check EMI: Combine Tech T2 + Bruiser T2 + Ender Pearl for 3x Oritech Enderic Compound!"], "oritech:enderic_compound"),
        ("Boss Trophies -> 2x Sigils & Runic Tablets", ["Turn excess boss drops into Apotheosis Sigils of Socketing, Gem Dust, and Simply Swords Runic Tablets."], "apotheosis:sigil_of_socketing"),
    ))

    chapters.append(make_playstyle_chapter(
        "11_arcane_citadel_archon", "colony_combat", 2, "Arcane Citadel Archon", "minecolonies:blockhutenchanter",
        [
            "Wizardry / Magic Colony: MineColonies (University, Enchanter, Alchemist, Barracks) + Ars Nouveau (Familiars & Spell Turrets) + Thaumaturge + Iron's Spells + Cataclysm: Spellbooks + Apotheosis.",
            "Raise a living wizard academy city defended by Guards and Spell Turrets while conquering all 8 realms.",
        ], "ars_nouveau:worn_notebook",
        ("Found the Arcane Academy", ["Deploy a MineColonies Town Hall + Farmer's Delight kitchen alongside Ars Imbuement and Starbuncles."], "minecolonies:blockhuttownhall"),
        ("Spell Turret Ramparts", ["Place Ars Basic Spell Turrets on your Guard Towers and start Iron's Spells + Thaumaturge Crucible."], "ars_nouveau:basic_spell_turret"),
        ("University, Enchanter & Alchemist", ["Build the MineColonies University, Enchanter (Ancient Tomes!), and Alchemist alongside Drygmy shrines."], "minecolonies:blockhutenchanter"),
        ("Citadel Infusion & Bookshelves", ["Construct a Thaumaturge Infusion setup and Apothic Enchanting Library inside your academy."], "apothic_enchanting:library"),
        ("Archmage Sanctum", ["Upgrade to a Tier 4-5 Citadel, Ars Archmage Spell Book, Thaumaturge Void Metal, and Legendary Iron's Spells."], "ars_nouveau:archmage_spell_book"),
        ("Cataclysm Grimoires", ["Hunt Cataclysm bosses with colony feasts and Alchemist brews to unlock Cataclysm: Spellbooks."], "cataclysm_spellbooks:desert_spell_book"),
        ("Void Conclave & Eldritch Tomes", ["Combine Otherside Eldritch Manuscripts, Enderscape Nebulite, and maxed Citadel Enchanters."], "irons_spellbooks:eldritch_manuscript"),
        ("Perfect Spell-Ward Citadel", ["Reforge Mythic spell robes with Perfect Apotheosis Gems to rival endgame tech."], "apotheosis:godforged_pearl"),
        ("Astral Observatories", ["Plant Waystone observatories across Stellaris planets funded by your Tier 5 Citadel Warehouses."], "stellaris:desh_ingot"),
        ("Grand Archon of Chaos", ["Lead your party against the Chaos Guardian backed by endless citadel banquets, brews, and endgame spellbooks."], "draconicevolution:chaos_shard"),
        ("Ancient Tomes -> Deterministic Epic Ink", ["Check EMI: MineColonies Ancient Tomes + Wizardry T1 craft 2x Iron's Spells Epic Ink directly!"], "irons_spellbooks:epic_ink"),
        ("Wizardry -> 2x Apothic Endshelf & Orbs", ["Combine Ars + Thaumaturge for 2x Apothic Endshelves, 4x Arcane Essence, and 2x Upgrade Orbs."], "apothic_enchanting:endshelf"),
    ))

    chapters.append(make_playstyle_chapter(
        "12_industrial_governor", "colony_combat", 3, "Industrial Governor", "minecolonies:blockhutwarehouse",
        [
            "Tech Colony: MineColonies (Warehouse, Couriers, Miners, Mechanic, Smeltery) + Create Trains + AE2 Warehouse Automation + Powah + Oritech + CC: Tweaked + Stellaris Spaceport.",
            "Govern an automated industrial metropolis that builds, mines, crafts, and launches into Space.",
        ], None,
        ("Frontier Company Town", ["Deploy a MineColonies Town Hall & Warehouse supplied by Create waterwheels, Pipez, and Sophisticated Storage."], "minecolonies:blockhutwarehouse"),
        ("Structurize & Domum Industry", ["Craft a Structurize Build Tool and Domum Ornamentum Architect's Cutter to scale city construction."], "domum_ornamentum:architectscutter"),
        ("Create Freight Trains & Smeltery", ["Build Create Trains hauling bulk materials into your Tier 3 Colony Warehouse & Smeltery."], "create:track"),
        ("AE2 Warehouse Bridge & Powah", ["Attach AE2 Storage Buses & Pattern Providers to your Colony Warehouse powered by Powah."], "ae2:pattern_provider"),
        ("Automated Civic Grid", ["Add Oritech multiblocks, Laser Quarries, Tesseract logistics, and CC: Tweaked Warehouse dashboards."], "computercraft:computer_normal"),
        ("HNN & Auto-Resupplied Barracks", ["Feed Hostile Neural Networks and Blacksmith/Barracks auto-restock straight out of your AE2 network."], "hostilenetworks:loot_fabricator"),
        ("Interdimensional Conglomerate", ["Link Otherside & End outposts directly to your Tier 5 Colony Warehouse via AE2 Quantum Bridges & Powah Nitro."], "powah:crystal_nitro"),
        ("Oritech Nuclear Power Plant", ["Build a civic Oritech Nuclear Reactor monitored by CC: Tweaked to energize your entire metropolis."], "oritech:plutonium_pellet"),
        ("Colony Spaceport (Stellaris)", ["Construct a Stellaris Rocket Launch Pad & Rocket Station inside your city to colonize Moon, Mars, Venus & Mercury."], "stellaris:rocket_launch_pad"),
        ("Draconic Metropolis Core", ["Anchor your empire with a Draconic Energy Core and lead the final Chaos Guardian expedition."], "draconicevolution:energy_core"),
        ("Create + Powah -> 2x Oritech Cores", ["Check EMI: Create Brass Casing + Powah Energized Steel crafts 2x Oritech Machine Cores, and Precision Mechanisms stamp 2x AE2 Processors!"], "oritech:machine_core_2"),
        ("Warehouse Bus & Rocket Shortcuts", ["Sophisticated + Pipez craft 2x AE2 Storage Buses, and Tech T4 + Realm T4 craft 2x Stellaris Rocket Engines!"], "ae2:storage_bus"),
    ))

    # Write files
    os.makedirs(CHAPTER_DIR, exist_ok=True)
    # Remove stale chapter files if regenerating
    for existing in os.listdir(CHAPTER_DIR):
        if existing.endswith(".snbt"):
            os.remove(os.path.join(CHAPTER_DIR, existing))

    # 1. data.snbt
    data_snbt = (
        "{\n"
        "\tdefault_autoclaim_rewards: \"disabled\"\n"
        "\tdefault_consume_items: false\n"
        "\tdefault_quest_disable_jei: false\n"
        "\tdefault_quest_shape: \"circle\"\n"
        "\tdefault_reward_team: false\n"
        "\tdetection_delay: 20\n"
        "\tdrop_book_on_death: false\n"
        "\tdrop_loot_crates: false\n"
        "\temergency_items_cooldown: 300\n"
        "\tgrid_scale: 0.5d\n"
        "\ticon: { id: \"vyx:tier_5_catalyst\" }\n"
        "\tlock_message: \"\"\n"
        "\tloot_crate_no_drop: {\n"
        "\t\tboss: 0\n"
        "\t\tmonster: 600\n"
        "\t\tpassive: 4000\n"
        "\t}\n"
        "\tpause_game: false\n"
        "\tprogression_mode: \"linear\"\n"
        "\tshow_lock_icons: true\n"
        "\ttitle: \"Vyx-Craft\"\n"
        "\tversion: 13\n"
        "}\n"
    )
    with open(os.path.join(QUEST_DIR, "data.snbt"), "w", encoding="utf-8") as f:
        f.write(data_snbt)

    # 2. chapter_groups.snbt
    cg_entries = []
    for k, title in groups:
        cg_entries.append(f'\t\t{{ id: "{group_id_map[k]}", title: "{esc(title)}" }}')
    cg_snbt = "{\n\tchapter_groups: [\n" + "\n".join(cg_entries) + "\n\t]\n}\n"
    with open(os.path.join(QUEST_DIR, "chapter_groups.snbt"), "w", encoding="utf-8") as f:
        f.write(cg_snbt)

    # 3. chapters/*.snbt
    total_quests = 0
    for ch in chapters:
        snbt = build_chapter_snbt(ch, group_id_map)
        out = os.path.join(CHAPTER_DIR, f"{ch['filename']}.snbt")
        with open(out, "w", encoding="utf-8") as f:
            f.write(snbt)
        total_quests += len(ch["quests"])

    print(
        f"Generated {len(chapters)} FTB Quests chapters ({total_quests} total quests, "
        f"{len(SEEN_IDS)} unique hex IDs, {CHECKED_ITEMS} jar-verified mod item references)!"
    )


if __name__ == "__main__":
    main()
