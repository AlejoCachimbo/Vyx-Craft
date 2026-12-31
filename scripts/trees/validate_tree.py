#!/usr/bin/env python3
"""Validate one or more scripts/trees/tree_*.py modules against item & entity catalogs."""
import json
import math
import os
import re
import runpy
import sys
from itertools import combinations
from pathlib import Path

ITEM_CATALOG_PATH = Path(os.environ.get("VYX_ITEM_CATALOG", "/home/alejo/.cache/vyx-testserver/item_catalog.json"))
ENTITY_CATALOG_PATH = Path(os.environ.get("VYX_ENTITY_CATALOG", "/home/alejo/.cache/vyx-testserver/entity_catalog.json"))

def _require_catalog(path: Path, label: str) -> set:
    # A missing catalog must fail loudly: silently skipping id checks let bad ids ship.
    if not path.exists():
        sys.exit(f"ERROR: {label} catalog not found at {path}. "
                 f"Set VYX_ITEM_CATALOG/VYX_ENTITY_CATALOG or restore the live dump; refusing to validate blind.")
    return set(json.loads(path.read_text(encoding="utf-8")))


CATALOG = _require_catalog(ITEM_CATALOG_PATH, "Item")
ENTITY_CATALOG = _require_catalog(ENTITY_CATALOG_PATH, "Entity")

BIOME_CATALOG_PATH = Path(os.environ.get("VYX_BIOME_CATALOG", "/home/alejo/.cache/vyx-testserver/biome_catalog.json"))
BIOME_CATALOG = set(json.loads(BIOME_CATALOG_PATH.read_text(encoding="utf-8"))) if BIOME_CATALOG_PATH.exists() else None
if BIOME_CATALOG is None:
    print(f"WARNING: Biome catalog not found at {BIOME_CATALOG_PATH} — biome task ids are format-checked only.", file=sys.stderr)

VALID_GROUPS = {"core", "main", "p_engineer", "p_archmage", "p_occultist", "p_warrior", "p_voyager", "hybrids",
                "engineering", "transport", "magic", "dark", "rpg", "realms", "endgame",
                "apex_pure", "apex_magitech", "apex_war", "apex_occult", "apex_primal", "apex_horizons"}
LEGACY_PATH = ITEM_CATALOG_PATH.parent / "data/legacy_quests.tsv"
LEGACY = {l.split("\t")[0] for l in LEGACY_PATH.read_text(encoding="utf-8").splitlines()} if LEGACY_PATH.exists() else None
TREE_DIR = Path(__file__).resolve().parent
VALID_SHAPES = {"circle", "hexagon", "square", "diamond", "gear", "pentagon", "octagon", "rsquare"}


def check_item_spec(spec: str, ctx: str, errors: list[str]):
    for part in spec.split():
        iid, _, cnt = part.partition("*")
        if ":" not in iid:
            iid = "minecraft:" + iid
        if CATALOG is not None and iid not in CATALOG:
            errors.append(f"{ctx}: item '{iid}' not in {ITEM_CATALOG_PATH.name}")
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
        if CATALOG is not None and icon not in CATALOG:
            errors.append(f"{slug}: chapter icon '{icon}' not in {ITEM_CATALOG_PATH.name}")
        qs = t.get("quests", [])
        is_path = slug.startswith(("path_", "main_", "hybrid_"))
        if slug.startswith("hybrid_"):
            if not 4 <= len(t.get("crest", [])) <= 7:
                errors.append(f"{slug}: crest needs 4 to 7 ingredients")
            for i in t.get("crest", []):
                if not i.startswith("#"):
                    check_item_spec(i, f"{slug}.crest", errors)
        # Apex pages are 6 quests by design; two Engineer pages absorbed a retired path each.
        low, high = (6, 6) if slug.startswith("hybrid_") else (7, 30) if is_path else (15, 90)
        if not low <= len(qs) <= high:
            errors.append(f"{slug}: {len(qs)} quests (expected {low}..{high})")
        by_id = {}
        coords = [("welcome_link", -3.0, 0.0)]
        for hop in t.get("links", []):
            coords.append(("link_" + hop["to"], float(hop["x"]), float(hop["y"])))
        for q in qs:
            if q.get("legacy") and LEGACY is not None and q["legacy"] not in LEGACY:
                # Quest ids are hashed from this seed. Removing it from a published quest wipes players' progress on it.
                errors.append(f"{slug}: legacy seed '{q['legacy']}' is not in {LEGACY_PATH.name}; "
                              f"if the quest was published with it, add it there, do not delete it")
            qid = q.get("id", "")
            if not qid or qid in by_id:
                errors.append(f"{slug}: invalid/duplicate quest id '{qid}'")
            by_id[qid] = q
            if not q.get("title") or not q.get("subtitle"):
                errors.append(f"{slug}/{qid}: missing title or subtitle")
            desc = q.get("desc", [])
            if not isinstance(desc, list) or len(desc) < 2 or any(not isinstance(s, str) or len(s) < 20 for s in desc):
                errors.append(f"{slug}/{qid}: desc must be list of >=2 detailed strings")
            if "{" in "".join(map(str, [q.get("title"), q.get("subtitle"), *desc])):
                errors.append(f"{slug}/{qid}: '{{' is not allowed in quest text")
            if not q.get("reward"):
                errors.append(f"{slug}/{qid}: missing item reward")
            if q.get("shape", "circle") not in VALID_SHAPES:
                errors.append(f"{slug}/{qid}: invalid shape '{q.get('shape')}'")
            xp = q.get("xp", 0)
            if not (10 <= xp <= 600):
                errors.append(f"{slug}/{qid}: xp {xp} out of 10..600")
            task = q.get("item", "")
            if isinstance(task, dict):
                if task.get("type") == "kill":
                    ent = task.get("entity", "")
                    if ent not in ENTITY_CATALOG:
                        errors.append(f"{slug}/{qid}.entity: '{ent}' not in {ENTITY_CATALOG_PATH.name}")
                elif task.get("type") == "biome":
                    biome = task.get("biome", "")
                    if not re.fullmatch(r"#?[a-z0-9_.-]+:[a-z0-9_./-]+", biome or ""):
                        errors.append(f"{slug}/{qid}.biome: invalid biome id '{biome}'")
                    elif BIOME_CATALOG is not None and not biome.startswith("#") and biome not in BIOME_CATALOG:
                        errors.append(f"{slug}/{qid}.biome: '{biome}' not in {BIOME_CATALOG_PATH.name}")
                elif task.get("type") == "dimension":
                    dim = task.get("dimension", "")
                    if not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", dim or ""):
                        errors.append(f"{slug}/{qid}.dimension: invalid dimension id '{dim}'")
                elif task.get("type") != "checkmark":
                    errors.append(f"{slug}/{qid}.item: unsupported dict task {task}")
                if not q.get("icon"):
                    errors.append(f"{slug}/{qid}: dict task requires explicit icon")
            else:
                check_item_spec(task, f"{slug}/{qid}.item", errors)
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
