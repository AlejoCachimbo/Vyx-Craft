#!/usr/bin/env python3
"""Build the shared FTB Quests 2101 book, its English text, and the matching crafting projects."""
import hashlib
import json
import os
import re
import runpy
from pathlib import Path
import sys

sys.dont_write_bytecode = True
# Sibling imports must work under `python3 -I`, which drops the script directory from sys.path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from quest_paths import PATHS
from hunt_notes import HUNTS as BOUNTIES, KILL_ICONS, OPTIONAL_TIERS, STORY_TIERS
from paths.registry import (
    APEX_GROUPS,
    HYBRIDS,
    KEYSTONES,
    MAIN_BUFFS,
    SPEC_BUFFS,
    MAIN_PATHS,
    RETIRED_CREST_SLUGS,
    RETIRED_MAIN_SLUGS,
    RETIRED_SPEC_SLUGS,
    SPECIAL,
)

HERE = Path(__file__).resolve().parent
APEX_GROUP_KEYS = {k for k, _ in APEX_GROUPS}


def load_trees(folder, pattern):
    out = []
    for file in sorted((HERE / folder).glob(pattern)):
        out += runpy.run_path(str(file))["TREES"]
    return out


CHAPTER_GROUPS = [
    ("core", "Campaign & Boss Hunts"),
    ("main", "The Five Paths"),
    ("apex_atlases", "Apex • Cross-Path Atlases (80)"),
    ("transport", "Mods • Create & Vehicles"),
    ("engineering", "Mods • Technology & Automation"),
    ("magic", "Mods • Magic & Arcana"),
    ("dark", "Mods • Dark Arts & Nocturnal"),
    ("rpg", "Mods • Combat, Gear & RPG"),
    ("endgame", "Mods • Realms, Space & Endgame"),
    ("realms", "Mods • Colonies, Kitchen & World"),
]

PATH_TREES = load_trees("paths", "path_*.py")
# Old page slugs remain valid link targets and save seeds.
BRANCHES = {p["slug"]: p for p in PATH_TREES if p["slug"].removeprefix("path_") in SPECIAL}
_apex_tree_list = [p for p in PATH_TREES if p["slug"].startswith("hybrid_")]
assert len(_apex_tree_list) == len({p["slug"] for p in _apex_tree_list}), "Duplicate hybrid_* slug in scripts/paths/!"
APEX_TREES = {p["slug"].removeprefix("hybrid_"): p for p in _apex_tree_list}
assert set(APEX_TREES) <= set(HYBRIDS), f"Unknown Apex tree slugs not in registry.HYBRIDS: {set(APEX_TREES) - set(HYBRIDS)}"
GATEWAY_IDS = {
    slug.removeprefix("path_"): branch["gateway"]
    for slug, branch in BRANCHES.items()
    if "gateway" in branch
}


def apex_for_spec(spec):
    """Return all 11 Apex slugs for a Specialization (3 Pure Path Masters first, then 8 Cross-Path Hybrids)."""
    return sorted(
        (name for name, data in HYBRIDS.items() if spec in data[1]),
        key=lambda name: (not HYBRIDS[name][3], name),
    )


def cross_apex_for_spec(spec):
    """Return the 8 Cross-Path Hybrid Apex slugs for a Specialization."""
    return [name for name in apex_for_spec(spec) if not HYBRIDS[name][3]]


def capstone_quest_id(apex_slug, apex_tree):
    """Find the Crest capstone quest id inside an Apex tree dict."""
    crest_item = f"vyx:crest_{apex_slug}"
    for q in apex_tree["quests"]:
        if q.get("capstone") or q["id"].endswith("_capstone"):
            return q["id"]
        if isinstance(q["item"], str) and crest_item in q["item"].split():
            return q["id"]
    return apex_tree["quests"][-1]["id"]


