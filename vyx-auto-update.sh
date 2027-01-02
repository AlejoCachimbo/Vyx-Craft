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

# One-time A: our own texture packs replace Pixlli. They take Pixlli's place in the list of packs.
try:
    tex_marker = target / ".vyx-textures-v1"
    opt_file = target / "options.txt"
    default_opt = target / "config" / "defaultoptions" / "options.txt"
    new_packs = [
        "file/Vyx-Craft-Textures-16x-Terrain.zip",
        "file/Vyx-Craft-Textures-16x-Building-Blocks.zip",
        "file/Vyx-Craft-Textures-16x-Plants.zip",
        "file/Vyx-Craft-Textures-16x-Machines.zip",
        "file/Vyx-Craft-Textures-16x-Items.zip",
        "file/Vyx-Craft-Textures-16x-Chests-Armor-Models.zip",
    ]
    old_packs = [
        "file/Vyx-Craft-Pixlli-Complete.zip",
        "file/Vyx-Craft-Pixlli-1-Essentials-Blocks.zip",
        "file/Vyx-Craft-Pixlli-2-Essentials-Tools-Items.zip",
        "file/Vyx-Craft-Pixlli-3-Addons-Blocks.zip",
        "file/Vyx-Craft-Pixlli-4-Addons-Tools-Items.zip",
        "file/Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip",
    ]
    if not tex_marker.exists() and not opt_file.exists() and default_opt.exists():
        shutil.copy2(default_opt, opt_file)
        tex_marker.write_bytes(b"1")
    # Wait until all of them are downloaded: the game forgets packs that are switched on but missing.
    elif not tex_marker.exists() and opt_file.exists() and all((target / "resourcepacks" / p[5:]).exists() for p in new_packs):
        lines, eol, has_trailing = read_options(opt_file)
        at_line = next((i for i, ln in enumerate(lines) if ln.startswith("resourcePacks:")), None)
        if at_line is None:
            lines.append('resourcePacks:["vanilla","mod_resources"]')
            at_line = len(lines) - 1
        arr = json.loads(lines[at_line][len("resourcePacks:"):].strip())
        used = [i for i, p in enumerate(arr) if p in old_packs]
        # No Pixlli pack in the list although we once turned it on: this player wants the plain textures.
        turned_off = not used and (target / ".vyx-pixlli-enabled").exists()
        if not turned_off:
            at = used[0] if used else len(arr)
            arr[at:at] = [p for p in new_packs if p not in arr]
        arr = [p for p in arr if p not in old_packs]
        line = "resourcePacks:" + json.dumps(arr, separators=(",", ":"), ensure_ascii=False)
        if line != lines[at_line]:
            lines[at_line] = line
            write_atomic_utf8(opt_file, eol.join(lines) + (eol if has_trailing else ""))
            print("[Vyx-Craft] The new Vyx-Craft textures replace the Pixlli packs in options.txt.")
        tex_marker.write_bytes(b"1")
except Exception as e:
    print(f"[Vyx-Craft] Note: could not switch to the new textures ({e}).")

# One-time C: Eclipse uses the occlusion maps of our textures, so that walls keep their depth in torch light.
try:
    relief_marker = target / ".vyx-relief-v1"
    eclipse = target / "shaderpacks" / "Eclipse-Shader-Unstable.zip.txt"
    if not relief_marker.exists():
        if eclipse.exists():
            lines, eol, has_trailing = read_options(eclipse)
            before = list(lines)
            lines = ["POM_DEPTH=0.25" if ln.strip() == "POM_DEPTH=0.20" else ln for ln in lines]
            if not any(ln.startswith("MATERIAL_AO=") for ln in lines):
                lines.append("MATERIAL_AO=true")
            if lines != before:
                write_atomic_utf8(eclipse, eol.join(lines) + eol)
                print("[Vyx-Craft] Turned on texture shading (Material Ambient Occlusion) in the Eclipse shader settings.")
        relief_marker.write_bytes(b"1")
