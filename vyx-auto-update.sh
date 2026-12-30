#!/usr/bin/env bash
# Vyx-Craft Automatic Pre-Launch Updater for Prism Launcher (Linux / macOS)
# Prism Pre-launch command: bash "$INST_MC_DIR/vyx-auto-update.sh"
set -euo pipefail

TARGET_DIR="${1:-${INST_MC_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}}"
BASE_URL="${VYX_BASE_URL:-https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/prism}"
LOCAL_SHA_FILE="$TARGET_DIR/.vyx-client-manifest.sha256"

run_one_time_migrations() {
  python3 - "$TARGET_DIR" <<'PY' || true
import json, shutil, sys
from pathlib import Path

target = Path(sys.argv[1])

def write_atomic_utf8(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".vyx-tmp")
    tmp.write_bytes(text.encode("utf-8"))
    tmp.replace(path)

def read_options(path: Path) -> tuple[list[str], str, bool]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8")
    eol = "\r\n" if "\r\n" in text else "\n"
    has_trailing = text.endswith("\n")
    lines = text.splitlines()
    return lines, eol, has_trailing

# One-time A: Enable Pixlli resource packs in options.txt
try:
    pixlli_marker = target / ".vyx-pixlli-enabled"
    if not pixlli_marker.exists():
        opt_file = target / "options.txt"
        default_opt = target / "config" / "defaultoptions" / "options.txt"
        pixlli_packs = [
            "file/Vyx-Craft-Pixlli-Complete.zip",
            "file/Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip",
        ]
        if not opt_file.exists() and default_opt.exists():
            shutil.copy2(default_opt, opt_file)
        elif opt_file.exists():
            lines, eol, has_trailing = read_options(opt_file)
            found = False
            changed = False
            for i, ln in enumerate(lines):
                if ln.startswith("resourcePacks:"):
                    found = True
                    arr = json.loads(ln[len("resourcePacks:"):].strip())
                    for p in pixlli_packs:
                        if p not in arr:
                            arr.append(p)
                            changed = True
                    if changed:
                        lines[i] = "resourcePacks:" + json.dumps(arr, separators=(",", ":"))
                    break
            if not found:
                lines.append("resourcePacks:" + json.dumps(["vanilla", "mod_resources"] + pixlli_packs, separators=(",", ":")))
                changed = True
            if changed:
                out_text = eol.join(lines) + (eol if has_trailing else "")
                write_atomic_utf8(opt_file, out_text)
                print("[Vyx-Craft] Enabled Pixlli PBR resource packs in options.txt.")
        pixlli_marker.write_bytes(b"1")
except Exception as e:
    print(f"[Vyx-Craft] Note: could not auto-enable Pixlli in options.txt ({e}).")

# One-time B: Clean default keybinds migration v1 (preserves user customizations, UTF-8 without BOM)
try:
    kb_marker = target / ".vyx-keybinds-v1"
    opt_file = target / "options.txt"
    if not kb_marker.exists() and opt_file.exists():
# BEGIN VYX-KEYBINDS-V1 TABLE
        MIGRATION = json.loads('{"artifacts.key.charm_of_shrinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:SHIFT"},"artifacts.key.charm_of_sinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:CONTROL"},"artifacts.key.helium_flamingo.activate":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:ALT"},"artifacts.key.night_vision_goggles.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:SHIFT"},"artifacts.key.scarf_of_invisibility.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:ALT"},"artifacts.key.universal_attractor.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:CONTROL"},"create.keyinfo.toolbelt":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:ALT"},"create.keyinfo.toolmenu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:SHIFT"},"gui.xaero_enlarge_map":{"orig":"key.keyboard.z","target":"key.keyboard.m:ALT"},"gui.xaero_instant_waypoint":{"orig":"key.keyboard.keypad.add","target":"key.keyboard.n:SHIFT"},"gui.xaero_minimap_settings":{"orig":"key.keyboard.y","target":"key.keyboard.m:CONTROL"},"gui.xaero_new_waypoint":{"orig":"key.keyboard.b","target":"key.keyboard.n"},"gui.xaero_open_settings":{"orig":"key.keyboard.right.bracket","target":"key.keyboard.n:CONTROL"},"gui.xaero_waypoints_key":{"orig":"key.keyboard.u","target":"key.keyboard.m:SHIFT"},"iris.keybind.reload":{"orig":"key.keyboard.r","target":"key.keyboard.o:ALT"},"iris.keybind.shaderPackSelection":{"orig":"key.keyboard.o","target":"key.keyboard.o:SHIFT"},"iris.keybind.toggleShaders":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.o:CONTROL"},"justzoom.keybinds.keybind.open_options":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"justzoom.keybinds.keybind.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.c"},"key.ae2.wireless_terminal":{"orig":"key.keyboard.unknown","target":"key.keyboard.o"},"key.aether.invisibility_toggle.desc":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.aether.open_accessories.desc":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.apotheosis.toggle_radial_mining":{"orig":"key.keyboard.o:CONTROL","target":"key.keyboard.k:ALT"},"key.ars_nouveau.head_curio_hotkey":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.ars_nouveau.open_book":{"orig":"key.keyboard.c","target":"key.keyboard.right.bracket"},"key.ars_nouveau.previous_slot":{"orig":"key.keyboard.z","target":"key.keyboard.left.bracket"},"key.ars_nouveau.selection_hud":{"orig":"key.keyboard.v","target":"key.keyboard.semicolon"},"key.block_factorys_bosses.dodge_roll":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"key.cataclysm.ability":{"orig":"key.keyboard.v","target":"key.keyboard.z"},"key.cataclysm.boots_ability":{"orig":"key.keyboard.v","target":"key.keyboard.comma"},"key.cataclysm.chestplate_ability":{"orig":"key.keyboard.y","target":"key.keyboard.apostrophe"},"key.cataclysm.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.deep_aether.slider_eye_ability":{"orig":"key.keyboard.left.alt","target":"key.keyboard.c:ALT"},"key.deep_aether.stratus_dash_ability.desc":{"orig":"key.keyboard.r","target":"key.keyboard.z"},"key.deep_aether.toggle_skyjade_transparency":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.deeperdarker.boost":{"orig":"key.keyboard.b","target":"key.keyboard.z"},"key.deeperdarker.transmit":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.draconicevolution.place_item":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.draconicevolution.toggle_flight":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:SHIFT"},"key.draconicevolution.toggle_magnet":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:CONTROL"},"key.draconicevolution.tool_config":{"orig":"key.keyboard.c","target":"key.keyboard.y"},"key.draconicevolution.tool_modules":{"orig":"key.keyboard.c:SHIFT","target":"key.keyboard.y:ALT"},"key.dungeonconfig.open":{"orig":"key.keyboard.k","target":"key.keyboard.unknown"},"key.evilcraft.exaltedCrafting":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.evilcraft.fart":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.fieldguide.open":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"key.ftbchunks.claim_manager":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:CONTROL"},"key.ftbchunks.map":{"orig":"key.keyboard.m","target":"key.keyboard.unknown"},"key.ftbquests.cycle_pinned_tracker":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:ALT"},"key.ftbquests.quests":{"orig":"key.keyboard.unknown","target":"key.keyboard.j"},"key.ftbteams.open_gui":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:SHIFT"},"key.hostilenetworks.open_deep_learner":{"orig":"key.keyboard.u","target":"key.keyboard.h:SHIFT"},"key.irons_spellbooks.spell_quick_cast_1":{"orig":"key.keyboard.unknown","target":"key.keyboard.1:ALT"},"key.irons_spellbooks.spell_quick_cast_2":{"orig":"key.keyboard.unknown","target":"key.keyboard.2:ALT"},"key.irons_spellbooks.spell_quick_cast_3":{"orig":"key.keyboard.unknown","target":"key.keyboard.3:ALT"},"key.irons_spellbooks.spell_quick_cast_4":{"orig":"key.keyboard.unknown","target":"key.keyboard.4:ALT"},"key.irons_spellbooks.spell_quick_cast_5":{"orig":"key.keyboard.unknown","target":"key.keyboard.5:ALT"},"key.irons_spellbooks.spell_wheel":{"orig":"key.keyboard.r","target":"key.keyboard.v:ALT"},"key.kubejs.kubedex":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.unknown"},"key.l2mods.swap":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.l2mods.wheel":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.legendary_monsters.fiery_boots_ability":{"orig":"key.keyboard.x","target":"key.keyboard.x:ALT"},"key.legendary_monsters.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.legendary_monsters.mossy_chestplate_ability":{"orig":"key.keyboard.r","target":"key.keyboard.z:ALT"},"key.legendary_monsters.roar_ability":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.mekanism.chest_mode":{"orig":"key.keyboard.g","target":"key.keyboard.i:CONTROL"},"key.mekanism.feet_mode":{"orig":"key.keyboard.b","target":"key.keyboard.l:CONTROL"},"key.mekanism.head_mode":{"orig":"key.keyboard.v","target":"key.keyboard.i:SHIFT"},"key.mekanism.key_hud":{"orig":"key.keyboard.h","target":"key.keyboard.h:CONTROL"},"key.mekanism.legs_mode":{"orig":"key.keyboard.j","target":"key.keyboard.l:SHIFT"},"key.mekanism.mode":{"orig":"key.keyboard.n","target":"key.keyboard.i"},"key.mekanism.module_tweaker":{"orig":"key.keyboard.backslash","target":"key.keyboard.i:ALT"},"key.neovitae.edit_hud":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.neovitae.lex_mode":{"orig":"key.keyboard.period","target":"key.keyboard.unknown"},"key.occultism.backpack":{"orig":"key.keyboard.b","target":"key.keyboard.b:CONTROL"},"key.occultism.ender_bag":{"orig":"key.keyboard.v","target":"key.keyboard.b:ALT"},"key.occultism.storage_remote":{"orig":"key.keyboard.n","target":"key.keyboard.n:ALT"},"key.oracle_index.open":{"orig":"key.keyboard.h","target":"key.keyboard.h:ALT"},"key.oritech.augment_screen":{"orig":"key.keyboard.g","target":"key.keyboard.backslash"},"key.relics.active_abilities_list":{"orig":"key.keyboard.left.alt","target":"key.keyboard.u"},"key.shouldersurfing.free_look":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f:ALT"},"key.shouldersurfing.swap_shoulder":{"orig":"key.keyboard.u","target":"key.keyboard.l:ALT"},"key.simplyswords.mainhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g"},"key.simplyswords.offhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g:ALT"},"key.simplytooltips.capture_gif":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.inventory_interaction":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_1":{"orig":"key.keyboard.z:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_2":{"orig":"key.keyboard.x:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.tool_swap":{"orig":"key.keyboard.unknown","target":"key.keyboard.b:SHIFT"},"key.spartan_weaponry_unofficial.access_quiver":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.species.disguise_action":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.stellaris.freeze_planet_menu":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.stellaris.jetsuit_mode":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.stellaris.tablet_info":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.change_focus":{"orig":"key.keyboard.f","target":"key.keyboard.unknown"},"key.thaumaturge.misc_toggle":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.thaumaturge.thaumonomicon":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.toggle_hover":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.twilightforest.item_display_map_cycle":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.twilightforest.swap_hotbar":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.twilightforest.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"placebo.toggleTrails":{"orig":"key.keyboard.keypad.9","target":"key.keyboard.unknown"},"placebo.toggleWings":{"orig":"key.keyboard.keypad.8","target":"key.keyboard.unknown"},"tombstone.message.knowledge_of_death":{"orig":"key.keyboard.unknown","target":"key.keyboard.k:SHIFT"},"treechop.key.open_settings_overlay":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"}}')
# END VYX-KEYBINDS-V1 TABLE
        lines, eol, has_trailing = read_options(opt_file)
        migrated = 0
        for i, ln in enumerate(lines):
            if ln.startswith("key_"):
                colon = ln.find(":")
                if colon > 4:
                    kid = ln[4:colon]
                    entry = MIGRATION.get(kid)
                    if entry is not None:
                        cur_val = ln[colon + 1:]
                        if cur_val == entry["orig"]:
                            lines[i] = f"key_{kid}:{entry['target']}"
                            migrated += 1
        backup_file = target / "options.txt.vyx-keybinds-backup"
        if not backup_file.exists():
            shutil.copy2(opt_file, backup_file)
        if migrated > 0:
            out_text = eol.join(lines) + (eol if has_trailing else "")
            write_atomic_utf8(opt_file, out_text)
            print(f"[Vyx-Craft] Migrated {migrated} default keybinds in options.txt (backup: options.txt.vyx-keybinds-backup).")
        kb_marker.write_bytes(b"1")
except Exception as e:
    print(f"[Vyx-Craft] Note: keybind migration skipped ({e}).")
PY
}

