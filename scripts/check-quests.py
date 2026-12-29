#!/usr/bin/env python3
"""Offline consistency checks for the shared FTB questbook and its generated recipes."""
from itertools import combinations
from math import dist
from pathlib import Path
import runpy

g = runpy.run_path(str(Path(__file__).with_name("generate-quests.py")))
chapters, lang = g["build"]()
chapter, board, *guides = chapters
quests = [q for c in chapters for q in c["quests"]]
ids = [c["id"] for c in chapters]
by_id = {q["id"]: q for q in quests}
home = chapter["autofocus_id"]
assert [q["id"] for q in quests if not q.get("dependencies")] == [home]
for q in quests:
    key = "quest." + q["id"]
    assert all(lang[key + "." + part] for part in ("title", "quest_subtitle", "quest_desc"))
    ids.extend(e["id"] for e in [q, *q["tasks"], *q["rewards"]])
    assert q["tasks"] and {r["type"] for r in q["rewards"]} == {"item", "xp"}
    for r in q["rewards"]:
        if r["type"] == "item":
            assert 1 <= r["count"] <= 64
            assert r["item"]["id"].split(":")[0] in {
                "minecraft", "farmersdelight", "ars_nouveau", "create", "silentgear", "occultism"
            }
        else:
            assert 0 < r["xp"] <= 1000
    deps = q.get("dependencies", [])
    assert set(deps) <= by_id.keys()
    if "min_required_dependencies" in q:
        assert 0 < q["min_required_dependencies"] <= len(deps)
for i, c in enumerate(chapters):
    assert c["order_index"] == i and lang[f"chapter.{c['id']}.title"]
    assert c["autofocus_id"] in {q["id"] for q in c["quests"]}
    for link in c["quest_links"]:
        ids.append(link["id"])
        assert link["linked_quest"] in by_id
    for a, b in combinations(c["quests"] + c["quest_links"], 2):
        assert dist((a["x"], a["y"]), (b["x"], b["y"])) >= (a["size"] + b["size"]) / 2 + .2
assert len(ids) == len(set(ids))
for c in guides:
    available = {home}
    for q in c["quests"]:
        assert len(q["dependencies"]) == 1 and q["dependencies"][0] in available
        assert len(lang[f"quest.{q['id']}.quest_desc"]) >= 2
        available.add(q["id"])
        assert q["tasks"][0]["type"] == "item"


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


assert reachable(strict=True) == set(by_id), "cycle"
def campaign(key):
    return g["uid"]("quest:00_main_campaign:" + key)


victory = campaign("victory")
master = campaign("master_hunter")
contracts = set(by_id[master]["dependencies"])
assert len(contracts) == 25
assert contracts == {q["id"] for q in board["quests"][1:-1]}
assert {by_id[q]["tasks"][0]["entity"] for q in contracts
        if by_id[q]["tasks"][0]["type"] == "kill"} == {"minecraft:warden", "minecraft:ender_dragon"}
assert by_id[victory]["min_required_dependencies"] == 1
assert set(by_id[victory]["dependencies"]) == {master, campaign("t5_chaos")}
skip_guides = {q["id"] for c in guides for q in c["quests"]}
skip_story = {q["id"] for q in chapter["quests"]} - {home, victory}
assert victory in reachable(skip_story | skip_guides)
for missing in contracts:
    assert victory not in reachable({missing, campaign("t5_chaos")})
assert victory not in reachable({master, campaign("t5_chaos")})

# No specific first realm, End eye, or playstyle should be mandatory for the finale.
hubs = {q["id"] for q in quests if q["shape"] == "gear"}
assert len(hubs) == 4
for pair in combinations(["t1_tf_dim", "t2_nether", "t2_aether"], 2):
    for realm in ("t4_end", "t4_otherside"):
        for final in ("t5_mars", "t5_draconic"):
            assert victory in reachable(hubs | contracts | skip_guides | {campaign(k) for k in (*pair, realm, final)})
assert not any(t.get("item", {}).get("id", "").startswith("endrem:") for q in quests for t in q["tasks"])
for _, path, _ in g["PATHS"].values():
    milestones = [next(q for q in quests if lang["quest." + q["id"] + ".quest_subtitle"] ==
                       f"{path} • {i}/5") for i in range(1, 6)]
    assert milestones[0]["dependencies"][0] in hubs
    for prev, q in zip(milestones, milestones[1:]):
        assert q["dependencies"] == [prev["id"]]
        assert q["rewards"][0]["xp"] > prev["rewards"][0]["xp"]
for a, b, _, _, item, count, _, _ in g["PROJECTS"]:
    q = by_id[campaign(f"joint_{a}_{b}")]
    assert len(q["dependencies"]) == 2 and "min_required_dependencies" not in q
    assert q["tasks"][0]["count"] == count and q["tasks"][0]["item"]["id"] == item
assert {p.stem for p in (g["BOOK"] / "chapters").glob("*.snbt")} == {c["filename"] for c in chapters}
for file, text in g["render"]().items():
    assert file.read_text(encoding="utf-8") == text, f"Stale {file}, run generate-quests.py"
print(f"{len(quests)} reachable quests, {len(ids)} unique IDs, {len(guides)} guides, 12 campaign routes and all 25 hunt requirements passed")
