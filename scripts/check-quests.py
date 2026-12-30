#!/usr/bin/env python3
"""Offline consistency checks for the shared FTB questbook and its generated recipes."""
from itertools import combinations
from math import dist
from pathlib import Path
import json
import os
import re
import runpy
import sys

ITEM_CATALOG_PATH = Path(os.environ.get("VYX_ITEM_CATALOG", "/home/alejo/.cache/vyx-testserver/item_catalog.json"))
ENTITY_CATALOG_PATH = Path(os.environ.get("VYX_ENTITY_CATALOG", "/home/alejo/.cache/vyx-testserver/entity_catalog.json"))

if ITEM_CATALOG_PATH.exists():
    ITEM_CATALOG = set(json.loads(ITEM_CATALOG_PATH.read_text(encoding="utf-8")))
else:
    ITEM_CATALOG = None
    print(f"WARNING: Item catalog not found at {ITEM_CATALOG_PATH} — item ID checks are SKIPPED!", file=sys.stderr)

if ENTITY_CATALOG_PATH.exists():
    ENTITY_CATALOG = set(json.loads(ENTITY_CATALOG_PATH.read_text(encoding="utf-8")))
else:
    ENTITY_CATALOG = None
    print(f"WARNING: Entity catalog not found at {ENTITY_CATALOG_PATH} — entity ID checks are SKIPPED!", file=sys.stderr)

g = runpy.run_path(str(Path(__file__).with_name("generate-quests.py")))
from paths.registry import MAIN_PATHS, SPECIAL, KEYSTONES, HYBRIDS

chapters, lang, chapter_groups = g["build"]()
chapter, board, *guides = chapters
quests = [q for c in chapters for q in c["quests"]]
ids = [c["id"] for c in chapters] + [cg["id"] for cg in chapter_groups]
by_id = {q["id"]: q for q in quests}
home = chapter["autofocus_id"]
assert [q["id"] for q in quests if not q.get("dependencies")] == [home]
group_id_set = {cg["id"] for cg in chapter_groups}

for q in quests:
    key = "quest." + q["id"]
    assert all(lang[key + "." + part] for part in ("title", "quest_subtitle", "quest_desc"))
    ids.extend(e["id"] for e in [q, *q["tasks"], *q["rewards"]])
    assert q["tasks"] and {r["type"] for r in q["rewards"]} == {"item", "xp"}
    if ITEM_CATALOG is not None:
        assert q["icon"]["id"] in ITEM_CATALOG, f"Unknown quest icon {q['icon']['id']} in {lang[key + '.title']}"
    for t in q["tasks"]:
        if t["type"] == "item" and ITEM_CATALOG is not None:
            assert t["item"]["id"] in ITEM_CATALOG, f"Unknown task item {t['item']['id']} in {lang[key + '.title']}"
        elif t["type"] == "kill" and ENTITY_CATALOG is not None:
            assert t["entity"] in ENTITY_CATALOG, f"Unknown kill entity {t['entity']} in {lang[key + '.title']}"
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

for i, c in enumerate(chapters):
    assert c["order_index"] == i and lang[f"chapter.{c['id']}.title"]
    assert c["group"] in group_id_set
    assert c["autofocus_id"] in {q["id"] for q in c["quests"]}
    if ITEM_CATALOG is not None:
        assert c["icon"]["id"] in ITEM_CATALOG, f"Unknown chapter icon {c['icon']['id']} in {c['filename']}"
    chap_qids = {q["id"] for q in c["quests"]}
    seen_link_targets = set()
    for link in c["quest_links"]:
        ids.append(link["id"])
        assert link["linked_quest"] in by_id
        assert link["linked_quest"] not in chap_qids, f"Same-chapter quest_link in {c['filename']}: {link['linked_quest']}"
        assert link["linked_quest"] not in seen_link_targets, f"Duplicate quest_link target in {c['filename']}: {link['linked_quest']}"
        seen_link_targets.add(link["linked_quest"])
    for a, b in combinations(c["quests"] + c["quest_links"], 2):
        assert dist((a["x"], a["y"]), (b["x"], b["y"])) >= (a["size"] + b["size"]) / 2 + 0.2, (
            f"Overlap in {c['filename']}: {a} vs {b}"
        )

assert len(ids) == len(set(ids)), "Duplicate FTB Quest IDs detected!"

