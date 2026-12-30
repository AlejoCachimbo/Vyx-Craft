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
    for link in c["quest_links"]:
        ids.append(link["id"])
        assert link["linked_quest"] in by_id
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


victory = campaign("victory")
master = campaign("master_hunter")
contracts = set(by_id[master]["dependencies"])
assert len(contracts) == 36
assert contracts == {q["id"] for q in board["quests"][1:-1]}
assert {by_id[q]["tasks"][0]["entity"] for q in contracts
        if by_id[q]["tasks"][0]["type"] == "kill"} == {"minecraft:warden", "minecraft:ender_dragon"}
assert "min_required_dependencies" not in by_id[victory]
assert set(by_id[victory]["dependencies"]) == {master, campaign("t5_chaos")}
skip_guides = {q["id"] for c in guides for q in c["quests"]}
skip_story = {q["id"] for q in chapter["quests"]} - {home, victory}
# Victory requires BOTH all 36 bosses (master_hunter) AND the Chaos Guardian (t5_chaos).
assert victory not in reachable(skip_story | skip_guides)
assert victory not in reachable({campaign("t5_chaos")})
assert victory not in reachable({master})
for missing in contracts:
    assert victory not in reachable({missing})

# No specific first realm, End eye, or playstyle should be mandatory for the finale.
for pair in combinations(["t1_tf_dim", "t2_nether", "t2_aether"], 2):
    for realm in ("t4_end", "t4_otherside"):
        for final in ("t5_mars", "t5_draconic"):
            assert victory in reachable(skip_guides | {campaign(k) for k in (*pair, realm, final)})
assert not any(t.get("item", {}).get("id", "").startswith("endrem:") for q in quests for t in q["tasks"])

sys.path.insert(0, str(Path(__file__).parent))
from paths.registry import MAIN_PATHS, SPECIAL, KEYSTONES, HYBRIDS
pages = {t["slug"]: t for t in g["ALL_TREES"]}
assert len(MAIN_PATHS) == 5 and len(SPECIAL) >= 25
for slug in MAIN_PATHS:
    assert {h["to"] for h in pages["main_" + slug]["links"]} >= {"path_" + s[0] for s in MAIN_PATHS[slug][2]}, slug
for slug, (main, *_) in SPECIAL.items():
    page = pages["path_" + slug]
    assert page["group"] == "p_" + main and page.get("links"), slug
    assert any(f"vyx:emblem_{slug}" in q["reward"] for q in page["quests"]), f"{slug} never gives its emblem"
    mods = {i.split(":")[0] for q in page["quests"] if isinstance(q["item"], str) for i in q["item"].split() if ":" in i}
    assert len(mods - {"minecraft", "vyx"}) >= 5, f"{slug} only uses {mods}"
    assert any(h["to"].startswith("path_") for h in page["links"]), f"{slug} links to no allied path"
for slug, (_, a, b, *_) in HYBRIDS.items():
    page = pages["hybrid_" + slug]
    assert page["group"] == "hybrids" and {"path_" + a, "path_" + b} <= {h["to"] for h in page["links"]}, slug
    assert any(isinstance(q["item"], str) and f"vyx:crest_{slug}" in q["item"].split() for q in page["quests"]), slug
used = {i.split("*")[0] for t in g["ALL_TREES"] for q in t["quests"] if isinstance(q["item"], str) for i in q["item"].split()}
assert {"vyx:" + k for k in KEYSTONES} <= used, "Keystones without a quest: " + str({"vyx:" + k for k in KEYSTONES} - used)

for snbt_file in (g["BOOK"] / "lang/en_us.snbt", g["BOOK"] / "chapter_groups.snbt"):
    raw = snbt_file.read_text(encoding="utf-8")
    for m in re.finditer(r'"([^"\\]*(?:\\.[^"\\]*)*)"', raw):
        val = json.loads(m.group(0))
        assert not re.search(r"(?<!\\)&", val), f"Unescaped '&' in {snbt_file}: {val!r}"
        assert "{" not in val, f"Unescaped '{{' in {snbt_file}: {val!r}"

assert {p.stem for p in (g["BOOK"] / "chapters").glob("*.snbt")} == {c["filename"] for c in chapters}
for file, text in g["render"]().items():
    assert file.read_text(encoding="utf-8") == text, f"Stale {file}, run generate-quests.py"

print(
    f"{len(quests)} reachable quests across {len(chapters)} tabs ({len(chapter_groups)} chapter groups), "
    f"{len(ids)} unique IDs, {len(guides)} branching guide trees, {len(SPECIAL)} specialized paths and all {len(contracts)} hunt requirements passed!"
)