except Exception as e:
    print(f"[Vyx-Craft] Note: could not update the Eclipse shader settings ({e}).")

# One-time D: everyone who has a shader selected moves to Vyx Shaders. Shaders that are turned off stay off.
# Iris falls back to no shader when the selected file is missing, so wait until it is downloaded.
try:
    shader_marker = target / ".vyx-shaders-v1"
    iris = target / "config" / "iris.properties"
    if not shader_marker.exists() and iris.exists() and (target / "shaderpacks" / "Vyx-Shaders.zip").exists():
        lines, eol, has_trailing = read_options(iris)
        before = list(lines)
        lines = ["shaderPack=Vyx-Shaders.zip" if ln.startswith("shaderPack=") and ln[11:].strip() else ln for ln in lines]
        if lines != before:
            write_atomic_utf8(iris, eol.join(lines) + (eol if has_trailing else ""))
            print("[Vyx-Craft] Vyx Shaders is now your shader. Shift+O in the game picks another one.")
        shader_marker.write_bytes(b"1")
except Exception as e:
    print(f"[Vyx-Craft] Note: could not switch to Vyx Shaders ({e}).")

# One-time B: Clean default keybinds migration (preserves user customizations, UTF-8 without BOM).
# v2 adds the keys of the v0.1.3 mods. Players who already had v1 only get those.
try:
    kb_marker = target / ".vyx-keybinds-v2"
    had_v1 = (target / ".vyx-keybinds-v1").exists()
    opt_file = target / "options.txt"
    if not kb_marker.exists() and opt_file.exists():