for c in guides:
    chap_ids = {q["id"] for q in c["quests"]}
    for q in c["quests"]:
        deps = q.get("dependencies", [])
        assert len(deps) >= 1 and set(deps) <= (chap_ids | {home}), f"Invalid guide deps in {c['filename']}"
        assert len(lang[f"quest.{q['id']}.quest_desc"]) >= 2
        assert q["tasks"][0]["type"] in ("item", "checkmark", "kill", "dimension")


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
assert {by_id[q]["tasks"][0]["entity"] for q in contracts if by_id[q]["tasks"][0]["type"] == "kill"} == {
    "minecraft:warden", "minecraft:ender_dragon", "goety:vizier", "goety:apostle", "goety:ender_keeper",
    "divinerpg:ancient_entity", "divinerpg:twilight_demon", "divinerpg:lady_luna",
}
for key in contracts:
    assert by_id[key]["dependencies"] == [hunt_id("intro")]
    task, = by_id[key]["tasks"]
    if task["type"] == "kill":
        assert task["value"] == 1
        mod = task["entity"].split(":")[0]
        if mod in {"goety", "divinerpg"}:
            guide = next(c for c in guides if c["filename"] == "guide_" + mod)
            assert any(q["icon"] == by_id[key]["icon"] and q["tasks"][0].get("entity") == task["entity"]
                       for q in guide["quests"]), task
    assert len(lang[f"quest.{key}.quest_desc"]) == 2
    done = reachable({key})
    assert master not in done
    assert (victory in done) == (key in optional)
for key in (chaos, champion):
    assert victory not in reachable({key})
skip_guides = {q["id"] for c in guides for q in c["quests"]}
# Even the narrowest valid campaign route works without any optional hunt or guide.
for pair in combinations(["t1_tf_dim", "t2_nether", "t2_aether"], 2):
    for realm in ("t4_end", "t4_otherside"):
        for final in ("t5_mars", "t5_draconic"):
            assert victory in reachable(skip_guides | optional | {master} | {campaign(k) for k in (*pair, realm, final)})
assert not any(t.get("item", {}).get("id", "").startswith("endrem:") for q in quests for t in q["tasks"])


def check_layout(page):
    """Check that visible dependency lines connect every quest and never cross a node or another line."""
    nodes = {q["id"]: q for q in page["quests"]}
    edges = [(nodes[d], q) for q in nodes.values() if not q.get("hide_dependency_lines")
             for d in q["dependencies"] if d in nodes]
    connected = {page["autofocus_id"]}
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


def guide_id(slug, q):
    seed = q.get("legacy", f"guide_{slug}:{q['id']}")
    return g["uid"]("quest:" + seed)


pages = {c["filename"].removeprefix("guide_"): c for c in guides}
groups = {cg["title"]: cg["id"] for cg in chapter_groups}
assert len(MAIN_PATHS) == 5 and len(SPECIAL) == 30 and len(HYBRIDS) == 24
assert {t for t in pages if t.startswith("main_")} == {"main_" + m for m in MAIN_PATHS}
assert not set(pages).intersection(g["BRANCHES"])
assert not any(k.startswith("p_") for k, _ in g["CHAPTER_GROUPS"])
assert {s for s, c in pages.items() if c["group"] == groups["Advanced Specializations"]} == {
    "hybrid_" + h for h in HYBRIDS}
