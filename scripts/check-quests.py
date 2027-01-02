#!/usr/bin/env python3
"""Offline consistency checks for the shared FTB questbook, 110 Apex Specializations
(30 Pure Path Masters inline on Main Paths + 80 Cross-Path Hybrids across 8 Atlases),
2-way Gateway linking, cluster-aware layout geometry, multi-route OR-gates, and recipes."""
import argparse
from collections import Counter
from itertools import combinations
from math import dist
from pathlib import Path
import json
import os
import pickle
import re
import runpy
import sys

parser = argparse.ArgumentParser(description="Validate the Vyx-Craft FTB Quests book.")
parser.add_argument(
    "--check-only",
    action="store_true",
    help="Validate in-memory generated output without requiring on-disk SNBT files to be up to date.",
)
parser.add_argument(
    "--allow-partial",
    action="store_true",
    help="Allow fewer than 110 authored Apex trees during Wave 2B development while still validating all authored trees and registry invariants.",
)
ARGS = parser.parse_args()

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parents[1]
ITEM_CATALOG_PATH = Path(os.environ.get("VYX_ITEM_CATALOG", "/home/alejo/.cache/vyx-testserver/item_catalog.json"))
ENTITY_CATALOG_PATH = Path(os.environ.get("VYX_ENTITY_CATALOG", "/home/alejo/.cache/vyx-testserver/entity_catalog.json"))
LIVE_DUMP_PATH = Path(os.environ.get("VYX_LIVE_DUMP", "/home/alejo/.cache/vyx-testserver/review/data/live.pkl"))


def load_registered_vyx_items():
    """Extract all vyx:* items actually registered by KubeJS startup scripts."""
    items = set()
    for p in (ROOT / "kubejs/startup_scripts").glob("*.js"):
        txt = p.read_text(encoding="utf-8")
        for m in re.finditer(r"['\"](vyx:[a-z0-9_]+)['\"]", txt):
            items.add(m.group(1))
    # Also parse dynamic emblem/paragon/crest registries from registry.py + startup scripts
    from paths.registry import (
        HYBRIDS, KEYSTONES, MAIN_PATHS, RETIRED_CREST_SLUGS,
        RETIRED_MAIN_SLUGS, RETIRED_SPEC_SLUGS, SPECIAL,
    )
    path_items_js = (ROOT / "kubejs/startup_scripts/vyx_path_items.js").read_text(encoding="utf-8")
    crests_js = (ROOT / "kubejs/startup_scripts/vyx_crests.js").read_text(encoding="utf-8")
    for slug in (*MAIN_PATHS, *SPECIAL, *RETIRED_MAIN_SLUGS, *RETIRED_SPEC_SLUGS):
        if re.search(rf"\b{re.escape(slug)}\b", path_items_js):
            items.add(f"vyx:emblem_{slug}")
    for slug in MAIN_PATHS:
        if "vyx:paragon_" in path_items_js and re.search(rf"\b{re.escape(slug)}\b", path_items_js):
            items.add(f"vyx:paragon_{slug}")
    for k in KEYSTONES:
        if k in path_items_js:
            items.add(f"vyx:{k}")
    for slug in (*HYBRIDS, *RETIRED_CREST_SLUGS):
        if re.search(rf"\b{re.escape(slug)}\b", crests_js):
            items.add(f"vyx:crest_{slug}")
    return items


def _require_catalog(path, label):
    # Missing catalogs must fail loudly. Skipping id checks here is how impossible quests shipped.
    if not path.exists():
        sys.exit(f"ERROR: {label} catalog not found at {path}. "
                 f"Point VYX_ITEM_CATALOG/VYX_ENTITY_CATALOG at the live dump or restore it; refusing to check blind.")
    return set(json.loads(path.read_text(encoding="utf-8")))


ITEM_CATALOG = _require_catalog(ITEM_CATALOG_PATH, "Item") | load_registered_vyx_items()
ENTITY_CATALOG = _require_catalog(ENTITY_CATALOG_PATH, "Entity")

if not LIVE_DUMP_PATH.exists():
    sys.exit(f"ERROR: Live pack dump not found at {LIVE_DUMP_PATH}. "
             f"Point VYX_LIVE_DUMP at live.pkl; source, biome and dimension checks cannot run without it.")
with LIVE_DUMP_PATH.open("rb") as _f:
    _live = pickle.load(_f)