# BEGIN VYX-KEYBINDS-V1 TABLE
        MIGRATION = json.loads('{"artifacts.key.charm_of_shrinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:SHIFT"},"artifacts.key.charm_of_sinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:CONTROL"},"artifacts.key.helium_flamingo.activate":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:ALT"},"artifacts.key.night_vision_goggles.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:SHIFT"},"artifacts.key.scarf_of_invisibility.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:ALT"},"artifacts.key.universal_attractor.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:CONTROL"},"create.keyinfo.toolbelt":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:ALT"},"create.keyinfo.toolmenu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:SHIFT"},"create_mobile_packages.keyinfo.open_player_networks_screen":{"orig":"key.keyboard.h","target":"key.keyboard.f8:SHIFT","v":2},"create_mobile_packages.keyinfo.open_portable_stock_ticker":{"orig":"key.keyboard.g","target":"key.keyboard.f8","v":2},"create_radar.key.binocular.use":{"orig":"key.keyboard.v","target":"key.keyboard.f9:ALT","v":2},"gui.xaero_enlarge_map":{"orig":"key.keyboard.z","target":"key.keyboard.m:ALT"},"gui.xaero_instant_waypoint":{"orig":"key.keyboard.keypad.add","target":"key.keyboard.n:SHIFT"},"gui.xaero_minimap_settings":{"orig":"key.keyboard.y","target":"key.keyboard.m:CONTROL"},"gui.xaero_new_waypoint":{"orig":"key.keyboard.b","target":"key.keyboard.n"},"gui.xaero_open_settings":{"orig":"key.keyboard.right.bracket","target":"key.keyboard.n:CONTROL"},"gui.xaero_waypoints_key":{"orig":"key.keyboard.u","target":"key.keyboard.m:SHIFT"},"iris.keybind.reload":{"orig":"key.keyboard.r","target":"key.keyboard.o:ALT"},"iris.keybind.shaderPackSelection":{"orig":"key.keyboard.o","target":"key.keyboard.o:SHIFT"},"iris.keybind.toggleShaders":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.o:CONTROL"},"justzoom.keybinds.keybind.open_options":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"justzoom.keybinds.keybind.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.c"},"key.ad_astra.toggle_suit_flight":{"orig":"key.keyboard.v","target":"key.keyboard.grave.accent:CONTROL","v":2},"key.ae2.wireless_terminal":{"orig":"key.keyboard.unknown","target":"key.keyboard.o"},"key.aero_cam_sync.toggle":{"orig":"key.keyboard.i","target":"key.keyboard.f9:CONTROL","v":2},"key.aether.invisibility_toggle.desc":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.aether.open_accessories.desc":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.apotheosis.toggle_radial_mining":{"orig":"key.keyboard.o:CONTROL","target":"key.keyboard.k:ALT"},"key.ars_nouveau.head_curio_hotkey":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.ars_nouveau.open_book":{"orig":"key.keyboard.c","target":"key.keyboard.right.bracket"},"key.ars_nouveau.previous_slot":{"orig":"key.keyboard.z","target":"key.keyboard.left.bracket"},"key.ars_nouveau.selection_hud":{"orig":"key.keyboard.v","target":"key.keyboard.semicolon"},"key.block_factorys_bosses.dodge_roll":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"key.cataclysm.ability":{"orig":"key.keyboard.v","target":"key.keyboard.z"},"key.cataclysm.boots_ability":{"orig":"key.keyboard.v","target":"key.keyboard.comma"},"key.cataclysm.chestplate_ability":{"orig":"key.keyboard.y","target":"key.keyboard.apostrophe"},"key.cataclysm.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.createbigcannons.pitch_mode":{"orig":"key.keyboard.c","target":"key.keyboard.r","v":2},"key.createrailwaysnavigator.route_overlay_options":{"orig":"key.keyboard.r","target":"key.keyboard.unknown","v":2},"key.deep_aether.slider_eye_ability":{"orig":"key.keyboard.left.alt","target":"key.keyboard.c:ALT"},"key.deep_aether.stratus_dash_ability.desc":{"orig":"key.keyboard.r","target":"key.keyboard.z"},"key.deep_aether.toggle_skyjade_transparency":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.deeperdarker.boost":{"orig":"key.keyboard.b","target":"key.keyboard.z"},"key.deeperdarker.transmit":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.draconicevolution.place_item":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.draconicevolution.toggle_flight":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:SHIFT"},"key.draconicevolution.toggle_magnet":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:CONTROL"},"key.draconicevolution.tool_config":{"orig":"key.keyboard.c","target":"key.keyboard.y"},"key.draconicevolution.tool_modules":{"orig":"key.keyboard.c:SHIFT","target":"key.keyboard.y:ALT"},"key.dungeonconfig.open":{"orig":"key.keyboard.k","target":"key.keyboard.unknown"},"key.enderio.toggle_magnet":{"orig":"key.keyboard.m","target":"key.keyboard.grave.accent:SHIFT","v":2},"key.enderio.travel_staff":{"orig":"key.keyboard.g","target":"key.keyboard.grave.accent:ALT","v":2},"key.evilcraft.exaltedCrafting":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.evilcraft.fart":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.fieldguide.open":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"key.ftbchunks.claim_manager":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:CONTROL"},"key.ftbchunks.map":{"orig":"key.keyboard.m","target":"key.keyboard.unknown"},"key.ftbquests.cycle_pinned_tracker":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:ALT"},"key.ftbquests.quests":{"orig":"key.keyboard.unknown","target":"key.keyboard.j"},"key.ftbteams.open_gui":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:SHIFT"},"key.goety.activate_curio":{"orig":"key.keyboard.g","target":"key.keyboard.period:ALT","v":2},"key.goety.bag":{"orig":"key.keyboard.c","target":"key.keyboard.period:CONTROL","v":2},"key.goety.ceaseFire":{"orig":"key.keyboard.b","target":"key.keyboard.slash:ALT","v":2},"key.goety.dismiss":{"orig":"key.keyboard.keypad.decimal","target":"key.keyboard.slash:SHIFT","v":2},"key.goety.focusCircle":{"orig":"key.keyboard.x","target":"key.keyboard.period","v":2},"key.goety.lich.laugh":{"orig":"key.keyboard.k","target":"key.keyboard.unknown","v":2},"key.goety.lich.lichForm":{"orig":"key.keyboard.n","target":"key.keyboard.minus:ALT","v":2},"key.goety.lich.magnet":{"orig":"key.keyboard.r","target":"key.keyboard.minus:CONTROL","v":2},"key.goety.lich.nightVision":{"orig":"key.keyboard.m","target":"key.keyboard.minus:SHIFT","v":2},"key.goety.mount.freeRoam":{"orig":"key.keyboard.h","target":"key.keyboard.unknown","v":2},"key.goety.wand":{"orig":"key.keyboard.z","target":"key.keyboard.period:SHIFT","v":2},"key.goety.witch.brewBag":{"orig":"key.keyboard.h","target":"key.keyboard.unknown","v":2},"key.goety.witch.brewCircle":{"orig":"key.keyboard.j","target":"key.keyboard.slash:CONTROL","v":2},"key.goety.witch.extractPotions":{"orig":"key.keyboard.g","target":"key.keyboard.unknown","v":2},"key.goety.witch.robe":{"orig":"key.keyboard.v","target":"key.keyboard.unknown","v":2},"key.hexerei.book_hovering_recipe":{"orig":"key.keyboard.r","target":"key.keyboard.unknown","v":2},"key.hexerei.book_hovering_uses":{"orig":"key.keyboard.u","target":"key.keyboard.unknown","v":2},"key.hexerei.broomActivate":{"orig":"key.keyboard.g","target":"key.keyboard.r","v":2},"key.hexerei.glasses_zoom":{"orig":"key.keyboard.z","target":"key.keyboard.unknown","v":2},"key.hostilenetworks.open_deep_learner":{"orig":"key.keyboard.u","target":"key.keyboard.h:SHIFT"},"key.immersiveengineering.chemthrowerSwitch":{"orig":"key.keyboard.unknown","target":"key.keyboard.f10:CONTROL","v":2},"key.irons_spellbooks.spell_quick_cast_1":{"orig":"key.keyboard.unknown","target":"key.keyboard.1:ALT"},"key.irons_spellbooks.spell_quick_cast_2":{"orig":"key.keyboard.unknown","target":"key.keyboard.2:ALT"},"key.irons_spellbooks.spell_quick_cast_3":{"orig":"key.keyboard.unknown","target":"key.keyboard.3:ALT"},"key.irons_spellbooks.spell_quick_cast_4":{"orig":"key.keyboard.unknown","target":"key.keyboard.4:ALT"},"key.irons_spellbooks.spell_quick_cast_5":{"orig":"key.keyboard.unknown","target":"key.keyboard.5:ALT"},"key.irons_spellbooks.spell_wheel":{"orig":"key.keyboard.r","target":"key.keyboard.v:ALT"},"key.kubejs.kubedex":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.unknown"},"key.l2mods.swap":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.l2mods.wheel":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.legendary_monsters.fiery_boots_ability":{"orig":"key.keyboard.x","target":"key.keyboard.x:ALT"},"key.legendary_monsters.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.legendary_monsters.mossy_chestplate_ability":{"orig":"key.keyboard.r","target":"key.keyboard.z:ALT"},"key.legendary_monsters.roar_ability":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.mekanism.chest_mode":{"orig":"key.keyboard.g","target":"key.keyboard.i:CONTROL"},"key.mekanism.feet_mode":{"orig":"key.keyboard.b","target":"key.keyboard.l:CONTROL"},"key.mekanism.head_mode":{"orig":"key.keyboard.v","target":"key.keyboard.i:SHIFT"},"key.mekanism.key_hud":{"orig":"key.keyboard.h","target":"key.keyboard.h:CONTROL"},"key.mekanism.legs_mode":{"orig":"key.keyboard.j","target":"key.keyboard.l:SHIFT"},"key.mekanism.mode":{"orig":"key.keyboard.n","target":"key.keyboard.i"},"key.mekanism.module_tweaker":{"orig":"key.keyboard.backslash","target":"key.keyboard.i:ALT"},"key.mekanismadditions.voice":{"orig":"key.keyboard.u","target":"key.keyboard.unknown","v":2},"key.mekanismcurios.portableteleporter":{"orig":"key.keyboard.u","target":"key.keyboard.equal:SHIFT","v":2},"key.mekanismcurios.protableqio":{"orig":"key.keyboard.y","target":"key.keyboard.equal:CONTROL","v":2},"key.mekanismcurios.quickteleport":{"orig":"key.keyboard.i","target":"key.keyboard.equal:ALT","v":2},"key.neovitae.edit_hud":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.neovitae.lex_mode":{"orig":"key.keyboard.period","target":"key.keyboard.unknown"},"key.occultism.backpack":{"orig":"key.keyboard.b","target":"key.keyboard.b:CONTROL"},"key.occultism.ender_bag":{"orig":"key.keyboard.v","target":"key.keyboard.b:ALT"},"key.occultism.storage_remote":{"orig":"key.keyboard.n","target":"key.keyboard.n:ALT"},"key.oracle_index.open":{"orig":"key.keyboard.h","target":"key.keyboard.h:ALT"},"key.oritech.augment_screen":{"orig":"key.keyboard.g","target":"key.keyboard.backslash"},"key.relics.active_abilities_list":{"orig":"key.keyboard.left.alt","target":"key.keyboard.u"},"key.shouldersurfing.free_look":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f:ALT"},"key.shouldersurfing.swap_shoulder":{"orig":"key.keyboard.u","target":"key.keyboard.l:ALT"},"key.simplyswords.mainhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g"},"key.simplyswords.offhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g:ALT"},"key.simplytooltips.capture_gif":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.inventory_interaction":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_1":{"orig":"key.keyboard.z:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_2":{"orig":"key.keyboard.x:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.tool_swap":{"orig":"key.keyboard.unknown","target":"key.keyboard.b:SHIFT"},"key.spartan_weaponry_unofficial.access_quiver":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.species.disguise_action":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.stellaris.freeze_planet_menu":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.stellaris.jetsuit_mode":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.stellaris.tablet_info":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.change_focus":{"orig":"key.keyboard.f","target":"key.keyboard.unknown"},"key.thaumaturge.misc_toggle":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.thaumaturge.thaumonomicon":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.toggle_hover":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.tracks.open_tuning":{"orig":"key.keyboard.j","target":"key.keyboard.f9:SHIFT","v":2},"key.twilightforest.item_display_map_cycle":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.twilightforest.swap_hotbar":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.twilightforest.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"keys.vampirism.action":{"orig":"key.keyboard.r","target":"key.keyboard.r:ALT","v":2},"keys.vampirism.action1":{"orig":"key.keyboard.1:ALT","target":"key.keyboard.6:ALT","v":2},"keys.vampirism.action2":{"orig":"key.keyboard.2:ALT","target":"key.keyboard.7:ALT","v":2},"keys.vampirism.action3":{"orig":"key.keyboard.3:ALT","target":"key.keyboard.8:ALT","v":2},"keys.vampirism.minion_task":{"orig":"key.keyboard.unknown","target":"key.keyboard.9:ALT","v":2},"keys.vampirism.select_ammo":{"orig":"key.keyboard.c","target":"key.keyboard.0:ALT","v":2},"keys.vampirism.select_skills":{"orig":"key.keyboard.p","target":"key.keyboard.0:SHIFT","v":2},"keys.vampirism.skill_screen":{"orig":"key.keyboard.unknown","target":"key.keyboard.0:CONTROL","v":2},"keys.vampirism.suck":{"orig":"key.keyboard.v","target":"key.keyboard.q:ALT","v":2},"keys.vampirism.vision":{"orig":"key.keyboard.n","target":"key.keyboard.e:ALT","v":2},"keys.werewolves.bite":{"orig":"key.keyboard.v","target":"key.keyboard.q:ALT","v":2},"keys.werewolves.leap":{"orig":"key.keyboard.left.control","target":"key.keyboard.e:ALT","v":2},"placebo.toggleTrails":{"orig":"key.keyboard.keypad.9","target":"key.keyboard.unknown"},"placebo.toggleWings":{"orig":"key.keyboard.keypad.8","target":"key.keyboard.unknown"},"pneumaticcraft.armor.options":{"orig":"key.keyboard.u","target":"key.keyboard.f6","v":2},"pneumaticcraft.boots.kick":{"orig":"key.keyboard.x:CONTROL","target":"key.keyboard.0","v":2},"pneumaticcraft.chestplate.launcher":{"orig":"key.keyboard.c:CONTROL","target":"key.keyboard.f6:ALT","v":2},"pneumaticcraft.helmet.debugging.drone":{"orig":"key.keyboard.y","target":"key.keyboard.f6:CONTROL","v":2},"pneumaticcraft.helmet.hack":{"orig":"key.keyboard.h","target":"key.keyboard.f6:SHIFT","v":2},"railways.keyinfo.bogey_menu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f12","v":2},"railways.keyinfo.cycle_menu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f12","v":2},"simulated.keyinfo.rotate_mode":{"orig":"key.keyboard.tab","target":"key.keyboard.f9","v":2},"tombstone.message.knowledge_of_death":{"orig":"key.keyboard.unknown","target":"key.keyboard.k:SHIFT"},"treechop.key.open_settings_overlay":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"}}')