def merge_branches(tree):
    """Translate each Specialization branch and all 6 Pure Path Masters inline onto the Main Path page.

    Marks each Specialization's Gateway Milestone, places its 8 Cross-Path Hybrid Apex
    jump-links in a compact 2x4 grid along its outer edge, merges all 6 Pure Path Masters
    inline on the Right Wing (2x3 grid), and wires the Paragon (2-of-6 Pure Masters) and
    optional Supreme (6-of-6) milestones.
    """
    main_slug = tree["slug"].removeprefix("main_")
    quests = list(tree["quests"])
    if main_slug in MAIN_BUFFS:
        bonus, trait, up_bonus, up_trait = MAIN_BUFFS[main_slug][:4]
        quests[0] = dict(quests[0], desc=[
            *quests[0]["desc"],
            f"Slot 1 buff from the path Emblem: {bonus}. Trait: {trait}",
            f"The Paragon (unlocked after Legend + any 2 of 6 Pure Masters on the right wing) raises it to {up_bonus}. Trait: {up_trait}",
        ])
    links = list(tree.get("links", []))
    same_page = {"path_" + spec for spec, *_ in tree["branches"]} | {tree["slug"]}
    seen_mod_targets = {h["to"] for h in links}
    branch_right_edges = []

    for spec, anchor, dx, dy in tree["branches"]:
        slug = "path_" + spec
        branch = BRANCHES[slug]
        gw_id = branch.get("gateway")
        assert gw_id and any(q["id"] == gw_id for q in branch["quests"]), (
            f"Branch {slug} must define a valid 'gateway' quest id"
        )
        for i, q in enumerate(branch["quests"]):
            deps = [slug + "/" + dep for dep in q["deps"]] or [anchor]
            is_gw = q["id"] == gw_id
            subtitle = q["subtitle"]
            desc = q["desc"]
            if i == 0:
                # Say what the Specialization pays before the player commits to it.
                bonus, trait, _ = SPEC_BUFFS[spec]
                desc = [*desc, f"Slot 2 buff from this Emblem: {bonus}. Trait: {trait}"]
            if is_gw and "gateway" not in subtitle.lower():
                subtitle = f"{subtitle} • Gateway"
            shape = "hexagon" if is_gw else q.get("shape", "circle")
            size = max(1.25, q.get("size", 1.0)) if is_gw else q.get("size", 1.0)
            quests.append(dict(
                q,
                id=slug + "/" + q["id"],
                desc=desc,
                deps=deps,
                title=q["title"] if i else f"{branch['title']} • {q['title']}",
                subtitle=subtitle,
                shape=shape,
                size=size,
                x=dx + q["x"],
                y=dy + q["y"],
                legacy=q.get("legacy", f"guide_{slug}:{q['id']}"),
            ))
        branch_links_emitted = []
        for hop in branch["links"]:
            target = hop["to"]
            if target in same_page or target in seen_mod_targets:
                continue
            seen_mod_targets.add(target)
            emitted = dict(hop, x=dx + hop["x"], y=dy + hop["y"], origin=slug)
            links.append(emitted)
            branch_links_emitted.append(emitted)

        # Outermost zone of each branch holds its 8 Cross-Path Hybrid Apex links
        # in a compact 2 columns x 4 rows grid (shifted 1.0 outward from trunk).
        # The 3 Pure Path Masters live inline on this Main Path's Right Wing.
        branch_xs = [dx + n["x"] for n in branch["quests"]] + [n["x"] for n in branch_links_emitted]
        right = max(branch_xs) + 2.5
        branch_right_edges.append(right + 2.5)
        cross_combos = cross_apex_for_spec(spec)
        y_offsets = (-3.0, -1.0, 1.0, 3.0)
        y_shift = 1.0 if dy > 0 else -1.0
        for i, name in enumerate(cross_combos):
            if name not in APEX_TREES:
                continue
            col, row = divmod(i, 4)
            links.append(dict(
                to="hybrid_" + name,
                x=right + col * 2.5,
                y=dy + y_offsets[row] + y_shift,
                origin=f"{slug}:apex",
            ))

    # Inline all 6 Pure Path Masters on the Right Wing (2 columns x 3 rows grid).
    max_x = max([n["x"] for n in quests + links] + branch_right_edges)
    right_wing_x = float(max(64, int(round(max_x + 8.0))))
    pure_slugs = MAIN_BUFFS[main_slug][4] if main_slug in MAIN_BUFFS else ()
    pure_intros = {}
    pure_capstones = {}
    pure_clusters = {}

    for idx, p_slug in enumerate(pure_slugs):
        if p_slug not in APEX_TREES:
            continue
        p_tree = APEX_TREES[p_slug]
        r, c = divmod(idx, 2)
        ox = right_wing_x + c * 22.0
        oy = (r - 1) * 14.0
        cap_local = capstone_quest_id(p_slug, p_tree)
        parents = HYBRIDS[p_slug][1]
        parent_titles = ", ".join(SPECIAL[p][1] for p in parents)
        p_qids = []
        for qi, q in enumerate(p_tree["quests"]):
            local_id = f"pure_{p_slug}/{q['id']}"
            p_qids.append(local_id)
            if qi == 0:
                deps = [f"path_{p}/{GATEWAY_IDS[p]}" for p in parents]
                hide = True
                desc = list(q["desc"])
                if "gateway" not in " ".join(desc).lower():
                    desc.append(f"Requires all 3 parent Tier-3 Gateways on this page: {parent_titles}.")
                pure_intros[p_slug] = local_id
            else:
                deps = [f"pure_{p_slug}/{d}" for d in q["deps"]]
                hide = q.get("hide", False)
                desc = q["desc"]
            is_cap = q["id"] == cap_local
            if is_cap:
                pure_capstones[p_slug] = local_id
            quests.append(dict(
                q,
                id=local_id,
                desc=desc,
                deps=deps,
                hide=hide,
                x=ox + q["x"],
                y=oy + q["y"],
                legacy=q.get("legacy", f"guide_hybrid_{p_slug}:{q['id']}"),
                _apex_capstone=p_slug if is_cap else None,
            ))
        pure_clusters[p_slug] = p_qids

    # Wire Paragon Ascension via a dedicated 2-of-6 Pure Mastery gate so BOTH
    # trunk Legend AND >= 2 Pure Path Masters are strictly required in FTB Quests,
    # plus add the optional 6-of-6 Supreme Path Master prestige milestone.
    pure_gate_id = None
    supreme_id = None
    paragon_idx = next(
        (i for i, q in enumerate(quests) if q.get("paragon") or q["id"].endswith("_paragon")),
        None,
    )
    if paragon_idx is not None and main_slug in MAIN_BUFFS:
        paragon_q = quests[paragon_idx]
        px, py = paragon_q["x"], paragon_q["y"]
        m_title = MAIN_PATHS[main_slug][0]
        short_title = m_title.removeprefix("The ")
        authored_pure_caps = [pure_capstones[p] for p in pure_slugs if p in pure_capstones]
        pure_names = ", ".join(HYBRIDS[p][0] for p in pure_slugs)
        pure_gate_id = f"{main_slug}_pure_gate"
        supreme_id = f"{main_slug}_supreme"

        quests.append({
            "id": pure_gate_id,
            "title": f"{short_title} Pure Mastery (2/6)",
            "subtitle": "Complete any 2 of the 6 Pure Path Masters on the right wing",
            "x": px,
            "y": py + 2.5,
            "deps": authored_pure_caps,
            "min": min(2, len(authored_pure_caps)) if authored_pure_caps else 0,
            "hide": True,
            "item": {"type": "checkmark"},
            "icon": f"vyx:paragon_{main_slug}",
            "reward": "minecraft:experience_bottle*16 minecraft:gold_block*2",
            "xp": 150,
            "shape": "hexagon",
            "size": 1.3,
            "desc": [
                f"Complete any 2 of the 6 Pure {short_title} Path Masters on the right wing of this page: {pure_names}.",
                f"Once any two Pure Master Crests are forged, check this milestone alongside Legend of {m_title} to unlock {short_title} Paragon Ascension above.",
            ],
        })

        updated_sub = paragon_q["subtitle"].replace("both Pure Apexes", "any 2 of 6 Pure Masters")
        updated_desc = [
            *paragon_q["desc"],
            f"Requires both Legend of {m_title} and Pure Mastery (2/6) — complete any 2 of the 6 Pure {short_title} Masters on the right wing.",
        ]
        quests[paragon_idx] = dict(
            paragon_q,
            subtitle=updated_sub,
            desc=updated_desc,
            deps=[*paragon_q["deps"], pure_gate_id],
        )

        quests.append({
            "id": supreme_id,
            "title": f"Supreme {short_title} Master (6/6)",
            "subtitle": "Optional Prestige • Complete all 6 Pure Path Masters",
            "x": px + 3.0,
            "y": py,
            "deps": authored_pure_caps,
            "hide": True,
            "optional": True,
            "item": {"type": "checkmark"},
            "icon": f"vyx:paragon_{main_slug}",
            "reward": "minecraft:nether_star*2 minecraft:enchanted_golden_apple*4",
            "xp": 1000,
            "shape": "octagon",
            "size": 1.45,
            "desc": [
                f"Optional completionist prestige milestone: forge all 6 Pure {short_title} Master Crests on the right wing ({pure_names}).",
                f"Paragon Ascension only requires any 2 of the 6 Pure Masters, so this optional crown never blocks Slot 1 upgrades or victory.",
            ],
        })

    return dict(
        tree,
        quests=quests,
        links=links,
        pure_intros=pure_intros,
        pure_capstones=pure_capstones,
        pure_clusters=pure_clusters,
        pure_gate_id=pure_gate_id,
        supreme_id=supreme_id,
        right_wing_x=right_wing_x,
    )


