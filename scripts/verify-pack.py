#!/usr/bin/env python3
"""Standard pre-release validation gate for Vyx-Craft.

Runs every offline pack integrity check in one deterministic command:
  1. Companion micro-mod parity (scripts/sync-companion-mods.py --check)
  2. Strict questbook consistency & disk sync (scripts/check-quests.py)
  3. L2Hostility 144-boss & dimension parity (scripts/generate-l2hostility-bosses.py --check)
  4. KubeJS syntax (node --check) + KubeJS 7.2 global assignment safety
  5. JSON & TOML parse checks across kubejs/ and config/
  6. LabPBR 1.3 normal/specular coverage across all vyx:* item textures
  7. Optional (--check-manifests): pack.toml <-> index.toml <-> client/server manifest parity
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tomllib

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_step(label: str, cmd: list[str]) -> str | None:
    print(f"==> [VERIFY] {label}...")
    r = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    if r.stdout.strip():
        for line in r.stdout.strip().splitlines()[-3:]:
            print(f"    {line}")
    if r.returncode != 0:
        detail = (r.stderr or r.stdout).strip()
        return f"{label} failed (exit {r.returncode}):\n{detail}"
    return None


def verify_kubejs_and_recipes() -> list[str]:
    print("==> [VERIFY] KubeJS syntax, 7.2 global safety & recipe collisions...")
    errors: list[str] = []
    js_files = sorted((REPO_ROOT / "kubejs").rglob("*.js"))
    for f in js_files:
        r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            errors.append(f"JS syntax error in {f.relative_to(REPO_ROOT)}: {r.stderr.strip()}")

    for folder in ("server_scripts", "client_scripts"):
        for f in sorted((REPO_ROOT / "kubejs" / folder).glob("*.js")):
            for lineno, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                stripped = line.strip()
                if stripped.startswith(("//", "*")):
                    continue
                if re.match(r"^global\.[A-Za-z0-9_]+\s*=", stripped):
                    errors.append(
                        f"KubeJS 7.2 forbidden top-level global assignment in "
                        f"{f.relative_to(REPO_ROOT)}:{lineno}: {stripped}"
                    )

    recipe_ids: Counter[str] = Counter()
    shapeless_bags: dict[tuple[str, ...], tuple[str, str]] = {}
    for f in sorted((REPO_ROOT / "kubejs/server_scripts").glob("*.js")):
        txt = f.read_text(encoding="utf-8")
        for m in re.finditer(r"\.id\(['\"]([^'\"]+)['\"]\)", txt):
            recipe_ids[m.group(1)] += 1
        for m in re.finditer(r"event\.shapeless\(\s*['\"]([^'\"]+)['\"]\s*,\s*(\[[^\]]+\])\s*\)", txt, re.S):
            out_item = m.group(1)
            items = re.findall(r"['\"]([^'\"]+)['\"]", m.group(2))
            if not items:
                continue
            bag = tuple(sorted(items))
            prev = shapeless_bags.get(bag)
            if prev and prev[1] != out_item:
                errors.append(
                    f"Shapeless input-bag collision: {prev[0]} ({prev[1]}) vs {f.name} ({out_item}) on {bag}"
                )
            shapeless_bags[bag] = (f.name, out_item)

    dup_ids = [rid for rid, cnt in recipe_ids.items() if cnt > 1]
    if dup_ids:
        errors.append(f"Duplicate KubeJS recipe IDs: {dup_ids[:10]}")

    if not errors:
        print(f"    OK: {len(js_files)} KubeJS scripts, {sum(recipe_ids.values())} recipe IDs, 0 collisions.")
    return errors


def verify_json_and_toml() -> list[str]:
    print("==> [VERIFY] JSON & TOML syntax across kubejs/ and config/...")
    errors: list[str] = []
    json_files = sorted(
        list((REPO_ROOT / "kubejs").rglob("*.json"))
        + list((REPO_ROOT / "config").rglob("*.json"))
        + list((REPO_ROOT / "scripts").glob("vyx-*/mod.json"))
    )
    for f in json_files:
        try:
            json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"JSON parse error in {f.relative_to(REPO_ROOT)}: {e}")

    toml_files = [
        REPO_ROOT / "pack.toml",
        REPO_ROOT / "index.toml",
        *sorted((REPO_ROOT / "mods").glob("*.pw.toml")),
        *sorted((REPO_ROOT / "resourcepacks").glob("*.pw.toml")),
        *sorted((REPO_ROOT / "shaderpacks").glob("*.pw.toml")),
    ]
    # Note: NightConfig TOMLs in config/ occasionally use comments/features outside strict TOML 1.0,
    # so validate pack-edited TOMLs explicitly.
    strict_config_tomls = [
        "config/DistantHorizons.toml",
        "config/eccentrictome-common.toml",
        "config/legendarytooltips.toml",
        "config/minecolonies-server.toml",
        "config/travelerstitles-neoforge-1_21.toml",
        "config/subtle_effects/environment.toml",
        "config/subtle_effects/blocks.toml",
        "config/subtle_effects/entities.toml",
    ]
    toml_files.extend(REPO_ROOT / rel for rel in strict_config_tomls if (REPO_ROOT / rel).exists())
    for f in toml_files:
        try:
            tomllib.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            errors.append(f"TOML parse error in {f.relative_to(REPO_ROOT)}: {e}")

    if not errors:
        print(f"    OK: {len(json_files)} JSON files and {len(toml_files)} TOML files parsed cleanly.")
    return errors


def verify_labpbr_and_assets() -> list[str]:
    print("==> [VERIFY] Vyx LabPBR item textures & CC ROM mirror...")
    errors: list[str] = []
    tex_dir = REPO_ROOT / "kubejs/assets/vyx/textures/item"
    base_pngs = sorted(p for p in tex_dir.glob("*.png") if not p.name.endswith(("_n.png", "_s.png")))
    missing_pbr = [
        p.name
        for p in base_pngs
        if not (tex_dir / f"{p.stem}_n.png").exists() or not (tex_dir / f"{p.stem}_s.png").exists()
    ]
    if missing_pbr:
        errors.append(f"Missing LabPBR _n/_s maps for {len(missing_pbr)} item(s): {missing_pbr[:10]}")

    cc_rom = REPO_ROOT / "kubejs/data/computercraft/lua/rom/programs/vyx_ops.lua"
    if not cc_rom.exists():
        errors.append("Missing CC: Tweaked ROM mirror at kubejs/data/computercraft/lua/rom/programs/vyx_ops.lua")

    if not errors:
        print(f"    OK: {len(base_pngs)} base item PNGs all have LabPBR _n/_s pairs; CC ROM present.")
    return errors


def verify_manifests() -> list[str]:
    print("==> [VERIFY] Packwiz index & client/server manifest consistency...")
    errors: list[str] = []
    pack = tomllib.loads((REPO_ROOT / "pack.toml").read_text(encoding="utf-8"))
    version = pack["version"]
    index_bytes = (REPO_ROOT / "index.toml").read_bytes()
    actual_index_sha = hashlib.sha256(index_bytes).hexdigest()
    expected_index_sha = pack.get("index", {}).get("hash", "").lower()
    if actual_index_sha != expected_index_sha:
        errors.append(
            f"pack.toml index hash mismatch ({expected_index_sha[:12]} vs {actual_index_sha[:12]}); run packwiz refresh"
        )

    client_path = REPO_ROOT / "prism/client-manifest.json"
    client_sha_path = REPO_ROOT / "prism/client-manifest.sha256"
    server_path = REPO_ROOT / "server/server-manifest.json"

    for p in (client_path, client_sha_path, server_path):
        if not p.exists():
            errors.append(f"Missing generated manifest: {p.relative_to(REPO_ROOT)}")

    if not errors:
        c_bytes = client_path.read_bytes()
        c_sha = hashlib.sha256(c_bytes).hexdigest()
        declared_c_sha = client_sha_path.read_text(encoding="utf-8").strip()
        if c_sha != declared_c_sha:
            errors.append(f"prism/client-manifest.sha256 mismatch ({declared_c_sha[:12]} vs {c_sha[:12]})")
        c_data = json.loads(c_bytes.decode("utf-8"))
        s_data = json.loads(server_path.read_text(encoding="utf-8"))
        if c_data.get("version") != version:
            errors.append(f"prism/client-manifest.json version {c_data.get('version')} != pack.toml {version}")
        if s_data.get("version") != version:
            errors.append(f"server/server-manifest.json version {s_data.get('version')} != pack.toml {version}")
        if not errors:
            print(
                f"    OK: v{version} manifests in sync "
                f"(client={len(c_data['files'])} files/{len(c_data['overrides'])} overrides, "
                f"server={len(s_data['mods'])} mods/{len(s_data['overrides'])} overrides)."
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-quests",
        action="store_true",
        help="Skip scripts/check-quests.py (useful if offline item/live catalogs are absent)",
    )
    parser.add_argument(
        "--skip-companion-mods",
        action="store_true",
        help="Skip checking companion micro-mod pw.toml sync",
    )
    parser.add_argument(
        "--rebuild-companion-mods",
        action="store_true",
        help="Rebuild companion micro-mods from source before verifying SHA-512 parity",
    )
    parser.add_argument(
        "--check-manifests",
        action="store_true",
        help="Also verify pack.toml, index.toml, prism/client-manifest.json, and server/server-manifest.json are synced",
    )
    args = parser.parse_args()

    errors: list[str] = []

    if not args.skip_companion_mods:
        cmd = [sys.executable, "scripts/sync-companion-mods.py", "--check"]
        if not args.rebuild_companion_mods:
            cmd.append("--no-build")
        err = run_step("Companion micro-mods parity", cmd)
        if err:
            errors.append(err)

    if not args.skip_quests:
        err = run_step("Questbook full parity check", [sys.executable, "scripts/check-quests.py"])
        if err:
            errors.append(err)

    err = run_step("L2Hostility 144-boss parity", [sys.executable, "scripts/generate-l2hostility-bosses.py", "--check"])
    if err:
        errors.append(err)

    errors.extend(verify_kubejs_and_recipes())
    errors.extend(verify_json_and_toml())
    errors.extend(verify_labpbr_and_assets())

    if args.check_manifests:
        errors.extend(verify_manifests())

    if errors:
        print("\nVERIFICATION FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("\n==> ALL VYX-CRAFT VERIFICATION CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