# END VYX-KEYBINDS-V1 TABLE
        lines, eol, has_trailing = read_options(opt_file)
        migrated = 0
        for i, ln in enumerate(lines):
            if ln.startswith("key_"):
                colon = ln.find(":")
                if colon > 4:
                    kid = ln[4:colon]
                    entry = MIGRATION.get(kid)
                    if entry is not None and (not had_v1 or entry.get("v") == 2):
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
import hashlib, json, posixpath, shutil, sys, time, urllib.request
from pathlib import Path

target = Path(sys.argv[1])
manifest_url = sys.argv[2]
remote_sha = sys.argv[3]
state_file = target / ".vyx-sync-manifest.json"

req = urllib.request.Request(manifest_url, headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
manifest_bytes = urllib.request.urlopen(req, timeout=20).read()
# The .sha256 was fetched moments earlier: if the owner pushed a new manifest in between,
# the bytes just fetched may not match it. Abort without recording the hash, retry next launch.
if hashlib.sha256(manifest_bytes).hexdigest() != remote_sha.lower():
    raise ValueError("manifest changed while downloading; will retry next launch")
manifest = json.loads(manifest_bytes.decode("utf-8"))

prev = set()
prev_hashes = {}
if state_file.exists():
    try:
        saved = json.loads(state_file.read_text(encoding="utf-8"))
        prev = set(saved.get("files", []))
        prev_hashes = {str(k): str(v).lower() for k, v in saved.get("overrideHashes", {}).items()}
    except Exception:
        pass

def safe_rel(rel) -> bool:
    # Manifest paths must stay inside the instance: refuse absolute paths and any
    # path that resolves outside it (for example a pack path of ../../options.txt).
    if not rel or not str(rel).strip():
        return False
    r = str(rel).replace("\\", "/")
    if r.startswith("/") or (len(r) >= 2 and r[1] == ":"):
        return False
    norm = posixpath.normpath(r)
    return norm not in (".", "..") and not norm.startswith("../") and not posixpath.isabs(norm)

def fhash(p: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1024 * 1024), b""):
            h.update(c)
    return h.hexdigest()

