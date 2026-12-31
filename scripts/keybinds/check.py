#!/usr/bin/env python3
"""Validator for Vyx-Craft default keybind layout (scripts/keybinds/layout.py).

Checks:
  1. Every key ID in LAYOUT exists in options.txt (no unknown/typo IDs), no duplicates.
  2. No vanilla keys (Rule 4) are modified by LAYOUT.
  3. Combat keys only use ALT modifier, never SHIFT or CONTROL (Rule 1).
  4. Left Alt has no disruptive in-world plain binds (Rule 2).
  5. Raw-key mods (Ars Nouveau, Cataclysm, Oritech, Aether, etc.) never get a modifier.
  6. No OS/vanilla reserved combos (Alt+F4, Alt+Tab, Alt+Enter, Alt+Space, F3, Numpad on important binds) (Rule 5).
  7. Zero unwhitelisted IN_GAME/UNIVERSAL conflicts across the full resulting keymap (Rule 3).
  8. All must-have actions are bound (not UNBOUND).
  9. Generated config/defaultoptions/keybindings.txt and migration.json match layout.py (no BOM, valid syntax).

Run:
  python3 scripts/keybinds/check.py [--options /path/to/options.txt]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from layout import (
    COMBAT_KEYS,
    DOCS_OUT,
    GUI_ONLY_IDS,
    GUI_ONLY_PREFIXES,
    KEYBINDINGS_OUT,
    LAYOUT,
    MIGRATION_OUT,
    OVERLAP_WHITELIST,
    RAW_KEY_PREFIXES,
    UNBOUND,
    VANILLA_KEYS,
)

DEFAULT_OPTIONS_TXT = Path(
    "/home/alejo/.cache/vyx-testserver/data/keys_all_options.txt"
)

MUST_HAVE_BOUND: frozenset[str] = frozenset({
    "keybinds.combat_roll.roll",
    "key.irons_spellbooks.spellbook_cast",
    "key.irons_spellbooks.spell_wheel",
    "key.irons_spellbooks.spell_quick_cast_1",
    "key.irons_spellbooks.spell_quick_cast_2",
    "key.irons_spellbooks.spell_quick_cast_3",
    "key.irons_spellbooks.spell_quick_cast_4",
    "key.irons_spellbooks.spell_quick_cast_5",
    "key.simplyswords.mainhand_ability",
    "key.simplyswords.offhand_ability",
    "key.ars_nouveau.next_slot",
    "key.ars_nouveau.previous_slot",
    "key.ars_nouveau.open_book",
    "justzoom.keybinds.keybind.zoom",
    "key.sophisticatedbackpacks.open_backpack",
    "key.sophisticatedbackpacks.tool_swap",
    "accessories.key.open_accessories_screen",
    "key.ftbquests.quests",
    "key.ftbteams.open_gui",
    "key.ftbchunks.claim_manager",
    "key.puffish_skills.open",
    "tombstone.message.knowledge_of_death",
    "gui.xaero_open_map",
    "gui.xaero_waypoints_key",
    "gui.xaero_minimap_settings",
    "gui.xaero_new_waypoint",
    "key.ae2.wireless_terminal",
    "iris.keybind.shaderPackSelection",
    "iris.keybind.toggleShaders",
    "key.relics.active_abilities_list",
    "key.draconicevolution.tool_config",
    "key.draconicevolution.toggle_flight",
    "key.draconicevolution.toggle_magnet",
    "artifacts.key.night_vision_goggles.toggle",
    "artifacts.key.universal_attractor.toggle",
    # New mods must-have binds
    "keys.vampirism.suck",
    "keys.vampirism.action",
    "keys.vampirism.action1",
    "keys.vampirism.action2",
    "keys.vampirism.action3",
    "keys.vampirism.select_skills",
    "keys.vampirism.vision",
    "keys.vampirism.minion_task",
    "keys.werewolves.leap",
    "keys.werewolves.bite",
    "key.goety.wand",
    "key.goety.focusCircle",
    "key.goety.bag",
    "key.goety.ceaseFire",
    "key.goety.lich.lichForm",
    "key.enderio.travel_staff",
    "key.enderio.toggle_magnet",
    "pneumaticcraft.armor.options",
    "pneumaticcraft.helmet.hack",
    "pneumaticcraft.helmet.debugging.drone",
    "pneumaticcraft.chestplate.launcher",
    "pneumaticcraft.boots.kick",
    "pneumaticcraft.boots.jet_boots",
    "key.immersiveengineering.magnetEquip",
    "key.immersiveengineering.railgunZoom",
    "key.createbigcannons.fire_controlled_cannon",
    "key.createbigcannons.pitch_mode",
    "key.hexerei.broomUp",
    "key.hexerei.broomDown",
    "key.hexerei.broomDismount",
    "key.hexerei.broomActivate",
    "create_mobile_packages.keyinfo.open_portable_stock_ticker",
    "simulated.keyinfo.rotate_mode",
    "key.aeroworks.joystick.free_camera",
    "key.tracks.open_tuning",
    "key.ad_astra.toggle_suit_flight",
    "key.mekanismcurios.protableqio",
    "key.mekanismcurios.portableteleporter",
    "key.mekanismcurios.quickteleport",
})

FORBIDDEN_COMBOS: frozenset[tuple[str, str]] = frozenset({
    ("key.keyboard.f4", "ALT"),
    ("key.keyboard.tab", "ALT"),
    ("key.keyboard.enter", "ALT"),
    ("key.keyboard.space", "ALT"),
    ("key.keyboard.f3", "NONE"),
    ("key.keyboard.f3", "ALT"),
    ("key.keyboard.f3", "SHIFT"),
    ("key.keyboard.f3", "CONTROL"),
})

ALLOWED_LEFT_ALT: frozenset[str] = frozenset({
    "key.irons_spellbooks.spell_bar_modifier",
    "create.keyinfo.alt_modifier",
    "key.l2mods.alt",
    "key.immersive_aircraft.free_look",
    "key.silentgear.displayItemConstruction",
    "keyinfo.copycats.fill_copycat",
})

VALID_MODIFIERS = {"NONE", "ALT", "SHIFT", "CONTROL"}
DO_KEY_RE = re.compile(r"^key_([^:]+):([^:]+)(?::(ALT|SHIFT|CONTROL))?$")


def is_gui_only(kid: str) -> bool:
    return kid in GUI_ONLY_IDS or any(kid.startswith(p) for p in GUI_ONLY_PREFIXES)


def is_raw_key(kid: str) -> bool:
    return any(kid.startswith(p) for p in RAW_KEY_PREFIXES)


# Create Jetpack, Create Hypertube, Create Tweaked Controllers and Create Encased are not in the pack.
NOT_IN_PACK = ("key.jetpack.", "key.hypertube.", "create_tweaked_controllers.", "createcasing.")


def load_options_keys(path: Path) -> dict[str, tuple[str, str]]:
    # The sample options file comes from an instance with extra mods. Their keys are not ours to lay out.
    keys: dict[str, tuple[str, str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("key_"):
            parts = line[4:].split(":")
            kid = parts[0]
            if kid.startswith(NOT_IN_PACK):
                continue
            kcode = parts[1] if len(parts) > 1 else UNBOUND
            kmod = parts[2] if len(parts) > 2 else "NONE"
            keys[kid] = (kcode, kmod)
    return keys


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--options", type=Path, default=DEFAULT_OPTIONS_TXT)
    args = parser.parse_args()

    errors: list[str] = []

    if not args.options.exists():
        print(f"ERROR: options.txt not found at {args.options}", file=sys.stderr)
        return 2

    base_keys = load_options_keys(args.options)
    seen_ids: set[str] = set()

    for b in LAYOUT:
        if b.id in seen_ids:
            errors.append(f"Duplicate layout entry: {b.id}")
        seen_ids.add(b.id)

        if b.id not in base_keys:
            errors.append(f"Unknown key ID (not in options.txt): {b.id}")

        if b.id in VANILLA_KEYS:
            errors.append(f"Rule 4 violation: vanilla key {b.id} must not be touched")

        if b.modifier not in VALID_MODIFIERS or b.orig_modifier not in VALID_MODIFIERS:
            errors.append(f"Invalid modifier on {b.id}: {b.modifier} / {b.orig_modifier}")

        if b.key == UNBOUND and b.modifier != "NONE":
            errors.append(f"Unbound key {b.id} must have modifier NONE")

        # Rule 1: combat keys only allow ALT
        if b.key in COMBAT_KEYS and b.modifier in ("SHIFT", "CONTROL"):
            errors.append(f"Rule 1 violation: combat key {b.id} uses {b.modifier} on {b.key}")

        # Raw-key mods must never get a modifier
        if is_raw_key(b.id) and b.modifier != "NONE":
            errors.append(f"Raw-key mod violation: {b.id} ignores KeyModifier, cannot use {b.modifier}")

        # Rule 5: OS combos & no numpad on bound layout keys
        if (b.key, b.modifier) in FORBIDDEN_COMBOS:
            errors.append(f"Rule 5 violation: forbidden OS/vanilla combo {(b.key, b.modifier)} on {b.id}")
        if b.key.startswith("key.keyboard.keypad."):
            errors.append(f"Rule 5 violation: important key {b.id} uses numpad ({b.key})")

    # Check must-have actions
    layout_map = {b.id: b for b in LAYOUT}
    for req in sorted(MUST_HAVE_BOUND):
        b = layout_map.get(req)
        if b is None or b.key == UNBOUND:
            errors.append(f"Missing must-have action: {req}")

    # Build full effective keymap (simulating a fresh default profile)
    effective: dict[str, tuple[str, str]] = dict(base_keys)
    # Restore vanilla sneak/sprint to defaults for conflict check
    effective["key.sneak"] = ("key.keyboard.left.shift", "NONE")
    effective["key.sprint"] = ("key.keyboard.left.control", "NONE")
    for b in LAYOUT:
        effective[b.id] = (b.key, b.modifier)

    # Rule 2: Left Alt purity check
    for kid, (kcode, kmod) in effective.items():
        if kcode == "key.keyboard.left.alt" and kmod == "NONE" and kid not in ALLOWED_LEFT_ALT:
            errors.append(f"Rule 2 violation: {kid} is still bound to plain Left Alt")

    # Rule 3: Conflict check across all non-GUI, non-unbound keys
    buckets: dict[tuple[str, str], set[str]] = {}
    for kid, (kcode, kmod) in effective.items():
        if kcode == UNBOUND or is_gui_only(kid):
            continue
        buckets.setdefault((kcode, kmod), set()).add(kid)

    for combo, ids in sorted(buckets.items()):
        if len(ids) <= 1:
            continue
        wl = OVERLAP_WHITELIST.get(combo)
        if wl is None:
            errors.append(f"Rule 3 unwhitelisted conflict on {combo}: {sorted(ids)}")
        else:
            allowed: frozenset[str] = wl["ids"]  # type: ignore[assignment]
            extra = ids - allowed
            if extra:
                errors.append(f"Rule 3 conflict on {combo}: {sorted(extra)} not in whitelist {sorted(allowed)}")

    # Verify generated outputs exist, have no BOM, and match format
    for p in (KEYBINDINGS_OUT, MIGRATION_OUT, DOCS_OUT):
        if not p.exists():
            errors.append(f"Missing generated file: {p}")
        elif p.read_bytes().startswith(b"\xef\xbb\xbf"):
            errors.append(f"UTF-8 BOM found in {p}")

    if KEYBINDINGS_OUT.exists():
        kb_lines = KEYBINDINGS_OUT.read_text(encoding="utf-8").splitlines()
        if len(kb_lines) != len(LAYOUT):
            errors.append(f"keybindings.txt line count {len(kb_lines)} != LAYOUT count {len(LAYOUT)}")
        for ln in kb_lines:
            if not DO_KEY_RE.match(ln):
                errors.append(f"Invalid Default Options syntax in keybindings.txt: {ln}")
            if ln.endswith(":NONE") or ln.endswith(":"):
                errors.append(f"Trailing : or :NONE breaks Default Options matcher: {ln}")

    if MIGRATION_OUT.exists():
        mig = json.loads(MIGRATION_OUT.read_text(encoding="utf-8"))
        for kid, entry in mig.items():
            if kid in VANILLA_KEYS:
                errors.append(f"Vanilla key {kid} in migration.json")
            if "orig" not in entry or "target" not in entry:
                errors.append(f"Malformed migration entry for {kid}")
        # Verify embedded tables in both auto-updaters match migration.json.
        # Updater tables carry an extra "v": 2 marker on post-v1 entries (see
        # layout.sync_updaters), so compare parsed entries ignoring "v"
        # instead of raw substrings, which can never match when markers exist.
        def strip_v(table: dict) -> dict:
            return {
                kid: {k2: v2 for k2, v2 in entry.items() if k2 != "v"}
                for kid, entry in table.items()
            }

        repo_root = MIGRATION_OUT.parents[2]
        for fname, pattern in (
            ("vyx-auto-update.sh", r"MIGRATION = json\.loads\('(\{.*?\})'\)"),
            ("vyx-auto-update.ps1", r"\$keybindMigrationJson = @'\n(\{.*?\})\n'@"),
        ):
            up = repo_root / fname
            if not up.exists():
                errors.append(f"Missing updater script: {up}")
                continue
            txt = up.read_text(encoding="utf-8")
            m = re.search(pattern, txt, re.S)
            if m is None:
                errors.append(f"Embedded migration table not found in {fname}")
                continue
            try:
                embedded = strip_v(json.loads(m.group(1)))
            except json.JSONDecodeError as exc:
                errors.append(f"Embedded migration table in {fname} is invalid JSON: {exc}")
                continue
            if embedded != mig:
                errors.append(f"Embedded migration table in {fname} is out of sync with migration.json")

    if errors:
        print(f"FAILED with {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        return 1

    active_count = sum(1 for b in LAYOUT if b.key != UNBOUND)
    unbound_count = sum(1 for b in LAYOUT if b.key == UNBOUND)
    print(
        f"OK: {len(LAYOUT)} layout entries ({active_count} bound, {unbound_count} unbound), "
        f"{len(effective)} total keybinds checked, {len(OVERLAP_WHITELIST)} whitelisted overlaps, 0 errors."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