REMOTE_SHA="$(curl -fsSL --max-time 6 "$BASE_URL/client-manifest.sha256" 2>/dev/null | tr -d '[:space:]' || true)"
if [[ ! "$REMOTE_SHA" =~ ^[0-9a-f]{64}$ ]]; then
  echo "[Vyx-Craft] Offline or GitHub unreachable — launching with existing files."
  run_one_time_migrations
  exit 0
fi

if [[ -f "$LOCAL_SHA_FILE" && "$(tr -d '[:space:]' < "$LOCAL_SHA_FILE")" == "$REMOTE_SHA" ]]; then
  echo "[Vyx-Craft] Up to date (${REMOTE_SHA:0:8}) — launching!"
  run_one_time_migrations
  exit 0
fi

echo "[Vyx-Craft] Update detected (${REMOTE_SHA:0:8}) — syncing changes..."
# A failed sync must never block the launch: the hash stays unrecorded, so the next launch tries again.
python3 - "$TARGET_DIR" "$BASE_URL/client-manifest.json" "$REMOTE_SHA" <<'PY' || echo "[Vyx-Craft] Update failed — launching with existing files, will retry next launch."
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib, json, shutil, sys, urllib.request
from pathlib import Path

target = Path(sys.argv[1])
manifest_url = sys.argv[2]
remote_sha = sys.argv[3]
state_file = target / ".vyx-sync-manifest.json"