def fetch(url: str, dst: Path, tmp: Path, algo: str, want: str, timeout: int, backup: bool = False) -> bool:
    # One transient error (503, rate limit, dropped connection) must not leave the player
    # launching with mismatched mods: retry a few times before giving up for this launch.
    last_err = None
    for attempt in range(3):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": "Vyx-Craft-AutoUpdate/1.0"})
            with urllib.request.urlopen(r, timeout=timeout) as resp, tmp.open("wb") as out:
                shutil.copyfileobj(resp, out)
            if fhash(tmp, algo) != want.lower():
                raise ValueError("checksum mismatch")
            if backup and dst.exists():
                # Overrides only: save the player's edited copy next to the file
                # (one .vyx-bak per file) before the downloaded version replaces it.
                bak = dst.with_name(dst.name + ".vyx-bak")
                shutil.copy2(dst, bak)
                print(f"[Vyx-Craft] Backed up your changed file {dst} to {bak}")
            tmp.replace(dst)
            return True
        except Exception as e:
            last_err = e
            tmp.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(1 + attempt * 2)
    print(f"[Vyx-Craft] WARNING: could not update {dst.name} ({last_err}).")
    return False

current = set()
def sync_item(item: dict) -> str:
    dst = target / item["path"]
    if dst.exists() and fhash(dst, "sha1") == item["sha1"].lower():
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    return "dl" if fetch(item["url"], dst, tmp, "sha1", item["sha1"], 180) else "err"