entries = {s: c["autofocus_id"] for s, c in pages.items()}
entries.update({s: guide_id(s, t["quests"][0]) for s, t in g["BRANCHES"].items()})
for tree in g["PATH_TREES"]:
    if "branches" not in tree:
        continue
    slug = tree["slug"]
    page = pages[slug]
    assert page["group"] == groups["The Five Paths"]
    check_layout(page)
    trunk = {q["id"]: guide_id(slug, q) for q in tree["quests"]}
    expected_ids = set(trunk.values())
    expected_specs = {s for s, data in SPECIAL.items() if "main_" + data[0] == slug}
    assert len(expected_specs) == len(tree["branches"]) == 6
    assert {s for s, *_ in tree["branches"]} == expected_specs
    zones = {-1: [], 1: []}
    for spec, anchor, dx, dy in tree["branches"]:
        name = "path_" + spec
        fragment = g["BRANCHES"][name]
        branch = [by_id[guide_id(name, q)] for q in fragment["quests"]]
        expected_ids.update(q["id"] for q in branch)
        assert branch[0]["dependencies"] == [trunk[anchor]] and not branch[0].get("hide_dependency_lines")
        assert any(r.get("item", {}).get("id") == f"vyx:emblem_{spec}" for q in branch for r in q["rewards"])
        mods = {task["item"]["id"].split(":")[0] for q in branch for task in q["tasks"] if task["type"] == "item"}
        assert len(mods - {"minecraft", "vyx"}) >= 5, f"{spec} only uses {mods}"
        for src, q in zip(fragment["quests"], branch):
            assert (q["x"], q["y"]) == (src["x"] + dx, src["y"] + dy)
        combos = {"hybrid_" + h for h, data in HYBRIDS.items() if spec in data[1:3]}
        assert combos
        links = [link for link in page["quest_links"] if link["linked_quest"] in {entries[h] for h in combos}]
        assert {link["linked_quest"] for link in links} == {entries[h] for h in combos}
        assert len(links) == len(combos) and all(link["shape"] == "hexagon" for link in links)
        assert all(link["x"] > max(q["x"] for q in branch) and abs(link["y"] - dy) <= 3 for link in links)
        frag_link_ids = {
            g["uid"](f"link:guide_{name}:" + (f"guide_{l['to']}/{g['BRANCHES'][l['to']]['quests'][0]['id']}" if l["to"] in g["BRANCHES"] else f"guide_{l['to']}/{pages[l['to']]['quests'][0]['id'] if l['to'] in pages else ''}"))
            for l in fragment["links"]
        }
        emitted_links = [link for link in page["quest_links"] if link["id"] in frag_link_ids]
        zone = branch + links + emitted_links
        sign = 1 if dy > 0 else -1
        assert min(sign * n["y"] for n in zone) >= max(sign * by_id[k]["y"] for k in trunk.values()) + 4
        zones[sign].append((min(n["x"] for n in zone), max(n["x"] for n in zone), by_id[trunk[anchor]]["x"]))
    assert expected_ids == {q["id"] for q in page["quests"]}
    for row in zones.values():
        assert len(row) == 3
        row.sort()
        for left, right in zip(row, row[1:]):
            assert right[0] - left[1] >= 4 and left[2] <= right[2], (slug, row)

extra_links = g["cross_links"]()
for tree in g["ALL_TREES"]:
    page = pages[tree["slug"]]
    links = {(l["x"], l["y"]): l["linked_quest"] for l in page["quest_links"]}
    for hop in tree.get("links", []) + extra_links[tree["slug"]]:
        assert links[hop["x"], hop["y"]] == entries[hop["to"]], (tree["slug"], hop)
    if ITEM_CATALOG is not None:
        assert set(tree.get("crest", [])) <= ITEM_CATALOG, tree["slug"]
for slug, (_, a, b, *_) in HYBRIDS.items():
    page = pages["hybrid_" + slug]
    assert SPECIAL[a][0] != SPECIAL[b][0]
    assert {entries["path_" + a], entries["path_" + b]} <= targets(page), slug
    assert by_id[page["autofocus_id"]]["icon"]["id"] == f"vyx:crest_{slug}"
    assert any(t.get("item", {}).get("id") == f"vyx:crest_{slug}" for q in page["quests"] for t in q["tasks"]), slug
used = {i.split("*")[0] for t in g["ALL_TREES"] for q in t["quests"] if isinstance(q["item"], str) for i in q["item"].split()}
assert {"vyx:" + k for k in KEYSTONES} <= used, "Keystones without a quest: " + str({"vyx:" + k for k in KEYSTONES} - used)

if ITEM_CATALOG is not None:
    for _, _, _, title, output, _, inputs, _ in g["PROJECTS"]:
        items = {i for i in inputs.split() if not i.startswith("#")} | {output}
        assert items <= ITEM_CATALOG, (title, items - ITEM_CATALOG)

for snbt_file in (g["BOOK"] / "lang/en_us.snbt", g["BOOK"] / "chapter_groups.snbt"):
    raw = snbt_file.read_text(encoding="utf-8")
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', raw):
        val = json.loads(m.group(0))
        assert not re.search(r"(?<!\\)&", val), f"Unescaped '&' in {snbt_file}: {val!r}"
        assert "{" not in val, f"Unescaped '{{' in {snbt_file}: {val!r}"

assert set((g["BOOK"] / "chapters").rglob("*.snbt")) == {g["BOOK"] / "chapters" / (c["filename"] + ".snbt") for c in chapters}
for file, text in g["render"]().items():
    assert file.read_bytes() == text.encode("utf-8"), f"Stale {file}, run generate-quests.py"

print(
    f"{len(quests)} reachable quests across {len(chapters)} tabs ({len(chapter_groups)} chapter groups), "
    f"{len(ids)} unique IDs, {len(SPECIAL)} Specializations, {len(HYBRIDS)} Advanced Specializations, "
    f"{len(story)} Story Bosses and {len(optional)} optional hunts. All checks passed!"
)
