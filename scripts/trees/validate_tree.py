#!/usr/bin/env python3
"""Validate one or more scripts/trees/tree_*.py modules against catalog_262.json."""
import json
import math
import runpy
import sys
from itertools import combinations
from pathlib import Path

CATALOG_PATH = Path("/tmp/vyx-book-tools/live_catalog.json")
if not CATALOG_PATH.exists():
    CATALOG_PATH = Path("/tmp/vyx-book-tools/catalog_262.json")
CATALOG = set(json.load(open(CATALOG_PATH)))
VALID_GROUPS = {"rpg", "engineering", "magic", "realms", "endgame"}
VALID_SHAPES = {"circle", "hexagon", "square", "diamond", "gear", "pentagon", "octagon", "rsquare"}


def check_item_spec(spec: str, ctx: str, errors: list[str]):
    for part in spec.split():
        iid, _, cnt = part.partition("*")
        if ":" not in iid:
            iid = "minecraft:" + iid
        if iid not in CATALOG:
            errors.append(f"{ctx}: item '{iid}' not in catalog_262.json")
        if cnt:
            try:
                n = int(cnt)
                if not (1 <= n <= 64):
                    errors.append(f"{ctx}: count {n} out of 1..64 in '{part}'")
            except ValueError:
                errors.append(f"{ctx}: invalid count in '{part}'")


def validate_module(path: Path) -> tuple[int, int, list[str]]:
    errors = []
    mod = runpy.run_path(str(path))
    trees = mod.get("TREES")
    if not isinstance(trees, list) or not trees:
        return 0, 0, [f"{path}: missing non-empty TREES list"]

    total_q = 0
    seen_slugs = set()
    for t in trees:
        slug = t.get("slug", "")
        if not slug or slug in seen_slugs:
            errors.append(f"{path}: invalid/duplicate slug '{slug}'")
        seen_slugs.add(slug)
        if t.get("group") not in VALID_GROUPS:
            errors.append(f"{slug}: invalid group '{t.get('group')}'")
        icon = t.get("icon", "")
        if icon not in CATALOG:
            errors.append(f"{slug}: chapter icon '{icon}' not in catalog_262.json")
        qs = t.get("quests", [])
        if len(qs) < 15:
            errors.append(f"{slug}: only {len(qs)} quests (expected rich branching tree >= 15)")
        by_id = {}
        coords = [("welcome_link", -3.0, 0.0)]
        for q in qs:
            qid = q.get("id", "")
            if not qid or qid in by_id:
                errors.append(f"{slug}: invalid/duplicate quest id '{qid}'")
            by_id[qid] = q
            if not q.get("title") or not q.get("subtitle"):
                errors.append(f"{slug}/{qid}: missing title or subtitle")
            desc = q.get("desc", [])
            if not isinstance(desc, list) or len(desc) < 2 or any(not isinstance(s, str) or len(s) < 20 for s in desc):
                errors.append(f"{slug}/{qid}: desc must be list of >=2 detailed strings")
            if q.get("shape", "circle") not in VALID_SHAPES:
                errors.append(f"{slug}/{qid}: invalid shape '{q.get('shape')}'")
            xp = q.get("xp", 0)
            if not (10 <= xp <= 600):
                errors.append(f"{slug}/{qid}: xp {xp} out of 10..600")
            check_item_spec(q.get("item", ""), f"{slug}/{qid}.item", errors)
            if q.get("icon"):
                check_item_spec(q["icon"], f"{slug}/{qid}.icon", errors)
            check_item_spec(q.get("reward", ""), f"{slug}/{qid}.reward", errors)
            coords.append((qid, float(q["x"]), float(q["y"])))
        # Check dependencies & acyclicity
        for qid, q in by_id.items():
            for d in q.get("deps", []):
                if d not in by_id:
                    errors.append(f"{slug}/{qid}: unknown dep '{d}'")
        done = set()
        while True:
            before = len(done)
            for qid, q in by_id.items():
                if qid not in done and all(d in done for d in q.get("deps", [])):
                    done.add(qid)
            if len(done) == before:
                break
        if len(done) != len(by_id):
            errors.append(f"{slug}: dependency cycle involving {sorted(set(by_id) - done)}")
        # Check spatial spacing >= 1.95
        for (a, ax, ay), (b, bx, by) in combinations(coords, 2):
            if math.dist((ax, ay), (bx, by)) < 1.95:
                errors.append(f"{slug}: overlap between {a}({ax},{ay}) and {b}({bx},{by})")
        total_q += len(qs)
    return len(trees), total_q, errors


if __name__ == "__main__":
    paths = [Path(p) for p in sys.argv[1:]]
    if not paths:
        paths = sorted(Path(__file__).parent.glob("tree_*.py"))
    all_err = []
    tot_t = tot_q = 0
    for p in paths:
        nt, nq, errs = validate_module(p)
        tot_t += nt
        tot_q += nq
        all_err.extend(errs)
        print(f"{p.name:36s}: {nt} trees, {nq:3d} quests | {len(errs)} errors")
    for e in all_err[:40]:
        print("  ERROR:", e)
    if len(all_err) > 40:
        print(f"  ... +{len(all_err)-40} more errors")
    print(f"TOTAL: {tot_t} trees, {tot_q} quests, {len(all_err)} errors")
    sys.exit(1 if all_err else 0)
