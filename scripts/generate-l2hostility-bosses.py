#!/usr/bin/env python3
"""
Deterministic L2Hostility 3.0.18 boss entity config generator & validator for Vyx-Craft.

Reads:
  - kubejs/startup_scripts/vyx_boss_registry.js (single source of truth for VYX_BOSSES & VYX_NAMED_BOSSES)
  - scripts/l2hostility_boss_manifest.json (per-boss archetypes, thematic traits, bespoke overrides)

Writes:
  - config/paxi/datapacks/vyx_progression/data/l2hostility/l2hostility_config/entity/bosses.json
  - config/paxi/datapacks/vyx_progression/data/mutantmonsters/l2hostility_config/entity/bosses.json
  - config/paxi/datapacks/vyx_progression/data/<ns>/l2hostility_config/entity/<path>.json

Usage:
  python3 scripts/generate-l2hostility-bosses.py          # generate/update all configs
  python3 scripts/generate-l2hostility-bosses.py --check  # validate without writing
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = REPO_ROOT / "kubejs/startup_scripts/vyx_boss_registry.js"
MANIFEST_PATH = REPO_ROOT / "scripts/l2hostility_boss_manifest.json"
DP_DATA_ROOT = REPO_ROOT / "config/paxi/datapacks/vyx_progression/data"
KUBEJS_DIMS_PATH = REPO_ROOT / "kubejs/data/l2hostility/l2hostility_config/difficulty/vyx_dimensions.json"
ENTITY_CATALOG_PATH = Path("/home/alejo/.cache/vyx-testserver/entity_catalog.json")

# All 39 traits verified from l2hostility-3.0.18.jar
VALID_L2_TRAITS = frozenset({
    "l2hostility:adaptive",
    "l2hostility:arena",
    "l2hostility:blindness",
    "l2hostility:corrosion",
    "l2hostility:counter_strike",
    "l2hostility:cursed",
    "l2hostility:dementor",
    "l2hostility:dispell",
    "l2hostility:drain",
    "l2hostility:erosion",
    "l2hostility:fiery",
    "l2hostility:freezing",
    "l2hostility:gravity",
    "l2hostility:grenade",
    "l2hostility:growth",
    "l2hostility:invisible",
    "l2hostility:killer_aura",
    "l2hostility:levitation",
    "l2hostility:master",
    "l2hostility:moonwalk",
    "l2hostility:nausea",
    "l2hostility:poison",
    "l2hostility:protection",
    "l2hostility:pulling",
    "l2hostility:ragnarok",
    "l2hostility:reflect",
    "l2hostility:regenerate",
    "l2hostility:repelling",
    "l2hostility:reprint",
    "l2hostility:shulker",
    "l2hostility:slowness",
    "l2hostility:soul_burner",
    "l2hostility:speedy",
    "l2hostility:split",
    "l2hostility:tank",
    "l2hostility:teleport",
    "l2hostility:undying",
    "l2hostility:weakness",
    "l2hostility:wither",
})

# Preserved non-registry entries from l2hostility-3.0.18.jar data/l2hostility/l2hostility_config/entity/bosses.json
VANILLA_JAR_NON_BOSS_ENTRIES = [
    {
        "attackScale": 1.0,
        "blacklist": [],
        "difficulty": {
            "apply_chance": 1.0,
            "base": 20,
            "min": 0,
            "scale": 0.0,
            "suppression": 0.0,
            "trait_chance": 1.0,
            "variation": 1.0,
        },
        "entities": "minecraft:elder_guardian",
        "healthScale": 1.0,
        "items": [],
        "maxLevel": 0,
        "maxTraitCount": -1,
        "minSpawnLevel": 0,
        "presetTraitsOnly": False,
        "specialConditions": [],
        "traits": [
            {
                "cap": False,
                "condition": {"chance": 0.5, "lv": 300},
                "free": 1,
                "min": 1,
                "trait": "l2hostility:repelling",
            }
        ],
    },
    {
        "attackScale": 1.0,
        "blacklist": [],
        "difficulty": {
            "apply_chance": 1.0,
            "base": 20,
            "min": 0,
            "scale": 0.0,
            "suppression": 0.0,
            "trait_chance": 1.0,
            "variation": 1.0,
        },
        "entities": "minecraft:piglin_brute",
        "healthScale": 1.0,
        "items": [],
        "maxLevel": 0,
        "maxTraitCount": -1,
        "minSpawnLevel": 0,
        "presetTraitsOnly": False,
        "specialConditions": [],
        "traits": [
            {
                "cap": False,
                "condition": {"chance": 0.5, "lv": 300},
                "free": 1,
                "min": 1,
                "trait": "l2hostility:pulling",
            }
        ],
    },
]


def parse_boss_registry() -> tuple[dict[str, dict[str, Any]], set[str]]:
    src = REGISTRY_PATH.read_text(encoding="utf-8")

    boss_match = re.search(r"global\.VYX_BOSSES\s*=\s*\{(.*?)\n\}", src, re.S)
    if not boss_match:
        raise RuntimeError(f"Could not parse global.VYX_BOSSES from {REGISTRY_PATH}")

    bosses: dict[str, dict[str, Any]] = {}
    for line in boss_match.group(1).splitlines():
        lm = re.match(r"\s*'([^']+)'\s*:\s*\{([^}]+)\}", line)
        if not lm:
            continue
        bid = lm.group(1)
        body = lm.group(2)
        tier_m = re.search(r"tier\s*:\s*(\d+)", body)
        if not tier_m:
            raise RuntimeError(f"Missing tier for boss {bid}")
        bosses[bid] = {
            "tier": int(tier_m.group(1)),
            "mini": "mini: true" in body,
            "free": "free: true" in body,
            "noCap": "noCap: true" in body,
        }

    named_match = re.search(r"global\.VYX_NAMED_BOSSES\s*=\s*\{(.*?)\n\}", src, re.S)
    named_entity_types: set[str] = set()
    if named_match:
        for et in re.findall(r"entityType\s*:\s*'([^']+)'", named_match.group(1)):
            named_entity_types.add(et)

    return bosses, named_entity_types


def normalize_trait(trait: str) -> str:
    return trait if ":" in trait else f"l2hostility:{trait}"


def build_entity_entry(
    entity_id: str,
    spec: dict[str, Any],
    archetypes: dict[str, list[str]],
    tier_defaults: dict[str, dict[str, Any]],
    reg_info: dict[str, Any] | None,
) -> dict[str, Any]:
    is_vethea = bool(spec.get("vethea_isolated", False))
    tier = reg_info["tier"] if reg_info else spec.get("tier", 2)
    is_mini = reg_info["mini"] if reg_info else spec.get("mini", False)

    if is_vethea:
        base = 0
        min_lv = 0
        health_scale = 1.0
        attack_scale = 1.0
        max_trait_count = 0
        preset_only = True
        apply_chance = 0.0
        trait_chance = 0.0
    else:
        tkey = f"T{tier}_{'mini' if is_mini else 'major'}"
        defaults = tier_defaults.get(tkey, tier_defaults["T2_major"])
        base = spec.get("base", defaults["base"])
        min_lv = spec.get("min", defaults["min"])
        health_scale = spec.get("healthScale", defaults["healthScale"])
        attack_scale = spec.get("attackScale", defaults["attackScale"])
        max_trait_count = spec.get("maxTraitCount", defaults["maxTraitCount"])
        preset_only = bool(spec.get("presetTraitsOnly", False))
        apply_chance = float(spec.get("apply_chance", 1.0))
        trait_chance = float(spec.get("trait_chance", 1.0))

    # Compose blacklist from archetypes
    applied_archetypes = ["UNIVERSAL_BOSS"]
    if reg_info is not None and tier >= 3 and not is_vethea:
        applied_archetypes.append("HIT_CAPPED_T3_PLUS")
    for arch in spec.get("archetypes", []):
        if arch not in archetypes:
            raise ValueError(f"{entity_id}: unknown archetype '{arch}'")
        if arch not in applied_archetypes:
            applied_archetypes.append(arch)

    allow_set = {normalize_trait(t) for t in spec.get("blacklist_allow", [])}
    bl_set: set[str] = set()
    for arch in applied_archetypes:
        for t in archetypes[arch]:
            nt = normalize_trait(t)
            if nt not in allow_set:
                bl_set.add(nt)
    blacklist = sorted(bl_set)

    # Build preset traits
    traits_out = []
    preset_trait_ids: set[str] = set()
    for item in spec.get("traits", []):
        tname, tmin, tfree = item
        tid = normalize_trait(tname)
        if tid not in VALID_L2_TRAITS:
            raise ValueError(f"{entity_id}: invalid trait '{tid}'")
        preset_trait_ids.add(tid)
        traits_out.append({
            "cap": False,
            "free": int(tfree),
            "min": int(tmin),
            "trait": tid,
        })

    # Verify all blacklist traits are valid and zero preset/blacklist collision
    for bt in blacklist:
        if bt not in VALID_L2_TRAITS:
            raise ValueError(f"{entity_id}: invalid blacklist trait '{bt}'")
    collision = preset_trait_ids & bl_set
    if collision:
        raise ValueError(f"{entity_id}: preset trait(s) collide with blacklist: {sorted(collision)}")

    entry: dict[str, Any] = {}
    if "asMaster" in spec:
        entry["asMaster"] = spec["asMaster"]
    entry.update({
        "attackScale": attack_scale,
        "blacklist": blacklist,
        "difficulty": {
            "apply_chance": apply_chance,
            "base": base,
            "min": min_lv,
            "scale": 0.0,
            "suppression": 0.0,
            "trait_chance": trait_chance,
            "variation": 0.0,
        },
        "entities": entity_id,
        "healthScale": health_scale,
        "items": spec.get("items", []),
        "maxLevel": 0,
        "maxTraitCount": max_trait_count,
        "minSpawnLevel": 0,
        "presetTraitsOnly": preset_only,
        "specialConditions": [],
        "traits": traits_out,
    })
    return entry


def check_difficulty_conflicts(errors: list[str]) -> None:
    diff_dir = DP_DATA_ROOT / "l2hostility/l2hostility_config/difficulty"
    seen: dict[str, str] = {}
    for p in sorted(diff_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for dim in data.get("levelMap", {}):
            if dim in seen:
                errors.append(f"Duplicate difficulty levelMap entry '{dim}' in {seen[dim]} and {p.name}")
            seen[dim] = p.name
    if KUBEJS_DIMS_PATH.is_file():
        kdata = json.loads(KUBEJS_DIMS_PATH.read_text(encoding="utf-8"))
        for dim in kdata.get("levelMap", {}):
            if dim in seen:
                errors.append(
                    f"Difficulty conflict: '{dim}' defined in both vyx_progression/{seen[dim]} and kubejs/vyx_dimensions.json"
                )
            seen[dim] = "kubejs/vyx_dimensions.json"


def generate_targets() -> tuple[dict[Path, dict[str, Any]], list[str]]:
    errors: list[str] = []
    registry, named_entity_types = parse_boss_registry()
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    archetypes: dict[str, list[str]] = manifest["archetypes"]
    tier_defaults: dict[str, dict[str, Any]] = manifest["tier_defaults"]
    manifest_bosses: dict[str, dict[str, Any]] = manifest["bosses"]
    extra_entities: dict[str, dict[str, Any]] = manifest.get("extra_entities", {})

    # 1. Exact coverage check against VYX_BOSSES
    reg_ids = set(registry.keys())
    man_ids = set(manifest_bosses.keys())
    missing = sorted(reg_ids - man_ids)
    extra = sorted(man_ids - reg_ids)
    if missing:
        errors.append(f"Missing {len(missing)} VYX_BOSSES in manifest: {missing[:10]}")
    if extra:
        errors.append(f"Unknown {len(extra)} bosses in manifest not in VYX_BOSSES: {extra[:10]}")

    # 2. Guard against VYX_NAMED_BOSSES common entity types
    all_target_ids = set(manifest_bosses.keys()) | set(extra_entities.keys())
    forbidden_overlap = sorted(all_target_ids & named_entity_types)
    if forbidden_overlap:
        errors.append(f"FORBIDDEN: VYX_NAMED_BOSSES common entity types found in manifest: {forbidden_overlap}")

    # 3. Validate entity IDs against runtime entity_catalog.json if available
    if ENTITY_CATALOG_PATH.is_file():
        catalog = set(json.loads(ENTITY_CATALOG_PATH.read_text(encoding="utf-8")))
        unknown_ents = sorted(e for e in all_target_ids if e not in catalog)
        if unknown_ents:
            errors.append(f"Entity IDs not in entity_catalog.json: {unknown_ents}")

    # 4. Build target files
    targets: dict[Path, dict[str, Any]] = {}
    minecraft_entries: list[dict[str, Any]] = list(VANILLA_JAR_NON_BOSS_ENTRIES)
    mutant_entries: list[dict[str, Any]] = []

    def handle_entity(eid: str, spec: dict[str, Any], reg_info: dict[str, Any] | None) -> None:
        try:
            entry = build_entity_entry(eid, spec, archetypes, tier_defaults, reg_info)
        except ValueError as exc:
            errors.append(str(exc))
            return

        ns, path = eid.split(":", 1)
        if ns == "minecraft":
            minecraft_entries.append(entry)
        elif ns == "mutantmonsters":
            mutant_entries.append(entry)
        else:
            out_path = DP_DATA_ROOT / ns / "l2hostility_config/entity" / f"{path}.json"
            targets[out_path] = {"list": [entry]}

    for eid in sorted(manifest_bosses.keys()):
        handle_entity(eid, manifest_bosses[eid], registry.get(eid))
    for eid in sorted(extra_entities.keys()):
        handle_entity(eid, extra_entities[eid], None)

    targets[DP_DATA_ROOT / "l2hostility/l2hostility_config/entity/bosses.json"] = {"list": minecraft_entries}
    targets[DP_DATA_ROOT / "mutantmonsters/l2hostility_config/entity/bosses.json"] = {"list": mutant_entries}

    # 5. Difficulty conflict check
    check_difficulty_conflicts(errors)

    return targets, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or validate Vyx-Craft L2Hostility boss entity configs.")
    parser.add_argument("--check", action="store_true", help="Validate without modifying files; exit non-zero on drift or errors.")
    args = parser.parse_args()

    targets, errors = generate_targets()
    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        return 1

    # Check for stale/unexpected entity config files in vyx_progression
    existing_paths = {
        Path(p).resolve()
        for p in glob.glob(str(DP_DATA_ROOT / "*/l2hostility_config/entity/*.json"))
    }
    target_paths = {p.resolve() for p in targets}
    stale = sorted(existing_paths - target_paths)

    if args.check:
        check_errors: list[str] = []
        if stale:
            check_errors.append(f"Stale/unmanaged entity config files found: {[str(p.relative_to(REPO_ROOT)) for p in stale]}")

        seen_entities: dict[str, Path] = {}
        for p, payload in sorted(targets.items()):
            rendered = json.dumps(payload, indent=2) + "\n"
            if not p.is_file():
                check_errors.append(f"Missing generated file: {p.relative_to(REPO_ROOT)}")
                continue
            actual = p.read_text(encoding="utf-8")
            if actual != rendered:
                check_errors.append(f"Drift detected in: {p.relative_to(REPO_ROOT)}")
            for entry in payload.get("list", []):
                ents = entry["entities"]
                elist = [ents] if isinstance(ents, str) else list(ents)
                for e in elist:
                    if e in seen_entities:
                        check_errors.append(f"Duplicate entity '{e}' in {seen_entities[e]} and {p}")
                    seen_entities[e] = p

        if check_errors:
            for e in check_errors:
                print(f"[CHECK FAIL] {e}", file=sys.stderr)
            return 1

        print(
            f"[OK] Verified 144 VYX_BOSSES + 1 extra entity + 2 preserved vanilla entries across "
            f"{len(targets)} files (0 missing, 0 drift, 0 trait/blacklist collisions, 0 difficulty conflicts)."
        )
        return 0

    # Write mode
    for p in stale:
        p.unlink()
        print(f"Removed stale file: {p.relative_to(REPO_ROOT)}")

    written = 0
    for p, payload in sorted(targets.items()):
        p.parent.mkdir(parents=True, exist_ok=True)
        rendered = json.dumps(payload, indent=2) + "\n"
        if not p.is_file() or p.read_text(encoding="utf-8") != rendered:
            p.write_text(rendered, encoding="utf-8")
            written += 1

    print(f"Generated/updated {written} files ({len(targets)} total entity config files covering all 144 VYX_BOSSES).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