files_to_sync = []
dl = sk = failed = 0
for it in manifest["files"]:
    if not safe_rel(it["path"]):
        print(f"[Vyx-Craft] WARNING: skipping file with unsafe path in manifest: {it['path']}")
        failed += 1
        continue
    current.add(it["path"])
    files_to_sync.append(it)
with ThreadPoolExecutor(max_workers=6) as ex:
    for res in as_completed([ex.submit(sync_item, it) for it in files_to_sync]):
        if res.result() == "dl": dl += 1
        elif res.result() == "skip": sk += 1
        else: failed += 1

ov_u = ov_s = 0
new_hashes = {}
for ov in manifest["overrides"]:
    if not safe_rel(ov["path"]):
        print(f"[Vyx-Craft] WARNING: skipping override with unsafe path in manifest: {ov['path']}")
        failed += 1
        continue
    current.add(ov["path"])
    dst = target / ov["path"]
    # "once" files hold the player's own preferences (shaders, map, video): only written when missing.
    # "keep" files left the pack: never downloaded again, never deleted where they exist.
    if ov.get("keep") or (dst.exists() and ov.get("once")):
        ov_s += 1
        continue
    cur_hash = fhash(dst, "sha256") if dst.exists() else None
    if cur_hash == ov["sha256"].lower():
        new_hashes[ov["path"]] = ov["sha256"].lower()
        ov_s += 1
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    # Back up before overwriting when the player changed the file since we wrote it,
    # or when we have no record of writing it. Unchanged pack files need no backup.
    want_backup = cur_hash is not None and prev_hashes.get(ov["path"]) != cur_hash
    if fetch(ov["url"], dst, tmp, "sha256", ov["sha256"], 60, backup=want_backup):
        new_hashes[ov["path"]] = ov["sha256"].lower()
        ov_u += 1
    else:
        failed += 1
        if ov["path"] in prev_hashes:
            new_hashes[ov["path"]] = prev_hashes[ov["path"]]