def _result_id(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get("id") or value.get("item")
    return None


MADE_ITEMS = set()


def _collect_outputs(value):
    # Custom recipe types name their outputs result, output, results, outputs or output_item.
    if isinstance(value, dict):
        for _k, _v in value.items():
            if _k in ("result", "output", "output_item", "result_item", "product", "item_output"):
                _oid = _result_id(_v)
                if isinstance(_oid, str):
                    MADE_ITEMS.add(_oid)
            elif _k in ("results", "outputs") and isinstance(_v, list):
                for _entry in _v:
                    _oid = _result_id(_entry)
                    if isinstance(_oid, str):
                        MADE_ITEMS.add(_oid)
                    _deep_item_ids(_entry)
            _collect_outputs(_v)
    elif isinstance(value, list):
        for _entry in value:
            _collect_outputs(_entry)


def _deep_item_ids(value):
    # Some outputs nest the item one level deeper (for example basePredicate in crusher results).
    if isinstance(value, dict):
        for _k, _v in value.items():
            if _k == "item" and isinstance(_v, str):
                MADE_ITEMS.add(_v)
            _deep_item_ids(_v)
    elif isinstance(value, list):
        for _entry in value:
            _deep_item_ids(_entry)


for _rid, _raw in _live["rec"]:
    _collect_outputs(_raw if isinstance(_raw, dict) else json.loads(_raw))
LOOT_ITEMS = set(_live["loot"])
# KubeJS loot modifiers add drops that jar loot tables do not show.
for _js in (ROOT / "kubejs/server_scripts").glob("*.js"):
    for _m in re.finditer(r"LootEntry\.of\('([a-z0-9_.-]+:[a-z0-9_./-]+)'\)", _js.read_text(encoding="utf-8")):
        LOOT_ITEMS.add(_m.group(1))
# Items whose only source is mod code, verified in the jars. Keep this list small and reasoned.
CODE_DROP_SOURCES = {
    "simplybows:echo_bow/echo_bow": "SimplyBowsChestLootRules adds the unique bows to chests in code",
    "species:ichor_bottle": "IchorBlock and Mammutilation fill a glass bottle in code",
    "werewolves:injection_un_werewolf": "ModPlayerEventHandler swaps an empty syringe used on a werewolf",
    "bettertridents:trident_fragment": "BetterTridents adds it to Elder Guardian loot in code",
    "waystones:bound_scroll": "BlankScrollItem turns into it when used on a waystone",
    "iceandfire:lich_staff": "held by the Dread Lich, dropped at the equipment drop chance",
    "undergarden:ancient_chestplate": "worn by the Forgotten, which sets its own drop chance",
    "iceandfire:fire_dragon_heart": "dragon corpse harvest runs in mod code (loot table comment, FireDragonEntity)",
    "yungscavebiomes:prickly_peach": "PricklyPeachCactusBlock drops peaches in code",
    "hybrid_aquatic:black_pearl": "OysterBlock and GiantClamBlock yield pearls in code",
    "hybrid_aquatic:pearl": "OysterBlock and GiantClamBlock yield pearls in code",
    "farmersdelight:roast_chicken": "servings are taken from the feast block in code",
    "evilcraft:broom": "assembled by the special combine_broom_part recipe in the EvilCraft jar",
    "ars_nouveau:wilden_tribute": "Wilden Chimera tribute drop runs in mod code",
    "silentgear:blueprint_package": "every player starts with one in the Sovereign Pack (vyx_starter_chest.js)",
    "waystones:attuned_shard": "created by Waystones attunement code (AbstractAttunedShardItem)",
    "iceandfire:hippogryph_egg": "tamed hippogryphs lay eggs in mod code",
    "tombstone:ritual_flute": "created at soul-charged graves in mod code",
    "tombstone:seeker_rod": "created at soul-charged graves in mod code",
    "tombstone:lost_tablet": "fished up with the Rod of Misadventure loot code",
    "tombstone:scroll_of_projectile_reflection": "inscribed at soul-charged graves in mod code",
    "apotheosis:timeworn_fabric": "affix loot material granted by Apotheosis code loot",
    "apotheosis:mysterious_scrap_metal": "affix loot material granted by Apotheosis code loot",
    "apotheosis:luminous_crystal_shard": "affix loot material granted by Apotheosis code loot",
    "apotheosis:arcane_sands": "affix loot material granted by Apotheosis code loot",
    "apotheosis:gem": "cut from mined Apotheosis gems in code",
    "l2hostility:hostility_orb": "dropped by hostility mobs in mod code",
    "bountiful:bounty": "issued by the Bountiful bounty board in mod code",
    "goety:brew": "brewed in the witch cauldron system in mod code",
    "draconicevolution:dragon_heart": "dropped by dragons through the DE loot event handler in code",
    "apotheosis:potion_charm": "result is implied by the apotheosis:potion_charm_crafting recipe type",
    "aethersdelight:aechor_ice_cream": "scooped from the ice cream bucket block in code",
    "deep_aether:medal_of_honor": "awarded by the Valkyrie Queen flawless-kill reward in code",
    "thaumaturge:golem": "bound and recalled by the golem bell system in code",
    "neovitae:base_spiritus_soul_raw": "produced by the Crystallarium in mod code",
    "neovitae:prismatic_spiritus_gem": "produced by the Crystallarium in mod code",
    "neovitae:raw_crystal_shard": "produced by the Crystallarium in mod code",
}
# Whole classes whose sources run in code by design, each verified in the mod jars or pack scripts.
CODE_DROP_PATTERNS = [
    (r"^(ae2|arseng|appmek):.+_p2p_tunnel$", "an ME P2P Tunnel changes type when you click it with a matching item"),
    (r"^vyx:remembrance_", "dropped to Ascendant participants by vyx_ascendants.js"),
    (r"^vyx:crest_", "crafted via vyx_crest_recipes.js (classic 6-item) and vyx_cohesion_recipes.js (Emblem shortcut)"),
    (r"^relics:", "Relics loot templates roll in mod code (LootTemplate classes)"),
    (r"^reliquified_", "reliquified relic loot rolls in mod code"),
    (r"^jewelry:unique_", "unique jewelry rolls from structure code loot"),
    (r"^wildernature:", "guild commissions and bounties grant items in code (fur_cloak verified)"),
    (r"_minion_(upgrade|charm|binding|equipment)", "faction minion items are created by Vampirism/Werewolves code"),
    (r"^forbidden_arcanus:", "Hephaestus Forge rituals load from the mod datapack folder, outside the recipe manager (boss_catcher.json verified)"),
    (r"^createbigcannons:.*(cannon_barrel|screw_breech|breech)$", "cannon parts come from Create Big Cannons block casting recipes"),
    (r"^malum:(arcane|infernal|earthen|wicked)_spirit$", "spirits are harvested from mobs with a scythe in code"),
    (r"^cbc_at:", "cannon parts come from Create Big Cannons block recipes (casting, drilling, layering)"),
    (r"^moremekanismprocessing:(clump|dirty|shard)_", "ore processing products are registered by the mod in code"),
    (r"^hostilenetworks:.*_prediction$", "predictions are produced by simulation chambers in code"),
    (r"^ae2wtlib:wireless_universal_terminal$", "combined from two terminals by the ae2wtlib combine recipe in code"),
    (r"^iceandfire:(fire|ice|lightning)_dragon_heart$", "dragon hearts drop through corpse harvest code (loot table comment)"),
    (r"^simplyswords:(emberblade|frostfall|mjolnir|tempest|soulkeeper|soulrender|watcher_claymore|watching_warglaive|awakened_lichblade)$",
     "unique weapons roll from the simplyswords lootable_uniques tag in code"),
]
LIVE_FLUIDS = set(_live["reg"].get("minecraft:fluid", []))


def has_live_source(item_id):
    if item_id in MADE_ITEMS or item_id in LOOT_ITEMS or item_id in CODE_DROP_SOURCES:
        return True
    if any(re.search(pat, item_id) for pat, _why in CODE_DROP_PATTERNS):
        return True
    # Filled buckets come from registered fluids in tanks, with no crafting recipe.
    if item_id.endswith("_bucket"):
        _ns, _path = item_id.split(":", 1)
        _fluid = _path[: -len("_bucket")]
        return any(f"{_ns}:{_cand}" in LIVE_FLUIDS for _cand in (_fluid, f"flowing_{_fluid}", f"{_fluid}_source"))
    return False
LIVE_BIOMES = set(_live["reg"].get("minecraft:worldgen/biome", []))
BIOME_TAGS = _live["rtags"].get("minecraft:worldgen/biome", {})
# Advancements used as quest tasks. Each was confirmed in its mod jar; add new ones here after checking.
ADVANCEMENTS = {"eternal_starlight:challenge_gatekeeper"}
LIVE_DIMENSIONS = set(_live["reg"].get("minecraft:dimension", []))
BOSS_TROPHY_ITEMS = set()
for _t in range(1, 6):
    BOSS_TROPHY_ITEMS |= set(_live["tags"].get(f"vyx:boss_t{_t}", []))
del _live

g = runpy.run_path(str(Path(__file__).with_name("generate-quests.py")))
from paths.registry import APEX_GROUPS, HYBRIDS, KEYSTONES, MAIN_BUFFS, MAIN_PATHS, SPECIAL

chapters, lang, chapter_groups = g["build"]()
chapter, board, *guides = chapters
quests = [q for c in chapters for q in c["quests"]]
ids = [c["id"] for c in chapters] + [cg["id"] for cg in chapter_groups]
by_id = {q["id"]: q for q in quests}
home = chapter["autofocus_id"]
assert [q["id"] for q in quests if not q.get("dependencies")] == [home]
group_id_set = {cg["id"] for cg in chapter_groups}
source_failures = []

for q in quests:
    key = "quest." + q["id"]
    assert all(lang[key + "." + part] for part in ("title", "quest_subtitle", "quest_desc"))
    ids.extend(e["id"] for e in [q, *q["tasks"], *q["rewards"]])
    assert q["tasks"] and {r["type"] for r in q["rewards"]} == {"item", "xp"}
    if ITEM_CATALOG is not None:
        assert q["icon"]["id"] in ITEM_CATALOG, f"Unknown quest icon {q['icon']['id']} in {lang[key + '.title']}"
    for t in q["tasks"]:
        if t["type"] == "item":
            assert t["item"]["id"] in ITEM_CATALOG, f"Unknown task item {t['item']['id']} in {lang[key + '.title']}"
            assert not t["item"]["id"].endswith("_spawn_egg"), f"Spawn egg task item {t['item']['id']} in {lang[key + '.title']}"
            if not has_live_source(t["item"]["id"]):
                source_failures.append(f"{t['item']['id']} in {lang[key + '.title']}")
        elif t["type"] == "kill":
            assert t["entity"] in ENTITY_CATALOG, f"Unknown kill entity {t['entity']} in {lang[key + '.title']}"
        elif t["type"] == "biome":
            biome_id = t["biome"]
            if biome_id.startswith("#"):
                assert BIOME_TAGS.get(biome_id[1:]), f"Biome task tag {biome_id} is empty or unknown in {lang[key + '.title']}"
            else:
                assert biome_id in LIVE_BIOMES, f"Unknown biome task {biome_id} in {lang[key + '.title']}"
        elif t["type"] == "dimension":
            assert t["dimension"] in LIVE_DIMENSIONS, f"Unknown dimension task {t['dimension']} in {lang[key + '.title']}"
        elif t["type"] == "advancement":
            assert t["advancement"] in ADVANCEMENTS, f"Unchecked advancement task {t['advancement']} in {lang[key + '.title']}"
    for r in q["rewards"]:
        if r["type"] == "item":
            assert 1 <= r["count"] <= 64
            if ITEM_CATALOG is not None:
                assert r["item"]["id"] in ITEM_CATALOG, f"Unknown reward item {r['item']['id']} in {lang[key + '.title']}"
        else:
            assert 0 < r["xp"] <= 1000
    deps = q.get("dependencies", [])
    assert set(deps) <= by_id.keys()
    if "min_required_dependencies" in q:
        assert 0 < q["min_required_dependencies"] <= len(deps)

assert not source_failures, (
    f"{len(source_failures)} item tasks have no live source (no recipe, loot drop or verified code drop):\n"
    + "\n".join(source_failures)
)

for i, c in enumerate(chapters):
    assert c["order_index"] == i and lang[f"chapter.{c['id']}.title"]
    assert c["group"] in group_id_set
    assert c["autofocus_id"] in {q["id"] for q in c["quests"]}
    if ITEM_CATALOG is not None:
        assert c["icon"]["id"] in ITEM_CATALOG, f"Unknown chapter icon {c['icon']['id']} in {c['filename']}"
    chap_qids = {q["id"] for q in c["quests"]}
    is_main_path = c["filename"].startswith("guide_main_")
    is_atlas = c["filename"].startswith("guide_atlas_")
    seen_link_targets = set()
    for link in c["quest_links"]:
        ids.append(link["id"])
        assert link["linked_quest"] in by_id
        assert link["linked_quest"] not in chap_qids, f"Same-chapter quest_link in {c['filename']}: {link['linked_quest']}"
        if not (is_main_path or is_atlas):
            # Main Path pages repeat shared Cross-Path Apex links beside each parent branch,
            # and Atlas pages repeat shared parent Gateway links beside each Apex cluster.
            assert link["linked_quest"] not in seen_link_targets, f"Duplicate quest_link target in {c['filename']}: {link['linked_quest']}"
            seen_link_targets.add(link["linked_quest"])
    for a, b in combinations(c["quests"] + c["quest_links"], 2):
        assert dist((a["x"], a["y"]), (b["x"], b["y"])) >= (a["size"] + b["size"]) / 2 + 0.2, (
            f"Overlap in {c['filename']}: ({a['x']},{a['y']}) vs ({b['x']},{b['y']})"
        )

assert len(ids) == len(set(ids)), "Duplicate FTB Quest IDs detected!"

pages = {c["filename"].removeprefix("guide_"): c for c in guides}
tree_by_slug = {t["slug"]: t for t in g["ALL_TREES"]}
groups = {cg["title"]: cg["id"] for cg in chapter_groups}
gateway_qids = {}
for spec in SPECIAL:
    frag = g["BRANCHES"]["path_" + spec]
    gw_q = next(q for q in frag["quests"] if q["id"] == frag["gateway"])
    gateway_qids[spec] = g["uid"]("quest:" + gw_q.get("legacy", f"guide_path_{spec}:{gw_q['id']}"))


def guide_id(slug, q):
    seed = q.get("legacy", f"guide_{slug}:{q['id']}")
    return g["uid"]("quest:" + seed)


apex_intro_qids = {}
apex_capstone_qids = {}
for _apex_slug, _a_tree in g["APEX_TREES"].items():
    _intro_q = _a_tree["quests"][0]
    _cap_id = g["capstone_quest_id"](_apex_slug, _a_tree)
    _cap_q = next(q for q in _a_tree["quests"] if q["id"] == _cap_id)
    apex_intro_qids[_apex_slug] = guide_id("hybrid_" + _apex_slug, _intro_q)
    apex_capstone_qids[_apex_slug] = guide_id("hybrid_" + _apex_slug, _cap_q)
apex_capstone_qid_to_slug = {qid: slug for slug, qid in apex_capstone_qids.items()}

# Validate guide dependencies (allowing Gateway deps on Cross-Path Atlas Apex intros)
for c in guides:
    chap_ids = {q["id"] for q in c["quests"]}
    slug = c["filename"].removeprefix("guide_")
    is_atlas = slug.startswith("atlas_")
    allowed_external = {home}
    if is_atlas:
        atlas_tree = tree_by_slug[slug]
        for h_slug in atlas_tree.get("apex_intros", {}):
            allowed_external |= {gateway_qids[p] for p in HYBRIDS[h_slug][1]}
    for q in c["quests"]:
        deps = q.get("dependencies", [])
        assert len(deps) >= 1 and set(deps) <= (chap_ids | allowed_external), (
            f"Invalid guide deps in {c['filename']} quest {q['id']}: {set(deps) - chap_ids}"
        )
        assert len(lang[f"quest.{q['id']}.quest_desc"]) >= 2
        assert q["tasks"][0]["type"] in ("item", "checkmark", "kill", "dimension", "biome", "advancement")


def reachable(skip=(), strict=False):
    done = set()
    while True:
        before = len(done)
        for q in quests:
            deps = q.get("dependencies", [])
            need = len(deps) if strict else q.get("min_required_dependencies", len(deps))
            if q["id"] not in skip and len(done.intersection(deps)) >= need:
                done.add(q["id"])
        if len(done) == before:
            return done


assert reachable(strict=True) == set(by_id), "Dependency cycle detected!"


def campaign(key):
    return g["uid"]("quest:00_main_campaign:" + key)


def hunt_id(key):
    section = "00_boss_bounties_revised" if key in {"b_yeti", "b_eots", "b_ender_guardian"} else "00_boss_bounties"
    return g["uid"](f"quest:{section}:{key}")


def targets(page):
    return {link["linked_quest"] for link in page["quest_links"]}


victory, chaos, master = map(campaign, ("victory", "t5_chaos", "master_hunter"))
champion = hunt_id("story_champion")
expected_story = (
    ("wroughtnaut", "void_blossom", "ur_ghast"),
    ("valkyrie_queen", "vizier", "ancient_entity"),
    ("wither", "fire_dragon", "apostle"),
    ("warden", "dragon", "harbinger", "twilight_demon"),
    ("ignis", "ender_guardian"),
)
story = [hunt_id("b_" + boss) for tier in expected_story for boss in tier]
contracts = {hunt_id(key) for key in g["BOUNTIES"]}
optional = contracts - set(story)
assert len(contracts) == 42 and len(story) == 15 and len(optional) == 27
assert {q["id"] for q in board["quests"]} == {hunt_id("intro"), champion, master, *contracts}
assert champion in targets(chapter) and victory in targets(board)
assert by_id[champion]["dependencies"] == story
assert set(by_id[master]["dependencies"]) == contracts
assert set(by_id[victory]["dependencies"]) == {champion, chaos}
assert by_id[chaos]["tasks"][0]["item"]["id"] == "draconicevolution:chaos_shard"
assert by_id[champion]["shape"] == "hexagon" and by_id[champion]["size"] == 1.5
assert by_id[champion]["hide_dependency_lines"]
for milestone in (master, champion, victory):
    assert "min_required_dependencies" not in by_id[milestone]
    assert by_id[milestone]["tasks"][0]["type"] == "checkmark"
for tier, names in enumerate(expected_story, 1):
    for name in names:
        key = hunt_id("b_" + name)
        assert by_id[key]["shape"] == "rsquare" and by_id[key]["y"] < by_id[champion]["y"]
        assert lang[f"quest.{key}.quest_subtitle"].startswith(f"Story Boss {story.index(key)+1}/15 • T{tier} •")
for key in optional:
    assert by_id[key]["shape"] == "diamond" and by_id[key]["y"] > by_id[champion]["y"]
    assert lang[f"quest.{key}.quest_subtitle"].startswith("Optional Hunt •")
for key in contracts:
    assert by_id[key]["dependencies"] == [hunt_id("intro")]
    assert len(lang[f"quest.{key}.quest_desc"]) == 2
    done = reachable({key})
    assert master not in done
    assert (victory in done) == (key in optional)
for key in (chaos, champion):
    assert victory not in reachable({key})
skip_guides = {q["id"] for c in guides for q in c["quests"]}
for pair in combinations(["t1_tf_dim", "t2_nether", "t2_aether"], 2):
    for realm in ("t4_end", "t4_otherside"):
        for final in ("t5_mars", "t5_draconic"):
            assert victory in reachable(skip_guides | optional | {master} | {campaign(k) for k in (*pair, realm, final)})
# Space is optional: the End alone must lead to victory.
space = {campaign(k) for k in ("t5_rocket_station", "t5_moon", "t5_mars", "t5_draconic")}
assert victory in reachable(skip_guides | optional | {master} | space)
assert not any(t.get("item", {}).get("id", "").startswith("endrem:") for q in quests for t in q["tasks"])


def check_layout(page, cluster_roots=None):
    """Check that visible dependency lines connect every quest to its cluster root
    and never cross a node or another line."""
    nodes = {q["id"]: q for q in page["quests"]}
    edges = [(nodes[d], q) for q in nodes.values() if not q.get("hide_dependency_lines")
             for d in q["dependencies"] if d in nodes]
    connected = set(cluster_roots) if cluster_roots is not None else {page["autofocus_id"]}
    assert connected <= nodes.keys(), f"Invalid cluster roots in {page['filename']}: {connected - nodes.keys()}"
    while True:
        before = len(connected)
        for a, b in edges:
            if a["id"] in connected or b["id"] in connected:
                connected.update((a["id"], b["id"]))
        if len(connected) == before:
            break
    assert connected == nodes.keys(), f"Visually disconnected quests in {page['filename']}: {nodes.keys() - connected}"

    def side(a, b, p):
        return (b["x"] - a["x"]) * (p["y"] - a["y"]) - (b["y"] - a["y"]) * (p["x"] - a["x"])

    for (a, b), (c, d) in combinations(edges, 2):
        assert not (side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0), (
            f"Crossed lines in {page['filename']} at {b['id']} and {d['id']}"
        )
    for a, b in edges:
        dx, dy = b["x"] - a["x"], b["y"] - a["y"]
        length_sq = dx * dx + dy * dy
        for p in page["quests"] + page["quest_links"]:
            projection = (p["x"] - a["x"]) * dx + (p["y"] - a["y"]) * dy
            if 0 < projection < length_sq:
                assert side(a, b, p) ** 2 >= length_sq * (p["size"] / 2 + 0.1) ** 2, (
                    f"Line to {b['id']} passes through {p['id']} in {page['filename']}"
                )


def check_cluster_connectivity(page, root_qid, cluster_qids, label):
    """Verify every quest in an Apex cluster connects visibly to its own intro quest."""
    cset = set(cluster_qids)
    assert root_qid in cset, f"Missing cluster root in {label}"
    nodes = {q["id"]: q for q in page["quests"] if q["id"] in cset}
    edges = [(d, q["id"]) for q in nodes.values() if not q.get("hide_dependency_lines")
             for d in q["dependencies"] if d in nodes]
    connected = {root_qid}
    while True:
        before = len(connected)
        for a, b in edges:
            if a in connected or b in connected:
                connected.update((a, b))
        if len(connected) == before:
            break
    assert connected == cset, f"Disconnected quest(s) in {label}: {cset - connected}"


def check_cluster_uniqueness(cluster_qids, label):
    """Verify zero duplicate task items, kills, titles, or desc paragraphs inside one cluster."""
    seen_items, seen_kills, seen_titles, seen_paras = {}, {}, {}, {}
    for qid in cluster_qids:
        q = by_id[qid]
        qtitle = lang[f"quest.{qid}.title"]
        tl = qtitle.strip().lower()
        assert tl not in seen_titles, f"Repeated title '{qtitle}' in {label}"
        seen_titles[tl] = qid
        for t in q["tasks"]:
            if t["type"] == "item":
                iid = t["item"]["id"]
                assert iid not in seen_items, f"Repeated task item {iid} in {label}: {seen_items[iid]} vs {qtitle}"
                seen_items[iid] = qtitle
            elif t["type"] == "kill":
                eid = t["entity"]
                assert eid not in seen_kills, f"Repeated kill {eid} in {label}: {seen_kills[eid]} vs {qtitle}"
                seen_kills[eid] = qtitle
        for para in lang[f"quest.{qid}.quest_desc"]:
            seen_paras.setdefault(para, []).append(qid)
    for para, owners in seen_paras.items():
        if len(set(owners)) == 2:
            assert False, f"Duplicate desc paragraph inside {label}: {para[:60]}..."


# =========================================================================
# 5 MAIN PATHS, 30 SPECIALIZATIONS, 110 TRIPLE APEX SPECIALIZATIONS CHECKS
# =========================================================================
assert len(chapter_groups) == 10, f"Expected 10 chapter groups, got {len(chapter_groups)}"
assert len(MAIN_PATHS) == 5 and len(SPECIAL) == 30 and len(HYBRIDS) == 110
assert len(APEX_GROUPS) == 8
assert {t for t in pages if t.startswith("main_")} == {"main_" + m for m in MAIN_PATHS}
assert not set(pages).intersection(g["BRANCHES"])
assert not any(s.startswith("hybrid_") for s in pages), "Individual hybrid_* chapters should be merged into Main Paths and Atlases!"
assert not any(k.startswith("p_") for k, _ in g["CHAPTER_GROUPS"])
expected_atlas_slugs = {"atlas_" + gk.removeprefix("apex_") for gk, _ in APEX_GROUPS}
assert {s for s, c in pages.items() if c["group"] == groups["Apex • Cross-Path Atlases (80)"]} == expected_atlas_slugs

# Verify 110-Apex hypergraph invariants: 30 Pure + 80 Cross-Path, 0 dup triples,
# exact 3 Pure + 8 Cross = 11 Apexes per Spec, 6 Pure/Main Path, 10 Cross/Atlas.
assert len({frozenset(d[1]) for d in HYBRIDS.values()}) == 110, "Duplicate parent triple in HYBRIDS!"
spec_deg = Counter()
spec_pure = Counter()
spec_cross = Counter()
atlas_counts = Counter()
atlas_group_keys = {gk for gk, _ in APEX_GROUPS}
for h_slug, (title, parents, fg, is_pure, *_) in HYBRIDS.items():
    assert len(parents) == 3 and len(set(parents)) == 3, h_slug
    if is_pure:
        assert len({SPECIAL[p][0] for p in parents}) == 1, f"Pure Apex {h_slug} mixes main paths"
        assert fg == "apex_pure", h_slug
    else:
        assert fg != "apex_pure" and fg in atlas_group_keys, h_slug
        atlas_counts[fg] += 1
    for p in parents:
        spec_deg[p] += 1
        if is_pure:
            spec_pure[p] += 1
        else:
            spec_cross[p] += 1
assert sum(1 for d in HYBRIDS.values() if d[3]) == 30
assert sum(1 for d in HYBRIDS.values() if not d[3]) == 80
assert all(spec_pure[s] == 3 for s in SPECIAL), {s: spec_pure[s] for s in SPECIAL if spec_pure[s] != 3}
assert all(spec_cross[s] == 8 for s in SPECIAL), {s: spec_cross[s] for s in SPECIAL if spec_cross[s] != 8}
assert all(spec_deg[s] == 11 for s in SPECIAL), {s: spec_deg[s] for s in SPECIAL if spec_deg[s] != 11}
assert all(atlas_counts[gk] == 10 for gk, _ in APEX_GROUPS), dict(atlas_counts)
for m_slug, data in MAIN_BUFFS.items():
    pures = data[4]
    assert len(pures) == 6 and len(set(pures)) == 6, (m_slug, pures)
    assert all(HYBRIDS[p][3] and all(SPECIAL[s][0] == m_slug for s in HYBRIDS[p][1]) for p in pures), (m_slug, pures)

if not ARGS.allow_partial:
    missing_apex = set(HYBRIDS) - set(g["APEX_TREES"])
    assert not missing_apex, f"Missing {len(missing_apex)} Apex tree definitions (pass --allow-partial during Wave 2B): {sorted(missing_apex)[:10]}"

entries = {s: c["autofocus_id"] for s, c in pages.items()}
entries.update({s: guide_id(s, t["quests"][0]) for s, t in g["BRANCHES"].items()})
entries.update({"hybrid_" + s: qid for s, qid in apex_intro_qids.items()})

# Track cluster ownership per chapter for duplicate-paragraph checks
chapter_clusters = {}

for tree in g["PATH_TREES"]:
    if "branches" not in tree:
        continue
    slug = tree["slug"]
    main_slug = slug.removeprefix("main_")
    merged_tree = tree_by_slug[slug]
    page = pages[slug]
    assert page["group"] == groups["The Five Paths"]

    pure_slugs = MAIN_BUFFS[main_slug][4]
    authored_pures = [p for p in pure_slugs if p in g["APEX_TREES"]]
    if not ARGS.allow_partial:
        assert len(authored_pures) == 6, f"{slug} expected 6 Pure Masters, got {len(authored_pures)}"

    pure_intro_set = {apex_intro_qids[p] for p in authored_pures}
    pure_gate_qid = guide_id(slug, {"id": merged_tree["pure_gate_id"]}) if merged_tree.get("pure_gate_id") else None
    supreme_qid = guide_id(slug, {"id": merged_tree["supreme_id"]}) if merged_tree.get("supreme_id") else None
    main_roots = {page["autofocus_id"], *pure_intro_set}
    if pure_gate_qid:
        main_roots.add(pure_gate_qid)
    if supreme_qid:
        main_roots.add(supreme_qid)
    check_layout(page, main_roots)

    trunk = {q["id"]: guide_id(slug, q) for q in tree["quests"]}
    expected_ids = set(trunk.values())
    if pure_gate_qid:
        expected_ids.add(pure_gate_qid)
    if supreme_qid:
        expected_ids.add(supreme_qid)
    expected_specs = {s for s, data in SPECIAL.items() if "main_" + data[0] == slug}
    assert len(expected_specs) == len(tree["branches"]) == 6
    assert {s for s, *_ in tree["branches"]} == expected_specs

    # Check Main Path Emblem, Pure Gate (2/6), Paragon (Legend + Pure Gate), and optional Supreme (6/6)
    assert any(r.get("item", {}).get("id") == f"vyx:emblem_{main_slug}" for qid in trunk.values() for r in by_id[qid]["rewards"]), slug
    paragon_qs = [by_id[trunk[q["id"]]] for q in tree["quests"] if q.get("paragon") or q["id"].endswith("_paragon")]
    assert len(paragon_qs) == 1, f"{slug} must have exactly 1 Paragon capstone quest"
    paragon_q = paragon_qs[0]
    paragon_src = next(q for q in tree["quests"] if q.get("paragon") or q["id"].endswith("_paragon"))
    trunk_legend_qids = {trunk[d] for d in paragon_src["deps"]}
    assert pure_gate_qid and supreme_qid, f"{slug} missing pure_gate or supreme milestone"
    pure_gate_q = by_id[pure_gate_qid]
    supreme_q = by_id[supreme_qid]
    authored_pure_cap_qids = {apex_capstone_qids[p] for p in authored_pures}
    assert set(pure_gate_q["dependencies"]) == authored_pure_cap_qids, slug
    assert pure_gate_q.get("hide_dependency_lines"), slug
    if len(authored_pure_cap_qids) >= 2:
        assert pure_gate_q.get("min_required_dependencies") == 2, slug
    assert set(paragon_q["dependencies"]) == trunk_legend_qids | {pure_gate_qid}, slug
    assert "min_required_dependencies" not in paragon_q, f"Paragon {slug} must require BOTH trunk Legend AND pure_gate"
    assert any(r.get("item", {}).get("id") == f"vyx:paragon_{main_slug}" for r in paragon_q["rewards"]), slug
    assert supreme_q.get("optional") is True and supreme_q.get("hide_dependency_lines"), slug
    assert set(supreme_q["dependencies"]) == authored_pure_cap_qids, slug

    # Reachability proof for Paragon: requires trunk Legend AND >= 2 Pure Masters
    for leg_qid in trunk_legend_qids:
        assert paragon_q["id"] not in reachable({leg_qid}), f"Paragon {slug} reachable without trunk Legend!"
    if len(authored_pure_cap_qids) >= 2:
        # Skipping all but 1 Pure Master must block Paragon
        caps_list = sorted(authored_pure_cap_qids)
        assert paragon_q["id"] not in reachable(set(caps_list[1:])), f"Paragon {slug} reachable with only 1 Pure Master!"
    if len(authored_pure_cap_qids) >= 3:
        # Keeping trunk + any 2 Pure Masters (skipping all other Pure Masters) must keep Paragon reachable
        caps_list = sorted(authored_pure_cap_qids)
        assert paragon_q["id"] in reachable(set(caps_list[2:])), f"Paragon {slug} unreachable with 2 of {len(caps_list)} Pure Masters!"

    # Check all inline Pure Masters on this Main Path's Right Wing
    pure_all_qids = set()
    clusters_for_page = []
    for p_slug in authored_pures:
        p_tree = g["APEX_TREES"][p_slug]
        p_qids = [guide_id("hybrid_" + p_slug, q) for q in p_tree["quests"]]
        expected_ids.update(p_qids)
        pure_all_qids.update(p_qids)
        clusters_for_page.append((f"{slug}/pure_{p_slug}", p_qids))
        check_cluster_connectivity(page, apex_intro_qids[p_slug], p_qids, f"{slug}/pure_{p_slug}")
        check_cluster_uniqueness(p_qids, f"{slug}/pure_{p_slug}")
        intro_q = by_id[apex_intro_qids[p_slug]]
        expected_gws = {gateway_qids[p] for p in HYBRIDS[p_slug][1]}
        assert set(intro_q["dependencies"]) == expected_gws, f"Inline Pure Master {p_slug} intro deps != 3 Gateways"
        assert intro_q.get("hide_dependency_lines"), f"Inline Pure Master {p_slug} intro must hide dependency lines"
        assert intro_q["icon"]["id"] == f"vyx:crest_{p_slug}", p_slug
        cap_q = by_id[apex_capstone_qids[p_slug]]
        assert any(t.get("item", {}).get("id") == f"vyx:crest_{p_slug}" for t in cap_q["tasks"]), p_slug
        if ITEM_CATALOG is not None:
            assert set(p_tree.get("crest", [])) <= ITEM_CATALOG, (p_slug, set(p_tree.get("crest", [])) - ITEM_CATALOG)

    zones = {-1: [], 1: []}
    non_pure_qids = list(trunk.values()) + [pure_gate_qid, supreme_qid]
    for spec, anchor, dx, dy in tree["branches"]:
        name = "path_" + spec
        fragment = g["BRANCHES"][name]
        branch = [by_id[guide_id(name, q)] for q in fragment["quests"]]
        expected_ids.update(q["id"] for q in branch)
        non_pure_qids.extend(q["id"] for q in branch)
        assert branch[0]["dependencies"] == [trunk[anchor]] and not branch[0].get("hide_dependency_lines")
        assert any(r.get("item", {}).get("id") == f"vyx:emblem_{spec}" for q in branch for r in q["rewards"])
        gw_qid = gateway_qids[spec]
        assert gw_qid in {q["id"] for q in branch}, f"Gateway {gw_qid} missing from {name}"
        assert by_id[gw_qid]["shape"] == "hexagon", f"Gateway {gw_qid} must be hexagon"
        mods = {task["item"]["id"].split(":")[0] for q in branch for task in q["tasks"] if task["type"] == "item"}
        assert len(mods - {"minecraft", "vyx"}) >= 5, f"{spec} only uses {mods}"
        for src, q in zip(fragment["quests"], branch):
            assert (q["x"], q["y"]) == (src["x"] + dx, src["y"] + dy)
        # Optional explicit lane independence check (for Wave 3 multi-route branches)
        if "lanes" in fragment:
            lanes_map = fragment["lanes"]
            for lane_name, lane_ids in lanes_map.items():
                other_qids = {
                    guide_id(name, next(q for q in fragment["quests"] if q["id"] == qid))
                    for lname, lids in lanes_map.items() if lname != lane_name
                    for qid in lids if qid not in lane_ids
                }
                assert gw_qid in reachable(other_qids), f"Branch {name} Gateway unreachable via solo lane '{lane_name}'"

        cross_combos = g["cross_apex_for_spec"](spec)
        assert len(cross_combos) == 8
        authored_cross = [h for h in cross_combos if h in g["APEX_TREES"]]
        if not ARGS.allow_partial:
            assert len(authored_cross) == 8, f"{name} expected 8 Cross-Path Apex links, got {len(authored_cross)}"
        expected_apex_link_ids = {
            g["uid"](f"link:guide_{name}:apex:guide_atlas_{HYBRIDS[h][2].removeprefix('apex_')}/{h}/{g['APEX_TREES'][h]['quests'][0]['id']}")
            for h in authored_cross
        }
        links = [link for link in page["quest_links"] if link["id"] in expected_apex_link_ids]
        assert len(links) == len(authored_cross), f"{name} expected {len(authored_cross)} Cross-Path Apex links, got {len(links)}"
        assert {link["linked_quest"] for link in links} == {apex_intro_qids[h] for h in authored_cross}
        assert all(link["shape"] == "hexagon" for link in links)
        assert all(link["x"] > max(q["x"] for q in branch) and abs(link["y"] - dy) <= 4.5 for link in links)

        frag_link_ids = {
            g["uid"](f"link:guide_{name}:guide_{l['to']}/{tree_by_slug[l['to']]['quests'][0]['id']}")
            for l in fragment["links"] if l["to"] in tree_by_slug
        }
        emitted_links = [link for link in page["quest_links"] if link["id"] in frag_link_ids]
        zone = branch + links + emitted_links
        sign = 1 if dy > 0 else -1
        assert min(sign * n["y"] for n in zone) >= max(sign * by_id[k]["y"] for k in trunk.values()) + 3.5, (slug, spec)
        zones[sign].append((min(n["x"] for n in zone), max(n["x"] for n in zone), by_id[trunk[anchor]]["x"]))

    # Per-cluster uniqueness for Trunk + 6 Specs (separate from the 6 Pure Master clusters!)
    check_cluster_uniqueness(non_pure_qids, f"{slug}/trunk+specs")
    clusters_for_page.append((f"{slug}/trunk+specs", non_pure_qids))
    chapter_clusters[page["filename"]] = clusters_for_page

    assert expected_ids == {q["id"] for q in page["quests"]}
    for row in zones.values():
        assert len(row) == 3
        row.sort()
        for left, right in zip(row, row[1:]):
            assert right[0] - left[1] >= 1.5 and left[2] <= right[2], (slug, row)

# Check all 8 unified Cross-Path Atlas chapters
for gkey, gtitle in APEX_GROUPS:
    key = gkey.removeprefix("apex_")
    slug = f"atlas_{key}"
    page = pages[slug]
    atlas_tree = tree_by_slug[slug]
    assert page["group"] == groups["Apex • Cross-Path Atlases (80)"]
    expected_group_slugs = [h for h, d in HYBRIDS.items() if not d[3] and d[2] == gkey]
    assert len(expected_group_slugs) == 10
    authored_group_slugs = [h for h in expected_group_slugs if h in g["APEX_TREES"]]
    if not ARGS.allow_partial:
        assert len(authored_group_slugs) == 10, f"{slug} expected 10 Cross-Path Apexes, got {len(authored_group_slugs)}"

    atlas_roots = {page["autofocus_id"]} | {apex_intro_qids[h] for h in authored_group_slugs}
    check_layout(page, atlas_roots)

    clusters_for_atlas = [(f"{slug}/hub", [page["autofocus_id"]])]
    page_link_ids = {l["id"]: l["linked_quest"] for l in page["quest_links"]}
    for h_slug in authored_group_slugs:
        a_tree = g["APEX_TREES"][h_slug]
        a_qids = [guide_id("hybrid_" + h_slug, q) for q in a_tree["quests"]]
        clusters_for_atlas.append((f"{slug}/{h_slug}", a_qids))
        check_cluster_connectivity(page, apex_intro_qids[h_slug], a_qids, f"{slug}/{h_slug}")
        check_cluster_uniqueness(a_qids, f"{slug}/{h_slug}")
        parents = HYBRIDS[h_slug][1]
        expected_gws = {gateway_qids[p] for p in parents}
        intro = by_id[apex_intro_qids[h_slug]]
        assert set(intro["dependencies"]) == expected_gws, f"Atlas Apex {h_slug} intro deps != 3 Gateways"
        assert intro.get("hide_dependency_lines"), f"Atlas Apex {h_slug} intro must hide dependency lines"
        for p_spec in parents:
            gw_link_id = g["uid"](
                f"link:guide_{slug}:{h_slug}:gw_{p_spec}:guide_main_{SPECIAL[p_spec][0]}/path_{p_spec}/{g['GATEWAY_IDS'][p_spec]}"
            )
            assert page_link_ids.get(gw_link_id) == gateway_qids[p_spec], f"Atlas {slug} missing Gateway link {p_spec} for {h_slug}"
        assert intro["icon"]["id"] == f"vyx:crest_{h_slug}", h_slug
        cap_q = by_id[apex_capstone_qids[h_slug]]
        assert any(t.get("item", {}).get("id") == f"vyx:crest_{h_slug}" for t in cap_q["tasks"]), h_slug
        if ITEM_CATALOG is not None:
            assert set(a_tree.get("crest", [])) <= ITEM_CATALOG, (h_slug, set(a_tree.get("crest", [])) - ITEM_CATALOG)
    chapter_clusters[page["filename"]] = clusters_for_atlas

# Multi-route OR-gate & optional: true prerequisite verification across the ENTIRE questbook!
optional_qids = {q["id"] for q in quests if q.get("optional")}
strict_or_qids = {q["id"] for q in chapter["quests"]} | {
    q["id"] for c in guides if c["filename"].startswith(("guide_main_", "guide_atlas_")) for q in c["quests"]
}
for q in quests:
    deps = q.get("dependencies", [])
    min_req = q.get("min_required_dependencies")
    if min_req is not None and min_req < len(deps):
        skippable = [d for d in deps if q["id"] in reachable({d})]
        if q["id"] in strict_or_qids or min_req == 1:
            unskippable = [lang[f"quest.{d}.title"] for d in deps if d not in skippable]
            assert not unskippable, (
                f"OR-gate quest '{lang['quest.' + q['id'] + '.title']}' ({q['id']}) "
                f"becomes unreachable when skipping dependency: {unskippable}"
            )
        else:
            # Mod-guide partial-mastery capstones may include a shared spine dep alongside
            # sibling wings; verify at least (len - min + 1) distinct branches are skippable.
            need_skippable = len(deps) - min_req + 1
            assert len(skippable) >= need_skippable, (
                f"Partial-mastery quest '{lang['quest.' + q['id'] + '.title']}' ({q['id']}) "
                f"only has {len(skippable)} skippable branches (need >= {need_skippable})"
            )
    if not q.get("optional"):
        opt_deps = set(deps) & optional_qids
        if opt_deps:
            non_opt_count = len(set(deps) - opt_deps)
            need = min_req if min_req is not None else len(deps)
            assert non_opt_count >= need, (
                f"Non-optional quest '{lang['quest.' + q['id'] + '.title']}' ({q['id']}) "
                f"requires optional prerequisite(s): {opt_deps}"
            )

extra_links = g["cross_links"]()
for tree in g["ALL_TREES"]:
    slug = tree["slug"]
    page = pages[slug]
    links = {(l["x"], l["y"]): l["linked_quest"] for l in page["quest_links"]}
    for hop in tree.get("links", []) + extra_links[slug]:
        if hop["to"] not in entries:
            continue
        assert links[hop["x"], hop["y"]] == entries[hop["to"]], (slug, hop)

used = {i.split("*")[0] for t in g["ALL_TREES"] for q in t["quests"] if isinstance(q["item"], str) for i in q["item"].split()}
assert {"vyx:" + k for k in KEYSTONES} <= used, "Keystones without a quest: " + str({"vyx:" + k for k in KEYSTONES} - used)

if ITEM_CATALOG is not None:
    for _, _, _, title, output, _, inputs, _ in g["PROJECTS"]:
        items = {i for i in inputs.split() if not i.startswith("#")} | {output}
        assert items <= ITEM_CATALOG, (title, items - ITEM_CATALOG)

# =========================================================================
# Reward tiers, duplicate text, tier order, and link targets
# =========================================================================

def reward_tier(item_id):
    m = re.fullmatch(r"vyx:tier_([1-5])_catalyst", item_id)
    if m:
        return int(m.group(1))
    if item_id.startswith("vyx:keystone_"):
        return 4
    if item_id.startswith(("vyx:crest_", "vyx:paragon_")):
        return 5
    if item_id.startswith("vyx:emblem_"):
        return 3
    if item_id in {"apotheosis:godforged_pearl", "draconicevolution:wyvern_core"}:
        return 4
    if item_id in {"draconicevolution:chaos_shard", "draconicevolution:awakened_core",
                   "draconicevolution:chaotic_core", "draconicevolution:crafting_core",
                   "draconicevolution:awakened_draconium_ingot", "draconicevolution:awakened_draconium_block",
                   "mekanism:pellet_antimatter"}:
        return 5
    if item_id.startswith("draconicevolution:item_chaotic_") or "mekasuit" in item_id:
        return 5
    if item_id in BOSS_TROPHY_ITEMS:
        return 3
    return None


quest_tiers = {}
for _qk in ("t1_key", "t1_tf_dim", "t2_tf_climax", "t2_nether", "t2_aether", "t3_ug_cat", "t3_es_eye",
            "t3_ug_dim", "t3_es_dim", "t4_heart", "t4_otherside", "t4_end", "t5_rocket_station",
            "t5_moon", "t5_mars", "t5_draconic", "t5_chaos"):
    quest_tiers[campaign(_qk)] = int(_qk[1])
for _q in quests:
    _m = re.search(r"• T([1-5]) •", lang[f"quest.{_q['id']}.quest_subtitle"])
    if _m:
        quest_tiers[_q["id"]] = int(_m.group(1))

reward_violations = []
for _c in chapters:
    _slug = _c["filename"].removeprefix("guide_")
    _is_main = _c["filename"].startswith("guide_main_")
    for _idx, _q in enumerate(_c["quests"]):
        _title = lang[f"quest.{_q['id']}.title"]
        _last = _idx == len(_c["quests"]) - 1
        _apex_cap_slug = apex_capstone_qid_to_slug.get(_q["id"])
        for _r in _q["rewards"]:
            if _r["type"] != "item":
                continue
            _iid = _r["item"]["id"]
            _rt = reward_tier(_iid)
            if _rt is None:
                continue
            _qt = quest_tiers.get(_q["id"])
            if _qt is not None and _rt > _qt:
                reward_violations.append(f"{_iid} (tier {_rt}) rewards a tier {_qt} quest: {_title}")
            elif _qt is None and _c in guides:
                _xp = sum(r["xp"] for r in _q["rewards"] if r["type"] == "xp")
                if _iid.startswith("vyx:tier_") or _iid.startswith("vyx:keystone_") or (_iid in BOSS_TROPHY_ITEMS and _iid.endswith("_trophy")):
                    reward_violations.append(f"{_iid} must never be a plain guide reward: {_title}")
                elif _iid.startswith(("vyx:emblem_", "vyx:paragon_")) and not _is_main:
                    reward_violations.append(f"{_iid} belongs only on its own path page: {_title}")
                elif _iid.startswith("vyx:crest_") and _apex_cap_slug != _iid.removeprefix("vyx:crest_"):
                    reward_violations.append(f"{_iid} belongs only on its own Apex capstone: {_title}")
                elif _rt >= 4 and not _last and not _apex_cap_slug and not (_is_main and _iid.startswith(("vyx:emblem_", "vyx:paragon_"))):
                    # Guide quests carry no tier field, so quest XP is the tier proxy:
                    # endgame rewards belong only on high XP quests.
                    if _xp < (250 if _rt == 5 else 150):
                        reward_violations.append(f"{_iid} (tier {_rt}) rewards a low XP guide quest ({_xp} xp): {_title}")
assert not reward_violations, (
    f"{len(reward_violations)} rewards are worth more than their quest tier:\n"
    + "\n".join(reward_violations[:60])
    + (f"\n... +{len(reward_violations) - 60} more" if len(reward_violations) > 60 else "")
)

# Same titles across pages are intentional (a boss appears on the Hunt Board and its mod
# page). Duplicates inside one page are copy-paste errors and fail here.
_dup_text = []
for _c in chapters:
    _seen_titles = {}
    _seen_paras = {}
    for _q in _c["quests"]:
        _t = lang[f"quest.{_q['id']}.title"].strip().lower()
        if _t in _seen_titles:
            _dup_text.append(f"duplicate title '{_t}' in {_c['filename']}")
        _seen_titles[_t] = _q["id"]
        for _para in lang[f"quest.{_q['id']}.quest_desc"]:
            _seen_paras.setdefault(_para, []).append(_q["id"])
    # On single-cluster chapters, a paragraph used twice is a copy-paste error.
    # On multi-cluster chapters (Main Paths / Atlases), per-cluster uniqueness already ran above;
    # across distinct Apex clusters, standard "Path Harmony:" template footers may legitimately match.
    for _para, _owners in _seen_paras.items():
        if len(set(_owners)) == 2:
            if _c["filename"] in chapter_clusters and _para.startswith("Path Harmony:"):
                continue
            _dup_text.append(f"duplicate desc paragraph in {_c['filename']}: {_para[:60]}...")
assert not _dup_text, "Duplicate quest text:\n" + "\n".join(_dup_text[:60])

for _tiers, _story_flag in ((g["STORY_TIERS"], True), (g["OPTIONAL_TIERS"], False)):
    _prev_xp = 0
    for _tier, _row in enumerate(_tiers, 1):
        for _key in _row:
            _qid = hunt_id(_key)
            _sub = lang[f"quest.{_qid}.quest_subtitle"]
            assert f"• T{_tier} •" in _sub, f"Hunt {_key} subtitle tier mismatch: {_sub}"
            _xp = [r["xp"] for r in by_id[_qid]["rewards"] if r["type"] == "xp"][0]
            assert _xp >= _prev_xp, f"Hunt {_key} xp {_xp} is below previous tier xp {_prev_xp}"
        _prev_xp = max([r["xp"] for _key in _row for r in by_id[hunt_id(_key)]["rewards"] if r["type"] == "xp"])
assert reachable() == set(by_id), "Quest unreachable even with minimum-dependency rules!"

for _tree in g["ALL_TREES"]:
    for _hop in _tree.get("links", []):
        _tgt = _hop["to"]
        assert _tgt in tree_by_slug or _tgt in g["BRANCHES"] or _tgt.removeprefix("hybrid_") in HYBRIDS, (
            f"Broken link target '{_tgt}' on page {_tree['slug']}"
        )

rendered = g["render"]()
for snbt_file in (g["BOOK"] / "lang/en_us.snbt", g["BOOK"] / "chapter_groups.snbt"):
    raw = rendered[snbt_file] if ARGS.check_only else snbt_file.read_text(encoding="utf-8")
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', raw):
        val = json.loads(m.group(0))
        assert not re.search(r"(?<!\\)&", val), f"Unescaped '&' in {snbt_file}: {val!r}"
        assert "{" not in val, f"Unescaped '{{' in {snbt_file}: {val!r}"

if not ARGS.check_only:
    assert set((g["BOOK"] / "chapters").rglob("*.snbt")) == {g["BOOK"] / "chapters" / (c["filename"] + ".snbt") for c in chapters}
    for file, text in rendered.items():
        assert file.read_bytes() == text.encode("utf-8"), f"Stale {file}, run generate-quests.py"

mode_tag = " [check-only]" if ARGS.check_only else ""
partial_tag = f" [partial: {len(g['APEX_TREES'])}/{len(HYBRIDS)} Apexes authored]" if ARGS.allow_partial else ""
print(
    f"{len(quests)} reachable quests across {len(chapters)} tabs ({len(chapter_groups)} chapter groups), "
    f"{len(ids)} unique IDs, {len(SPECIAL)} Specializations, {len(HYBRIDS)} Triple Apex Specializations "
    f"(30 Pure Masters inline + 80 Cross-Path Hybrids across 8 Atlases, exact 11/Spec, 0 dup triples), "
    f"{len(story)} Story Bosses and {len(optional)} optional hunts.{mode_tag}{partial_tag} All checks passed!"
)