req = urllib.request.Request(manifest_url, headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
manifest = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))

prev = set()
if state_file.exists():
    try:
        prev = set(json.loads(state_file.read_text(encoding="utf-8")).get("files", []))
    except Exception:
        pass

def fhash(p: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()

def fetch(url: str, dst: Path, tmp: Path, algo: str, want: str, timeout: int) -> bool:
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
        with urllib.request.urlopen(r, timeout=timeout) as resp, tmp.open("wb") as out:
            shutil.copyfileobj(resp, out)
        if fhash(tmp, algo) != want.lower():
            raise ValueError("checksum mismatch")
        tmp.replace(dst)
        return True
    except Exception as e:
        tmp.unlink(missing_ok=True)
        print(f"[Vyx-Craft] WARNING: could not update {dst.name} ({e}).")
        return False

current = set()
def sync_item(item: dict) -> str:
    dst = target / item["path"]
    if dst.exists() and fhash(dst, "sha1") == item["sha1"].lower():
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    return "dl" if fetch(item["url"], dst, tmp, "sha1", item["sha1"], 180) else "err"

for it in manifest["files"]:
    current.add(it["path"])
dl = sk = failed = 0
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in as_completed([ex.submit(sync_item, it) for it in manifest["files"]]):
        if res.result() == "dl": dl += 1
        elif res.result() == "skip": sk += 1
        else: failed += 1

ov_u = ov_s = 0
for ov in manifest["overrides"]:
    current.add(ov["path"])
    dst = target / ov["path"]
    if dst.exists() and fhash(dst, "sha256") == ov["sha256"].lower():
        ov_s += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    if fetch(ov["url"], dst, tmp, "sha256", ov["sha256"], 60):
        ov_u += 1
    else:
        failed += 1

rm = 0
RETIRED = {
    "config/ftbquests/quests/chapters/00_welcome.snbt",
    "config/ftbquests/quests/chapters/guide_silent_gear_combat.snbt",
    "config/ftbquests/quests/chapters/guide_immersive_aircraft_flight.snbt",
}
for old in (prev | RETIRED) - current:
    p = target / old
    if p.exists() and p.is_file():
        p.unlink()
        rm += 1

state_file.write_text(json.dumps({"files": sorted(current)}, indent=2) + "\n", encoding="utf-8")
if failed:
    print(f"[Vyx-Craft] {failed} file(s) could not be updated — will retry next launch.")
else:
    (target / ".vyx-client-manifest.sha256").write_text(remote_sha + "\n", encoding="utf-8")
print(f"[Vyx-Craft] Synced v{manifest['version']}: {dl} downloads ({sk} unchanged), {ov_u} overrides ({ov_s} unchanged), {rm} removed.")
PY
run_one_time_migrations