def build_apex_atlases():
    """Merge the 80 Cross-Path Hybrid Apexes into 8 unified Atlas chapters (2 columns x 5 rows each)."""
    atlases = []
    for gkey, gtitle in APEX_GROUPS:
        key = gkey.removeprefix("apex_")
        slug = f"atlas_{key}"
        group_slugs = [h for h, data in HYBRIDS.items() if not data[3] and data[2] == gkey]
        first_slug = group_slugs[0]
        hub_id = f"atlas_hub_{key}"

        roster_lines = [
            f"{HYBRIDS[h][0]} ({' + '.join(SPECIAL[p][1] for p in HYBRIDS[h][1])})"
            for h in group_slugs
        ]
        quests = [{
            "id": hub_id,
            "title": f"{gtitle} Atlas",
            "subtitle": "10 Cross-Path Apex Specializations • 3 Gateways each",
            "x": -8.0,
            "y": 0.0,
            "deps": [],
            "item": {"type": "checkmark"},
            "icon": f"vyx:crest_{first_slug}",
            "reward": "minecraft:experience_bottle*4 minecraft:torch*8",
            "xp": 25,
            "shape": "hexagon",
            "size": 1.5,
            "desc": [
                f"This unified Atlas holds all 10 Cross-Path Apex Specializations in {gtitle}: "
                + "; ".join(roster_lines[:5]) + ".",
                "Also on this Atlas: " + "; ".join(roster_lines[5:]) + ". "
                "Each Apex unlocks once all 3 of its parent Tier-3 Gateways (linked to the left of its cluster) are completed by you or your team.",
            ],
        }]
        apex_intros = {}
        apex_capstones = {}
        apex_clusters = {}
        gw_links = []
        mod_targets = []
        seen_mod = set()

        for idx, apex_slug in enumerate(group_slugs):
            if apex_slug not in APEX_TREES:
                continue
            a_tree = APEX_TREES[apex_slug]
            c = idx % 2
            r = idx // 2
            ox = 0.0 if c == 0 else 25.0
            oy = (r - 2) * 14.0
            cap_local = capstone_quest_id(apex_slug, a_tree)
            a_qids = []
            for qi, q in enumerate(a_tree["quests"]):
                local_id = f"{apex_slug}/{q['id']}"
                a_qids.append(local_id)
                is_cap = q["id"] == cap_local
                if qi == 0:
                    deps = []
                    hide = True
                    apex_intros[apex_slug] = local_id
                else:
                    deps = [f"{apex_slug}/{d}" for d in q["deps"]]
                    hide = q.get("hide", False)
                if is_cap:
                    apex_capstones[apex_slug] = local_id
                quests.append(dict(
                    q,
                    id=local_id,
                    deps=deps,
                    hide=hide,
                    x=ox + q["x"],
                    y=oy + q["y"],
                    legacy=q.get("legacy", f"guide_hybrid_{apex_slug}:{q['id']}"),
                    _atlas_apex_intro=apex_slug if qi == 0 else None,
                    _apex_capstone=apex_slug if is_cap else None,
                ))
            apex_clusters[apex_slug] = a_qids

            for p_idx, p_spec in enumerate(HYBRIDS[apex_slug][1]):
                gw_links.append((apex_slug, p_spec, ox - 2.5, oy + (p_idx - 1) * 2.2))

            for hop in a_tree.get("links", []):
                target = hop["to"]
                if target.startswith(("path_", "main_", "hybrid_", "atlas_")) or target in seen_mod:
                    continue
                seen_mod.add(target)
                mod_targets.append(target)

        # Deduplicated mod-guide links sit cleanly below the Atlas Hub, far left of the 2x5 grid.
        mod_links = [
            {"to": target, "x": -8.0 - 2.5 * (mi % 3), "y": 3.5 + 2.5 * (mi // 3)}
            for mi, target in enumerate(mod_targets)
        ]

        atlases.append({
            "slug": slug,
            "group": "apex_atlases",
            "title": f"{gtitle} (10)",
            "icon": f"vyx:crest_{first_slug}",
            "links": mod_links,
            "quests": quests,
            "atlas_key": gkey,
            "apex_intros": apex_intros,
            "apex_capstones": apex_capstones,
            "apex_clusters": apex_clusters,
            "gw_links": gw_links,
        })
    return atlases


ALL_TREES = [
    merge_branches(t) if "branches" in t else t
    for t in PATH_TREES
    if t["slug"] not in BRANCHES and not t["slug"].startswith("hybrid_")
]
ALL_TREES += build_apex_atlases()
ALL_TREES += load_trees("trees", "tree_*.py")


def cross_links():
    """Return links from mod guides back to the paths, branches, and Apex Atlases using them."""
    pages = {t["slug"]: t for t in ALL_TREES}
    extra = {slug: [] for slug in pages}
    for page in PATH_TREES:
        src_slug = page["slug"]
        if src_slug.startswith("hybrid_"):
            h_slug = src_slug.removeprefix("hybrid_")
            if HYBRIDS[h_slug][3]:
                src_slug = "main_" + SPECIAL[HYBRIDS[h_slug][1][0]][0]
            else:
                src_slug = "atlas_" + HYBRIDS[h_slug][2].removeprefix("apex_")
        for hop in page.get("links", []):
            if not hop["to"].startswith(("path_", "main_", "hybrid_", "atlas_")):
                if hop["to"] in extra:
                    extra[hop["to"]].append(src_slug)
    # Pages the Living World page links to get a way back (its own links live in a tree file).
    for target, source in {
        "kitchen": "living_world",
        "hexerei": "living_world",
        "minecolonies_frontier": "living_world",
        "realms_t2": "living_world",
        "combat_mastery": "living_world",
    }.items():
        if target in extra and source in extra:
            extra[target].append(source)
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
    *("guide_path_" + slug for slug in RETIRED_SPEC_SLUGS),
    *("guide_main_" + slug for slug in RETIRED_MAIN_SLUGS),
    *("guide_hybrid_" + slug for slug in HYBRIDS),
    *("guide_hybrid_" + slug for slug in RETIRED_CREST_SLUGS),
    "guide_silent_gear_combat",
    "guide_immersive_aircraft_flight",
    # Split into one page per mod.
    "guide_malum_evilcraft",
    "guide_dragons_mythos",
    "guide_relics_artifacts",
    "guide_powah_oritech_power",
    "guide_thaumaturge_arcanus",
)

ROOT = Path(os.environ.get("VYX_ROOT", Path(__file__).resolve().parents[1]))
BOOK = Path(os.environ.get("VYX_QUEST_BOOK", ROOT / "config/ftbquests/quests"))
CAMPAIGN = "00_main_campaign"
HUNTS = "00_boss_bounties"
HOME = "00_welcome"

# Each of these shapeless recipes is always available. Only its bonus requires both paths.
# Adjacent paths, milestone, title, output, count, ingredients, practical use.
PROJECTS = [
    (1, 12, 2, "Warehouse sorters", "pipez:item_pipe", 16,
     "#c:plates/iron #c:plates/brass ae2:logic_processor minecraft:glass",
     "Use the pipes to send factory output to a buffer chest by the warehouse."),
    (12, 8, 1, "Airmail", "immersive_aircraft:propeller", 3,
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
            section=CAMPAIGN, icon=None, shape="circle", size=1.0, minimum=0, hide=False,
            optional=False, legacy=None):
        # legacy: seed of the quest this one replaces, so finished progress carries over.
        seed = legacy or f"{section}:{key.split('/')[-1]}"
        qid = uid("quest:" + seed)
        assert key not in quests, f"Duplicate quest key: {key}"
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
        if optional:
            quest["optional"] = True
        quests[key] = quest
        refs[key] = deps.split()
        lang[f"quest.{qid}.title"] = title
        lang[f"quest.{qid}.quest_subtitle"] = subtitle
        lang[f"quest.{qid}.quest_desc"] = note.split("|")

    add("welcome", "Welcome to Vyx-Craft", "Start here • 15 Story Bosses and the Chaos Guardian",
        "Check here, then open the Hunt Board before your first fight. Complete the 15 rounded squares and check Story Champion. The 27 diamonds are optional and count toward Master Hunter and Apex Specialization trials.|"
        "Follow the Campaign Map to the End, defeat the Chaos Guardian there and hold a Chaos Shard. Space travel is optional. With both victories, claim Champions of Vyx-Craft here.|"
        "Explore The Five Paths (Engineer, Archmage, Occultist, Warrior, Primordial) and the mod guides freely. Hold quest items before spending them.",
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
        "Inside are your questbook, an Eccentric Tome holding all 27 mod guidebooks, compasses, Waystones, a Create wrench, goggles, and starter tools. Lootr chests give each player their own separate loot.",
        0, -5, "welcome", {"type": "checkmark"}, 20, "bread*4 torch*8", section=HOME,
        icon="sophisticatedbackpacks:netherite_backpack", shape="square")
    add("team_play", "Play as a team", "Getting started • Parties, claims & sleep",
        "Press Shift+J to open FTB Teams and create or join a party. Press Ctrl+J to open FTB Chunks to claim and chunk-load your base — claimed chunks also block Dimensional Surge waves.|"
        "Quest progress is shared across your team, while every player claims their own rewards. Three teammates finishing different Gateway Milestones unlock shared Apex Specializations together!|"
        "Campfire Feasts: right-click a lit campfire or stove with a cooked meal, then let friends sneak nearby within 30 seconds for a 10-minute Raid Meal buff. Waystone Contracts: sneak and right-click a Waystone with Warp Dust to start a 12-minute team job.",
        -2.5, -5, "welcome", {"type": "checkmark"}, 15, "cooked_beef*4 torch*8", section=HOME,
        icon="minecraft:red_bed", shape="square")
    add("world_systems", "How this world works", "Getting started • 2-Slot Buffs, Apex Paths & Surges",
        "Progression runs across five tiers (T1–T5) linked by craftable Tier Catalysts (check EMI). Cross-mod or teammate elemental hits trigger Elemental Resonance combos.|"
        "2-Slot Active Buffs: Right-click any earned Main Path or Paragon Emblem for Slot 1, and any Specialization Emblem or 3-way Apex Crest for Slot 2 (Shift+Right-Click clears a slot; run /vyx buffs to inspect). Matching your Slot 1 Main Path to your Slot 2 Apex grants Path Harmony (+10% or +20% Resonance power).|"
        "Reach each Specialization's hexagonal Tier-3 Gateway Milestone to unlock its 11 Apex Specializations (3 Pure Path Masters inline on the Main Path's Right Wing + 8 Cross-Path Hybrids across the 8 unified Atlases). Complete any 2 of your Path's 6 Pure Masters to unlock Paragon Ascension. Dimensional Surges strike visited realms, plus a 1 in 20 Blood Moon chance after day 3 (/vyxsurge off opts out).",
        -5.0, -5, "welcome", {"type": "checkmark"}, 15, "experience_bottle*4 torch*8", section=HOME,
        icon="vyx:tier_1_catalyst", shape="square")
    add("relic_training", "Relic training", "Optional • Hunt supplies",
        "Collect a Relic Experience Bottle. Claim it before spending it on a relic. A Frostmaw crystal can make eight bottles.",
        3, -11, "intro", "relics:relic_experience_bottle", 25, "lapis_lazuli*4", section=HUNTS)
    add("compasses", "Chart the frontier", "Getting started • Navigation",
        "Use Nature’s Compass to find biomes. Share dangerous locations with your party and mark them on Xaero’s map.",
        0, 5, "welcome", "naturescompass:naturescompass", 20, "paper*12", section=HOME)

    # Optional Baseline MineColonies Branch (available to every Main Path from the Campaign Map)
    add("colony_camp", "Found a Colony", "Optional Baseline • MineColonies for any Path",
        "MineColonies is open to every Path—build a railway depot, a wizard academy, a blood-tithe town, or a fortified border keep.|"
        "Craft and place a Supply Camp (or Supply Ship) to claim your starter building tools and Town Hall block. Over 20 architectural styles are installed.",
        0, 7.5, "compasses", "minecolonies:supplycampdeployer", 40, "oak_log*16 torch*16", section=HOME,
        icon="minecolonies:supplycampdeployer", shape="square")
    add("colony_townhall", "The Town Hall", "Optional Baseline • Claim your settlement",
        "Place your Town Hall with the Build Tool to establish colony borders and invite your first citizens. Pair colony claims cleanly with FTB Chunks.|"
        "Use the Clipboard and Resource Scroll to track what your colonists ask for.",
        -2.5, 7.5, "colony_camp", "minecolonies:blockhuttownhall", 60, "minecolonies:clipboard bread*8", section=HOME,
        icon="minecolonies:blockhuttownhall", shape="square")
    add("colony_builder", "Builder's Hut & Citizens", "Optional Baseline • Grow your town",
        "Build a Builder's Hut first so citizens can construct houses, guard towers, farms and workshops while you explore.|"
        "Guard Villagers and MineColonies guards pair nicely with any combat or occult playstyle.",
        -5.0, 7.5, "colony_townhall", "minecolonies:blockhutbuilder", 80, "iron_ingot*8 cooked_beef*8", section=HOME,
        icon="minecolonies:blockhutbuilder", shape="square")
    add("colony_warehouse", "Warehouse & Logistics", "Optional Baseline • Supply your Path",
        "Construct a Warehouse and Courier's Hut to automate town inventory, then tie it into Create trains, AE2 networks, or Crossroads Joint Projects.|"
        "Follow the link to the left for the full MineColonies guide.",
        -7.5, 7.5, "colony_builder", "minecolonies:blockhutwarehouse", 110, "minecraft:emerald*6 pipez:item_pipe*8", section=HOME,
        icon="minecolonies:blockhutwarehouse", shape="square")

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
    add("routes", "Choose your next realm", "Campaign • Any one of the three first realms",
        "For the Undergarden or Eternal Starlight, combine four T2 realm materials, a T2 trophy and a T2 catalyst with the ingredients shown in EMI.|"
        "For the Otherside, take a Heart of the Deep to the Ancient City portal. A Warden can drop one. The backup recipe uses T3 materials.|"
        "You can also go straight to the End. Collect 12 different End Remastered Eyes. Ten eye types have crafting recipes here, so look for the others in structures or on hunts.",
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
    add("t5_rocket_station", "Rocket Station", "Optional • End or Otherside",
        "Needs a T4 trophy, two T4 realm materials, a T4 catalyst, steel, a crafting table, an Astral Sorcery Starmetal Ingot (skip Astral Sorcery? a second recipe makes four from a T4 catalyst, iron and an amethyst shard), and a Resonating Gem or Nether Star. Press R in EMI for the exact recipe.|"
        "You can win without going to space. This branch counts the Stellaris Moon and Mars, and its metals make strong gear for the Chaos Guardian. Ad Astra has its own page as a second way to space. Prepare oxygen and a safe return before launching.",
        19, 0, "t4_end t4_otherside", "stellaris:rocket_station", 260, "iron_block*2", minimum=1, shape="hexagon")
    visit("t5_moon", "Moon landing", "Collect Desh. Your first space metals open Wyvern crafting. Continue to Mars or turn back to build a fusion workshop.",
          "stellaris:moon", "stellaris:desh_ingot", 22, 0, "t5_rocket_station", 300, "redstone_block*4")
    visit("t5_mars", "The red frontier", "Expand your mining network beyond the Moon. Keep Desh for Godforged Pearls.",
          "stellaris:mars", "stellaris:corronium_ingot", 25, -2, "t5_moon", 350, "gold_block*2")
    add("t5_draconic", "Awaken the forge", "Optional • Fusion",
        "Make a Wyvern Core from four T5 realm materials, a T4 trophy, a T4 catalyst, two Draconium Cores and a Nether Star. Then craft the Fusion Crafting Core from four Draconium Ingots, two T4 realm materials, a T4 trophy, a T4 catalyst and the Wyvern Core.",
        25, 1, "t5_moon", "draconicevolution:crafting_core", 400, "experience_bottle*24", shape="hexagon")
    add("t5_chaos", "The Chaos Guardian", "Victory pillar • Hold a Chaos Shard from the End",
        "Opens once you complete The End, Mars or fusion. The fight is in the outer End, and space is optional. Bring reliable flight, charged gear and a ranged weapon. Mark a safe return point well away from the Chaos Island.|"
        "Break the Guardian’s crystal defenses and defeat it. Mine the Chaos Crystal at the island center and escape the implosion. Hold a Chaos Shard for team credit.|"
        "Claim Story Champion for the 15 Main Story Bosses, then check Champions of Vyx-Craft. The other 27 hunts are optional.",
        28, 3, "t4_end t5_draconic t5_mars", "draconicevolution:chaos_shard", 1000, "beacon", minimum=1, shape="hexagon", size=1.6)

    add("intro", "The Hunt Board", "15 Main Story Bosses • 27 optional hunts",
        "Check here to open all 42 contracts at once. The three rows of rounded squares above Story Champion are the 15 Main Story Bosses. Complete them in any order. Check each contract for a kill or a trophy to hold before spending it.|"
        "Claim Story Champion and defeat the Chaos Guardian on the Campaign Map to win. Story tiers suggest an order and can differ from combat difficulty.|"
        "The 27 diamonds below are optional. Many supply gear, trophies, or boss trials for the 110 Apex Specializations. Finish all 42 contracts for the Master Hunter badge.",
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
                section = HUNTS + "_revised" if key in {"b_yeti", "b_eots", "b_ender_guardian"} else HUNTS
                add(key, name, subtitle, note, (col - (columns - 1) / 2) * 2.5, top + row * 2.5,
                    "intro", target, (50, 90, 145, 230, 340)[tier - 1], gift, section=section,
                    icon=icon, shape="rsquare" if story else "diamond", hide=True)
        return keys

    story = contracts(STORY_TIERS, True)
    optional = contracts(OPTIONAL_TIERS, False)
    add("story_champion", "Story Champion", "Victory pillar • All 15 Main Story Bosses",
        "Check here once all 15 rounded squares above are complete. Follow the link to the Campaign Map and defeat the Chaos Guardian if you still need a Chaos Shard.|"
        "Claim Champions of Vyx-Craft when both pillars are complete. The 27 diamonds below are optional hunts for Master Hunter and Apex trials.",
        0, 0, " ".join(story), {"type": "checkmark"}, 500, "golden_apple*4", section=HUNTS,
        icon="minecraft:golden_helmet", shape="hexagon", size=1.5, hide=True)
    add("master_hunter", "Master Hunter", "Optional • 100% Hunt Board completion",
        "Complete all 42 contracts to earn this badge. Check the 15 rounded squares and 27 diamonds for any missing kills or trophies.|"
        "You can claim Champions of Vyx-Craft with Story Champion and the Chaos Guardian alone. Return for this challenge whenever your team is ready.",
        0, 11, " ".join(BOUNTIES), {"type": "checkmark"}, 1000, "beacon",
        icon="minecraft:dragon_head", shape="hexagon", size=1.6, hide=True)
    add("victory", "Champions of Vyx-Craft", "Victory • Story Champion and the Chaos Guardian",
        "Claim Story Champion on the Hunt Board for all 15 Main Story Bosses. Defeat the Chaos Guardian in the End and hold a Chaos Shard to complete the Campaign Map.|"
        "Check here to win and display the dragon head above your base. Your world stays open for the 27 optional hunts, the 110 Apex Specializations, and the 5 Path Paragons.",
        0, 2.5, "t5_chaos story_champion", {"type": "checkmark"}, 500, "dragon_head",
        icon="minecraft:nether_star", shape="hexagon", size=1.65, hide=True)

    # Precompute Gateway quest keys (one per Specialization)
    gateway_keys = {
        spec: f"guide_main_{SPECIAL[spec][0]}/path_{spec}/{GATEWAY_IDS[spec]}"
        for spec in SPECIAL
    }

    groups = {HUNTS: ["intro", *story, "story_champion", *optional, "master_hunter"]}
    for tree in ALL_TREES:
        slug = tree["slug"]
        group = "guide_" + slug
        groups[group] = []

        for idx, q in enumerate(tree["quests"]):
            key = group + "/" + q["id"]
            dep_keys = [group + "/" + d for d in q.get("deps", [])]
            atlas_apex = q.get("_atlas_apex_intro")
            if atlas_apex:
                # Hard 3-parent Gateway prerequisite for every Cross-Path Apex Specialization!
                dep_keys = [gateway_keys[p] for p in HYBRIDS[atlas_apex][1]]
            deps_str = " ".join(dep_keys) if dep_keys else "welcome"
            shape = q.get("shape", "circle")
            default_size = 1.35 if (shape == "hexagon" and idx == 0) else (1.2 if shape == "hexagon" else 1.0)
            size = max(default_size, q.get("size", 1.0))
            paragraphs = q["desc"]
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
                minimum=q.get("min", 0), optional=q.get("optional", False), legacy=q.get("legacy"))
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
        link(groups["guide_minecolonies_frontier"][0], -10.0, 7.5, "main:"),
        link(groups["guide_living_world"][0], -10.0, 2.5, "main:"),
        link(groups["guide_crossmod_bridges"][0], -10.0, -2.5, "main:"),
    ]
    board["quest_links"] = [link("welcome", -3, -11), link("victory", 3, 0)]
    chapters = [main, board]

    group_order = {gk: idx for idx, (gk, _) in enumerate(CHAPTER_GROUPS)}
    atlas_order = {"atlas_" + gk.removeprefix("apex_"): i for i, (gk, _) in enumerate(APEX_GROUPS)}
    main_order = {slug: i for i, slug in enumerate(MAIN_PATHS)}

    def tree_sort_key(t):
        s = t["slug"]
        go = group_order[t["group"]]
        if s.startswith("main_"):
            return (go, 0, main_order.get(s.removeprefix("main_"), 99), s)
        if s == "path_crossroads":
            return (go, 1, 0, s)
        if s.startswith("atlas_"):
            return (go, 0, atlas_order.get(s, 99), s)
        return (go, 0, 0, s)

    ordered_trees = sorted(ALL_TREES, key=tree_sort_key)
    entries = {t["slug"]: groups["guide_" + t["slug"]][0] for t in ALL_TREES}
    old_entries = {}
    for spec, (parent, *_) in SPECIAL.items():
        slug = "path_" + spec
        root = BRANCHES[slug]["quests"][0]["id"]
        entries[slug] = f"guide_main_{parent}/{slug}/{root}"
        old_entries[slug] = f"guide_{slug}/{root}"
    for apex_slug, a_tree in APEX_TREES.items():
        root = a_tree["quests"][0]["id"]
        if HYBRIDS[apex_slug][3]:
            main_parent = SPECIAL[HYBRIDS[apex_slug][1][0]][0]
            entries["hybrid_" + apex_slug] = f"guide_main_{main_parent}/pure_{apex_slug}/{root}"
        else:
            akey = HYBRIDS[apex_slug][2].removeprefix("apex_")
            entries["hybrid_" + apex_slug] = f"guide_atlas_{akey}/{apex_slug}/{root}"

    more = cross_links()
    for order, tree in enumerate(ordered_trees, 2):
        slug = tree["slug"]
        name = "guide_" + slug
        is_atlas = slug.startswith("atlas_")
        guide = chapter(name, tree["title"], tree["icon"], groups[name], order, tree["group"])
        welcome_x = -11.0 if is_atlas else -3.0
        guide["quest_links"] = [link("welcome", welcome_x, 0.0, name + ":")]

        if is_atlas:
            for apex_slug, parent_spec, gx, gy in tree.get("gw_links", []):
                guide["quest_links"].append(
                    link(gateway_keys[parent_spec], gx, gy, f"{name}:{apex_slug}:gw_{parent_spec}:")
                )

        for hop in tree.get("links", []) + more[slug]:
            target = hop["to"]
            if target not in entries:
                continue
            origin = "guide_" + hop.get("origin", slug) + ":"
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
    """Generate the player guide from the path, Specialization, and 110 Apex registry."""
    pure_count = sum(1 for d in HYBRIDS.values() if d[3])
    cross_count = sum(1 for d in HYBRIDS.values() if not d[3])
    out = [
        "# Vyx-Craft Paths & Apex Specializations",
        "",
        "Generated by `scripts/generate-quests.py` from `scripts/paths/registry.py`.",
        "",
        f"Vyx-Craft features **{len(MAIN_PATHS)} Main Paths**, **{len(SPECIAL)} Specializations** (6 per Main Path), "
        f"and **{len(HYBRIDS)} Triple-Combined Apex Specializations** ({pure_count} Pure Path Masters inline on their Main Path pages + "
        f"{cross_count} Cross-Path Hybrids across {len(APEX_GROUPS)} unified Atlases). "
        f"Every single Specialization leads into **exactly 11 Apex Specializations** (3 Pure Path Masters + 8 Cross-Path Hybrids) "
        f"with **zero duplicate parent triples** across all {len(HYBRIDS)} Apex trees.",
        "",
        "## 2-Slot Active Buff System & Path Harmony",
        "",
        "- **Slot 1 (1 active):** Right-click any completed **Main Path Emblem** (or its ascended **Paragon Emblem**, unlocked by completing the Main Path's Legend quest plus **any 2 of its 6 Pure Path Masters**; all 6 unlock the optional Supreme Path Master milestone).",
        "- **Slot 2 (1 active):** Right-click any completed **Specialization Emblem** (Tier 2–3) **or** any **Apex Specialization Crest** (Tier 3–5).",
        "- **Path Harmony:** Matching 1–2 Apex parents to your Slot 1 Main Path grants **+10% Elemental Resonance damage**; matching all 3 (Pure Path Master + matching Main Path) grants **+20% Resonance damage and -1s Resonance cooldown**.",
        "- **Controls:** Right-click to attune (60s swap cooldown), **Shift + Right-Click** to clear a slot anytime, or run `/vyx buffs` to inspect your active build.",
        "",
        "| Main Path | Standard Buff (Slot 1) | Paragon Ascension (Slot 1) | 6 Pure Masters (Any 2 Unlock Paragon) |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for m_slug, (m_title, _, _) in MAIN_PATHS.items():
        std_b, std_t, par_b, par_t, pures, _ = MAIN_BUFFS[m_slug]
        pure_list = ", ".join(HYBRIDS[p][0] for p in pures)
        out.append(
            f"| **{m_title}** | {std_b} — {std_t} | {par_b} — {par_t} | {pure_list} |"
        )
    out.append("")

    for slug, (title, tagline, specials) in MAIN_PATHS.items():
        out += [f"## {title}", "", tagline + ".", "", "| Specialization | Focus | 11 Apex Unlocks (★ = 3 Pure Masters, + 8 Cross-Path) |", "| :--- | :--- | :--- |"]
        for s_slug, s_title, focus, _ in specials:
            leads = ", ".join(
                ("★ " if HYBRIDS[h][3] else "") + HYBRIDS[h][0]
                for h in apex_for_spec(s_slug)
            )
            out.append(f"| **{s_title}** | {focus} | {leads} |")
        out.append("")

    out += [
        f"## The {pure_count} Pure Path Masters (Inline on Main Path Right Wings)",
        "",
        "Each Pure Path Master combines 3 sibling Specializations from the same Main Path. "
        "Complete **any 2 of 6** on a Main Path page (plus the path's Legend quest) to unlock Paragon Ascension, or finish all 6 for the optional Supreme Path Master crown.",
        "",
    ]
    for m_slug, (m_title, _, _) in MAIN_PATHS.items():
        out += [f"### {m_title} — 6 Pure Masters", "", "| Pure Path Master | 3 Parent Specializations | Play Style | Always On | Trait |", "| :--- | :--- | :--- | :--- | :--- |"]
        for h_slug in MAIN_BUFFS[m_slug][4]:
            title, parents, _, _, style, bonus, trait, _ = HYBRIDS[h_slug]
            p_str = " + ".join(SPECIAL[p][1] for p in parents)
            out.append(f"| **{title}** | {p_str} | {style} | {bonus} | {trait} |")
        out.append("")

    out += [
        f"## The {cross_count} Cross-Path Hybrid Apexes ({len(APEX_GROUPS)} Unified Atlases)",
        "",
        "Each Cross-Path Apex Specialization requires **all 3 parent Tier-3 Gateway Milestones** before unlocking. "
        "Forge the Apex Crest and right-click it to attune into Slot 2.",
        "",
    ]
    for gkey, gtitle in APEX_GROUPS:
        out += [f"### {gtitle} (10)", "", "| Apex Specialization | 3 Parent Specializations | Play Style | Always On | Trait |", "| :--- | :--- | :--- | :--- | :--- |"]
        for h_slug, (title, parents, fg, is_pure, style, bonus, trait, _) in HYBRIDS.items():
            if is_pure or fg != gkey:
                continue
            p_str = " + ".join(SPECIAL[p][1] for p in parents)
            out.append(f"| **{title}** | {p_str} | {style} | {bonus} | {trait} |")
        out.append("")

    out += [
        "## Keystones",
        "",
        "Each keystone is crafted from a pairing of mods, and late recipes of those mods need it. Check EMI for the recipe.",
        "",
        "| Keystone | Joins |",
        "| :--- | :--- |",
    ]
    out += [f"| **{title}** | {mods} |" for title, mods in KEYSTONES.values()]
    return "\n".join(out) + "\n"


def render():
    chapters, lang, chapter_groups = build()
    safe_lang = ftb_escape(lang)
    safe_groups = [{"id": grp["id"], "title": ftb_escape(grp["title"])} for grp in chapter_groups]
    data = dict(version=13, default_autoclaim_rewards="disabled", default_consume_items=False,
                default_quest_disable_jei=True, default_quest_shape="circle", default_reward_team=False,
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
    crests = [f"// Generated by scripts/generate-quests.py from the {len(HYBRIDS)} Apex Specializations.",
              "ServerEvents.recipes(event => {"]
    for name in HYBRIDS:
        tree = APEX_TREES.get(name)
        if tree and "crest" in tree:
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