rm = 0
RETIRED = set(manifest.get("retired", []))
for old in (prev | RETIRED) - current:
    if not safe_rel(old):
        # Not a retry case: it can never succeed, so forget it instead of failing every launch.
        print(f"[Vyx-Craft] WARNING: refusing to delete unsafe path from manifest: {old}")
        continue
    p = target / old
    if p.exists() and p.is_file():
        p.unlink()
        rm += 1

state_tmp = state_file.with_name(state_file.name + ".vyx-tmp")
state_tmp.write_text(json.dumps({"files": sorted(current), "overrideHashes": new_hashes}, indent=2) + "\n", encoding="utf-8")
state_tmp.replace(state_file)
if failed:
    print(f"[Vyx-Craft] {failed} file(s) could not be updated — will retry next launch.")
else:
    sha_file = target / ".vyx-client-manifest.sha256"
    sha_tmp = sha_file.with_name(sha_file.name + ".vyx-tmp")
    sha_tmp.write_text(remote_sha + "\n", encoding="utf-8")
    sha_tmp.replace(sha_file)
print(f"[Vyx-Craft] Synced v{manifest['version']}: {dl} downloads ({sk} unchanged), {ov_u} overrides ({ov_s} unchanged), {rm} removed.")
PY
run_one_time_migrations
