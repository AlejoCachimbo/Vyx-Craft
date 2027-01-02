# Vyx-Craft Automatic Pre-Launch Updater for Prism Launcher (Windows PowerShell)
# Runs in <0.5s when already up to date. When a new update is pushed to GitHub main,
# downloads ONLY changed/added mods (Modrinth + CurseForge + GitHub Releases), configs,
# quests, and KubeJS scripts — never touching saves/, options.txt, servers.dat, or waypoints.
#
# Prism Launcher setup (Edit Instance -> Settings -> Custom Commands -> Pre-launch command):
#   powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$INST_MC_DIR/vyx-auto-update.ps1"

param(
    [string]$TargetDir = "",
    [string]$BaseUrl = "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/prism"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

if (-not $TargetDir) {
    if ($env:INST_MC_DIR) {
        $TargetDir = $env:INST_MC_DIR
    } else {
        $TargetDir = Split-Path -Parent $MyInvocation.MyCommand.Path
    }
}
$TargetDir = $TargetDir.Trim().Trim('"').TrimEnd('\')

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

# Windows PowerShell 5.1 serializes a one-element array as a bare scalar with ConvertTo-Json.
# Build the small JSON arrays this script writes by hand so 5.1 and 7 produce identical files.
function ConvertTo-VyxJsonArray {
    param([System.Collections.IEnumerable]$Items)
    $parts = New-Object System.Collections.Generic.List[string]
    foreach ($item in @($Items)) {
        $escaped = ([string]$item).Replace('\', '\\').Replace('"', '\"')
        $parts.Add('"' + $escaped + '"')
    }
    return "[" + ($parts -join ",") + "]"
}

function Write-TextAtomicUtf8NoBom {
    param(
        [string]$Path,
        [string]$Content
    )
    $tmpPath = "$Path.vyx-tmp"
    [System.IO.File]::WriteAllText($tmpPath, $Content, $utf8NoBom)
    if ([System.IO.File]::Exists($Path)) {
        # Replace swaps in one step, so an interruption can never leave the player without options.txt.
        # Some network and FAT drives do not support it: overwrite in place there, keeping the temp file until done.
        try {
            [System.IO.File]::Replace($tmpPath, $Path, [NullString]::Value)
        } catch {
            [System.IO.File]::Copy($tmpPath, $Path, $true)
            [System.IO.File]::Delete($tmpPath)
        }
    } else {
        [System.IO.File]::Move($tmpPath, $Path)
    }
}

function Test-VyxSafeRelPath {
    param([string]$Rel, [string]$BaseDir)
    if ([string]::IsNullOrWhiteSpace($Rel)) { return $false }
    $r = $Rel.Replace('\', '/')
    if ($r.StartsWith('/')) { return $false }
    if ($r.Length -ge 2 -and $r[1] -eq ':') { return $false }
    $baseFull = [System.IO.Path]::GetFullPath($BaseDir)
    if (-not $baseFull.EndsWith('\')) { $baseFull = $baseFull + '\' }
    $destFull = [System.IO.Path]::GetFullPath((Join-Path $baseFull $r))
    if ($destFull -eq $baseFull.TrimEnd('\')) { return $false }
    return $destFull.StartsWith($baseFull, [System.StringComparison]::OrdinalIgnoreCase)
}

# Downloads to a temp file, checks the hash, then moves it into place. Returns $false instead of stopping the launch.
# When $BackupPath is set, the current destination (if any) is copied there first, after the
# download verifies and before it replaces the destination. Used for changed overrides only.
function Get-VyxVerifiedFile {
    param([string]$Url, [string]$Dest, [string]$Tmp, [string]$Algorithm, [string]$Hash, [string]$Label, [string]$BackupPath = "")
    $lastError = $null
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            if (Test-Path -LiteralPath $Tmp) { Remove-Item -LiteralPath $Tmp -Force }
            Invoke-WebRequest -Uri $Url -OutFile $Tmp -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }
            if ((Get-FileHash -LiteralPath $Tmp -Algorithm $Algorithm).Hash -ne $Hash) { throw "checksum mismatch" }
            if ($BackupPath -and (Test-Path -LiteralPath $Dest)) {
                Copy-Item -LiteralPath $Dest -Destination $BackupPath -Force
                Write-Host "[Vyx-Craft] Backed up your changed file $Dest to $BackupPath"
            }
            if (Test-Path -LiteralPath $Dest) { [System.IO.File]::Delete($Dest) }
            [System.IO.File]::Move($Tmp, $Dest)
            return $true
        } catch {
            $lastError = $_.Exception.Message
            Remove-Item -LiteralPath $Tmp -Force -ErrorAction SilentlyContinue
            if ($attempt -lt 3) { Start-Sleep -Seconds (1 + ($attempt - 1) * 2) }
        }
    }
    Write-Host "[Vyx-Craft] WARNING: could not update $Label ($lastError)."
    return $false
}

function Invoke-VyxOneTimeMigrations {
    param([string]$Dir)

    # One-time A: our own texture packs replace Pixlli. They take Pixlli's place in the list of packs.
    try {
        $texMarker = Join-Path $Dir ".vyx-textures-v1"
        $optFile = Join-Path $Dir "options.txt"
        $defaultOpt = Join-Path $Dir "config\defaultoptions\options.txt"
        $newPacks = @(
            "file/Vyx-Craft-Textures-16x-Terrain.zip",
            "file/Vyx-Craft-Textures-16x-Building-Blocks.zip",
            "file/Vyx-Craft-Textures-16x-Plants.zip",
            "file/Vyx-Craft-Textures-16x-Machines.zip",
            "file/Vyx-Craft-Textures-16x-Items.zip",
            "file/Vyx-Craft-Textures-16x-Chests-Armor-Models.zip"
        )
        $oldPacks = @(
            "file/Vyx-Craft-Pixlli-Complete.zip",
            "file/Vyx-Craft-Pixlli-1-Essentials-Blocks.zip",
            "file/Vyx-Craft-Pixlli-2-Essentials-Tools-Items.zip",
            "file/Vyx-Craft-Pixlli-3-Addons-Blocks.zip",
            "file/Vyx-Craft-Pixlli-4-Addons-Tools-Items.zip",
            "file/Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip"
        )
        $todo = -not (Test-Path -LiteralPath $texMarker)
        $ready = $true
        foreach ($p in $newPacks) {
            if (-not (Test-Path -LiteralPath (Join-Path $Dir ("resourcepacks\" + $p.Substring(5))))) { $ready = $false }
        }
        if ($todo -and -not (Test-Path -LiteralPath $optFile) -and (Test-Path -LiteralPath $defaultOpt)) {
            Copy-Item -LiteralPath $defaultOpt -Destination $optFile -Force
            [System.IO.File]::WriteAllText($texMarker, "1", $utf8NoBom)
        # Wait until all of them are downloaded: the game forgets packs that are switched on but missing.
        } elseif ($todo -and (Test-Path -LiteralPath $optFile) -and $ready) {
            $rawText = [System.IO.File]::ReadAllText($optFile, $utf8NoBom)
            if ($rawText.Length -gt 0 -and [int]$rawText[0] -eq 0xFEFF) { $rawText = $rawText.Substring(1) }
            $match = [regex]::Match($rawText, "(?m)^resourcePacks:([^\r\n]*)")
            if (-not $match.Success) {
                $eol = if ($rawText.Contains("`r`n")) { "`r`n" } else { "`n" }
                if ($rawText.Length -gt 0 -and -not $rawText.EndsWith("`n")) { $rawText += $eol }
                $rawText += 'resourcePacks:["vanilla","mod_resources"]' + $eol
                $match = [regex]::Match($rawText, "(?m)^resourcePacks:([^\r\n]*)")
            }
            $parsed = $match.Groups[1].Value.Trim() | ConvertFrom-Json
            $arr = [System.Collections.Generic.List[string]]::new()
            $used = $false
            $missing = @($newPacks | Where-Object { $parsed -notcontains $_ })
            foreach ($x in $parsed) {
                if ($oldPacks -contains [string]$x) {
                    if (-not $used) { foreach ($p in $missing) { $arr.Add($p) } }
                    $used = $true
                } else { $arr.Add([string]$x) }
            }
            # No Pixlli pack in the list although we once turned it on: this player wants the plain textures.
            $turnedOff = -not $used -and (Test-Path -LiteralPath (Join-Path $Dir ".vyx-pixlli-enabled"))
            if (-not $used -and -not $turnedOff) { foreach ($p in $missing) { $arr.Add($p) } }
            $newJson = ConvertTo-VyxJsonArray $arr
            $outText = $rawText.Substring(0, $match.Groups[1].Index) + $newJson + $rawText.Substring($match.Groups[1].Index + $match.Groups[1].Length)
            if ($newJson -ne $match.Groups[1].Value.Trim()) {
                Write-TextAtomicUtf8NoBom -Path $optFile -Content $outText
                Write-Host "[Vyx-Craft] The new Vyx-Craft textures replace the Pixlli packs in options.txt."
            }
            [System.IO.File]::WriteAllText($texMarker, "1", $utf8NoBom)
        }
    } catch {
        Write-Host "[Vyx-Craft] Note: could not switch to the new textures ($($_.Exception.Message))."
    }

    # One-time C: Eclipse uses the occlusion maps of our textures, so that walls keep their depth in torch light.
    try {
        $reliefMarker = Join-Path $Dir ".vyx-relief-v1"
        $eclipse = Join-Path $Dir "shaderpacks\Eclipse-Shader-Unstable.zip.txt"
        if (-not (Test-Path -LiteralPath $reliefMarker)) {
            if (Test-Path -LiteralPath $eclipse) {
                $before = [System.IO.File]::ReadAllText($eclipse, $utf8NoBom)
                if ($before.Length -gt 0 -and [int]$before[0] -eq 0xFEFF) { $before = $before.Substring(1) }
                $eol = if ($before.Contains("`r`n")) { "`r`n" } else { "`n" }
                $after = [regex]::Replace($before, "(?m)^POM_DEPTH=0\.20[ \t]*(?=\r?$)", "POM_DEPTH=0.25")
                if (-not [regex]::IsMatch($after, "(?m)^MATERIAL_AO=")) {
                    if ($after.Length -gt 0 -and -not $after.EndsWith("`n")) { $after += $eol }
                    $after += "MATERIAL_AO=true" + $eol
                }
                if ($after -cne $before) {
                    Write-TextAtomicUtf8NoBom -Path $eclipse -Content $after
                    Write-Host "[Vyx-Craft] Turned on texture shading (Material Ambient Occlusion) in the Eclipse shader settings."
                }
            }
            [System.IO.File]::WriteAllText($reliefMarker, "1", $utf8NoBom)
        }
    } catch {
        Write-Host "[Vyx-Craft] Note: could not update the Eclipse shader settings ($($_.Exception.Message))."
    }

    # One-time D: everyone who has a shader selected moves to Vyx Shaders. Shaders that are turned off stay off.
    # Iris falls back to no shader when the selected file is missing, so wait until it is downloaded.
    try {
        $shaderMarker = Join-Path $Dir ".vyx-shaders-v1"
        $iris = Join-Path $Dir "config\iris.properties"
        if (-not (Test-Path -LiteralPath $shaderMarker) -and (Test-Path -LiteralPath $iris) -and (Test-Path -LiteralPath (Join-Path $Dir "shaderpacks\Vyx-Shaders.zip"))) {
            $before = [System.IO.File]::ReadAllText($iris, $utf8NoBom)
            if ($before.Length -gt 0 -and [int]$before[0] -eq 0xFEFF) { $before = $before.Substring(1) }
            $after = [regex]::Replace($before, "(?m)^shaderPack=[ \t]*[^\s][^\r\n]*", "shaderPack=Vyx-Shaders.zip")
            if ($after -cne $before) {
                Write-TextAtomicUtf8NoBom -Path $iris -Content $after
                Write-Host "[Vyx-Craft] Vyx Shaders is now your shader. Shift+O in the game picks another one."
            }
            [System.IO.File]::WriteAllText($shaderMarker, "1", $utf8NoBom)
        }
    } catch {
        Write-Host "[Vyx-Craft] Note: could not switch to Vyx Shaders ($($_.Exception.Message))."
    }

    # One-time B: Clean default keybinds migration (preserves user customizations, UTF-8 without BOM).
    # v2 adds the keys of the v0.1.3 mods. Players who already had v1 only get those.
    try {
        $kbMarker = Join-Path $Dir ".vyx-keybinds-v2"
        $hadV1 = Test-Path -LiteralPath (Join-Path $Dir ".vyx-keybinds-v1")
        $optFile = Join-Path $Dir "options.txt"
        if (-not (Test-Path -LiteralPath $kbMarker) -and (Test-Path -LiteralPath $optFile)) {
# BEGIN VYX-KEYBINDS-V1 TABLE
$keybindMigrationJson = @'
{"artifacts.key.charm_of_shrinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:SHIFT"},"artifacts.key.charm_of_sinking.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:CONTROL"},"artifacts.key.helium_flamingo.activate":{"orig":"key.keyboard.unknown","target":"key.keyboard.p:ALT"},"artifacts.key.night_vision_goggles.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:SHIFT"},"artifacts.key.scarf_of_invisibility.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:ALT"},"artifacts.key.universal_attractor.toggle":{"orig":"key.keyboard.unknown","target":"key.keyboard.u:CONTROL"},"create.keyinfo.toolbelt":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:ALT"},"create.keyinfo.toolmenu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.t:SHIFT"},"create_mobile_packages.keyinfo.open_player_networks_screen":{"orig":"key.keyboard.h","target":"key.keyboard.f8:SHIFT","v":2},"create_mobile_packages.keyinfo.open_portable_stock_ticker":{"orig":"key.keyboard.g","target":"key.keyboard.f8","v":2},"create_radar.key.binocular.use":{"orig":"key.keyboard.v","target":"key.keyboard.f9:ALT","v":2},"gui.xaero_enlarge_map":{"orig":"key.keyboard.z","target":"key.keyboard.m:ALT"},"gui.xaero_instant_waypoint":{"orig":"key.keyboard.keypad.add","target":"key.keyboard.n:SHIFT"},"gui.xaero_minimap_settings":{"orig":"key.keyboard.y","target":"key.keyboard.m:CONTROL"},"gui.xaero_new_waypoint":{"orig":"key.keyboard.b","target":"key.keyboard.n"},"gui.xaero_open_settings":{"orig":"key.keyboard.right.bracket","target":"key.keyboard.n:CONTROL"},"gui.xaero_waypoints_key":{"orig":"key.keyboard.u","target":"key.keyboard.m:SHIFT"},"iris.keybind.reload":{"orig":"key.keyboard.r","target":"key.keyboard.o:ALT"},"iris.keybind.shaderPackSelection":{"orig":"key.keyboard.o","target":"key.keyboard.o:SHIFT"},"iris.keybind.toggleShaders":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.o:CONTROL"},"justzoom.keybinds.keybind.open_options":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"justzoom.keybinds.keybind.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.c"},"key.ad_astra.toggle_suit_flight":{"orig":"key.keyboard.v","target":"key.keyboard.grave.accent:CONTROL","v":2},"key.ae2.wireless_terminal":{"orig":"key.keyboard.unknown","target":"key.keyboard.o"},"key.aero_cam_sync.toggle":{"orig":"key.keyboard.i","target":"key.keyboard.f9:CONTROL","v":2},"key.aether.invisibility_toggle.desc":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.aether.open_accessories.desc":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.apotheosis.toggle_radial_mining":{"orig":"key.keyboard.o:CONTROL","target":"key.keyboard.k:ALT"},"key.ars_nouveau.head_curio_hotkey":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.ars_nouveau.open_book":{"orig":"key.keyboard.c","target":"key.keyboard.right.bracket"},"key.ars_nouveau.previous_slot":{"orig":"key.keyboard.z","target":"key.keyboard.left.bracket"},"key.ars_nouveau.selection_hud":{"orig":"key.keyboard.v","target":"key.keyboard.semicolon"},"key.block_factorys_bosses.dodge_roll":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"key.cataclysm.ability":{"orig":"key.keyboard.v","target":"key.keyboard.z"},"key.cataclysm.boots_ability":{"orig":"key.keyboard.v","target":"key.keyboard.comma"},"key.cataclysm.chestplate_ability":{"orig":"key.keyboard.y","target":"key.keyboard.apostrophe"},"key.cataclysm.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.createbigcannons.pitch_mode":{"orig":"key.keyboard.c","target":"key.keyboard.r","v":2},"key.createrailwaysnavigator.route_overlay_options":{"orig":"key.keyboard.r","target":"key.keyboard.unknown","v":2},"key.deep_aether.slider_eye_ability":{"orig":"key.keyboard.left.alt","target":"key.keyboard.c:ALT"},"key.deep_aether.stratus_dash_ability.desc":{"orig":"key.keyboard.r","target":"key.keyboard.z"},"key.deep_aether.toggle_skyjade_transparency":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.deeperdarker.boost":{"orig":"key.keyboard.b","target":"key.keyboard.z"},"key.deeperdarker.transmit":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.draconicevolution.place_item":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.draconicevolution.toggle_flight":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:SHIFT"},"key.draconicevolution.toggle_magnet":{"orig":"key.keyboard.unknown","target":"key.keyboard.y:CONTROL"},"key.draconicevolution.tool_config":{"orig":"key.keyboard.c","target":"key.keyboard.y"},"key.draconicevolution.tool_modules":{"orig":"key.keyboard.c:SHIFT","target":"key.keyboard.y:ALT"},"key.dungeonconfig.open":{"orig":"key.keyboard.k","target":"key.keyboard.unknown"},"key.enderio.toggle_magnet":{"orig":"key.keyboard.m","target":"key.keyboard.grave.accent:SHIFT","v":2},"key.enderio.travel_staff":{"orig":"key.keyboard.g","target":"key.keyboard.grave.accent:ALT","v":2},"key.evilcraft.exaltedCrafting":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.evilcraft.fart":{"orig":"key.keyboard.p","target":"key.keyboard.unknown"},"key.fieldguide.open":{"orig":"key.keyboard.b","target":"key.keyboard.unknown"},"key.ftbchunks.claim_manager":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:CONTROL"},"key.ftbchunks.map":{"orig":"key.keyboard.m","target":"key.keyboard.unknown"},"key.ftbquests.cycle_pinned_tracker":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:ALT"},"key.ftbquests.quests":{"orig":"key.keyboard.unknown","target":"key.keyboard.j"},"key.ftbteams.open_gui":{"orig":"key.keyboard.unknown","target":"key.keyboard.j:SHIFT"},"key.goety.activate_curio":{"orig":"key.keyboard.g","target":"key.keyboard.period:ALT","v":2},"key.goety.bag":{"orig":"key.keyboard.c","target":"key.keyboard.period:CONTROL","v":2},"key.goety.ceaseFire":{"orig":"key.keyboard.b","target":"key.keyboard.slash:ALT","v":2},"key.goety.dismiss":{"orig":"key.keyboard.keypad.decimal","target":"key.keyboard.slash:SHIFT","v":2},"key.goety.focusCircle":{"orig":"key.keyboard.x","target":"key.keyboard.period","v":2},"key.goety.lich.laugh":{"orig":"key.keyboard.k","target":"key.keyboard.unknown","v":2},"key.goety.lich.lichForm":{"orig":"key.keyboard.n","target":"key.keyboard.minus:ALT","v":2},"key.goety.lich.magnet":{"orig":"key.keyboard.r","target":"key.keyboard.minus:CONTROL","v":2},"key.goety.lich.nightVision":{"orig":"key.keyboard.m","target":"key.keyboard.minus:SHIFT","v":2},"key.goety.mount.freeRoam":{"orig":"key.keyboard.h","target":"key.keyboard.unknown","v":2},"key.goety.wand":{"orig":"key.keyboard.z","target":"key.keyboard.period:SHIFT","v":2},"key.goety.witch.brewBag":{"orig":"key.keyboard.h","target":"key.keyboard.unknown","v":2},"key.goety.witch.brewCircle":{"orig":"key.keyboard.j","target":"key.keyboard.slash:CONTROL","v":2},"key.goety.witch.extractPotions":{"orig":"key.keyboard.g","target":"key.keyboard.unknown","v":2},"key.goety.witch.robe":{"orig":"key.keyboard.v","target":"key.keyboard.unknown","v":2},"key.hexerei.book_hovering_recipe":{"orig":"key.keyboard.r","target":"key.keyboard.unknown","v":2},"key.hexerei.book_hovering_uses":{"orig":"key.keyboard.u","target":"key.keyboard.unknown","v":2},"key.hexerei.broomActivate":{"orig":"key.keyboard.g","target":"key.keyboard.r","v":2},"key.hexerei.glasses_zoom":{"orig":"key.keyboard.z","target":"key.keyboard.unknown","v":2},"key.hostilenetworks.open_deep_learner":{"orig":"key.keyboard.u","target":"key.keyboard.h:SHIFT"},"key.immersiveengineering.chemthrowerSwitch":{"orig":"key.keyboard.unknown","target":"key.keyboard.f10:CONTROL","v":2},"key.irons_spellbooks.spell_quick_cast_1":{"orig":"key.keyboard.unknown","target":"key.keyboard.1:ALT"},"key.irons_spellbooks.spell_quick_cast_2":{"orig":"key.keyboard.unknown","target":"key.keyboard.2:ALT"},"key.irons_spellbooks.spell_quick_cast_3":{"orig":"key.keyboard.unknown","target":"key.keyboard.3:ALT"},"key.irons_spellbooks.spell_quick_cast_4":{"orig":"key.keyboard.unknown","target":"key.keyboard.4:ALT"},"key.irons_spellbooks.spell_quick_cast_5":{"orig":"key.keyboard.unknown","target":"key.keyboard.5:ALT"},"key.irons_spellbooks.spell_wheel":{"orig":"key.keyboard.r","target":"key.keyboard.v:ALT"},"key.kubejs.kubedex":{"orig":"key.keyboard.keypad.subtract","target":"key.keyboard.unknown"},"key.l2mods.swap":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.l2mods.wheel":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.legendary_monsters.fiery_boots_ability":{"orig":"key.keyboard.x","target":"key.keyboard.x:ALT"},"key.legendary_monsters.helmet_ability":{"orig":"key.keyboard.c","target":"key.keyboard.z"},"key.legendary_monsters.mossy_chestplate_ability":{"orig":"key.keyboard.r","target":"key.keyboard.z:ALT"},"key.legendary_monsters.roar_ability":{"orig":"key.keyboard.r","target":"key.keyboard.unknown"},"key.mekanism.chest_mode":{"orig":"key.keyboard.g","target":"key.keyboard.i:CONTROL"},"key.mekanism.feet_mode":{"orig":"key.keyboard.b","target":"key.keyboard.l:CONTROL"},"key.mekanism.head_mode":{"orig":"key.keyboard.v","target":"key.keyboard.i:SHIFT"},"key.mekanism.key_hud":{"orig":"key.keyboard.h","target":"key.keyboard.h:CONTROL"},"key.mekanism.legs_mode":{"orig":"key.keyboard.j","target":"key.keyboard.l:SHIFT"},"key.mekanism.mode":{"orig":"key.keyboard.n","target":"key.keyboard.i"},"key.mekanism.module_tweaker":{"orig":"key.keyboard.backslash","target":"key.keyboard.i:ALT"},"key.mekanismadditions.voice":{"orig":"key.keyboard.u","target":"key.keyboard.unknown","v":2},"key.mekanismcurios.portableteleporter":{"orig":"key.keyboard.u","target":"key.keyboard.equal:SHIFT","v":2},"key.mekanismcurios.protableqio":{"orig":"key.keyboard.y","target":"key.keyboard.equal:CONTROL","v":2},"key.mekanismcurios.quickteleport":{"orig":"key.keyboard.i","target":"key.keyboard.equal:ALT","v":2},"key.neovitae.edit_hud":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.neovitae.lex_mode":{"orig":"key.keyboard.period","target":"key.keyboard.unknown"},"key.occultism.backpack":{"orig":"key.keyboard.b","target":"key.keyboard.b:CONTROL"},"key.occultism.ender_bag":{"orig":"key.keyboard.v","target":"key.keyboard.b:ALT"},"key.occultism.storage_remote":{"orig":"key.keyboard.n","target":"key.keyboard.n:ALT"},"key.oracle_index.open":{"orig":"key.keyboard.h","target":"key.keyboard.h:ALT"},"key.oritech.augment_screen":{"orig":"key.keyboard.g","target":"key.keyboard.backslash"},"key.relics.active_abilities_list":{"orig":"key.keyboard.left.alt","target":"key.keyboard.u"},"key.shouldersurfing.free_look":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f:ALT"},"key.shouldersurfing.swap_shoulder":{"orig":"key.keyboard.u","target":"key.keyboard.l:ALT"},"key.simplyswords.mainhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g"},"key.simplyswords.offhand_ability":{"orig":"key.keyboard.unknown","target":"key.keyboard.g:ALT"},"key.simplytooltips.capture_gif":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.inventory_interaction":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_1":{"orig":"key.keyboard.z:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.toggle_upgrade_2":{"orig":"key.keyboard.x:ALT","target":"key.keyboard.unknown"},"key.sophisticatedbackpacks.tool_swap":{"orig":"key.keyboard.unknown","target":"key.keyboard.b:SHIFT"},"key.spartan_weaponry_unofficial.access_quiver":{"orig":"key.keyboard.i","target":"key.keyboard.unknown"},"key.species.disguise_action":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.stellaris.freeze_planet_menu":{"orig":"key.keyboard.x","target":"key.keyboard.unknown"},"key.stellaris.jetsuit_mode":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.stellaris.tablet_info":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.change_focus":{"orig":"key.keyboard.f","target":"key.keyboard.unknown"},"key.thaumaturge.misc_toggle":{"orig":"key.keyboard.g","target":"key.keyboard.unknown"},"key.thaumaturge.thaumonomicon":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"},"key.thaumaturge.toggle_hover":{"orig":"key.keyboard.h","target":"key.keyboard.unknown"},"key.tracks.open_tuning":{"orig":"key.keyboard.j","target":"key.keyboard.f9:SHIFT","v":2},"key.twilightforest.item_display_map_cycle":{"orig":"key.keyboard.c","target":"key.keyboard.unknown"},"key.twilightforest.swap_hotbar":{"orig":"key.keyboard.v","target":"key.keyboard.unknown"},"key.twilightforest.zoom":{"orig":"key.keyboard.z","target":"key.keyboard.unknown"},"keys.vampirism.action":{"orig":"key.keyboard.r","target":"key.keyboard.r:ALT","v":2},"keys.vampirism.action1":{"orig":"key.keyboard.1:ALT","target":"key.keyboard.6:ALT","v":2},"keys.vampirism.action2":{"orig":"key.keyboard.2:ALT","target":"key.keyboard.7:ALT","v":2},"keys.vampirism.action3":{"orig":"key.keyboard.3:ALT","target":"key.keyboard.8:ALT","v":2},"keys.vampirism.minion_task":{"orig":"key.keyboard.unknown","target":"key.keyboard.9:ALT","v":2},"keys.vampirism.select_ammo":{"orig":"key.keyboard.c","target":"key.keyboard.0:ALT","v":2},"keys.vampirism.select_skills":{"orig":"key.keyboard.p","target":"key.keyboard.0:SHIFT","v":2},"keys.vampirism.skill_screen":{"orig":"key.keyboard.unknown","target":"key.keyboard.0:CONTROL","v":2},"keys.vampirism.suck":{"orig":"key.keyboard.v","target":"key.keyboard.q:ALT","v":2},"keys.vampirism.vision":{"orig":"key.keyboard.n","target":"key.keyboard.e:ALT","v":2},"keys.werewolves.bite":{"orig":"key.keyboard.v","target":"key.keyboard.q:ALT","v":2},"keys.werewolves.leap":{"orig":"key.keyboard.left.control","target":"key.keyboard.e:ALT","v":2},"placebo.toggleTrails":{"orig":"key.keyboard.keypad.9","target":"key.keyboard.unknown"},"placebo.toggleWings":{"orig":"key.keyboard.keypad.8","target":"key.keyboard.unknown"},"pneumaticcraft.armor.options":{"orig":"key.keyboard.u","target":"key.keyboard.f6","v":2},"pneumaticcraft.boots.kick":{"orig":"key.keyboard.x:CONTROL","target":"key.keyboard.0","v":2},"pneumaticcraft.chestplate.launcher":{"orig":"key.keyboard.c:CONTROL","target":"key.keyboard.f6:ALT","v":2},"pneumaticcraft.helmet.debugging.drone":{"orig":"key.keyboard.y","target":"key.keyboard.f6:CONTROL","v":2},"pneumaticcraft.helmet.hack":{"orig":"key.keyboard.h","target":"key.keyboard.f6:SHIFT","v":2},"railways.keyinfo.bogey_menu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f12","v":2},"railways.keyinfo.cycle_menu":{"orig":"key.keyboard.left.alt","target":"key.keyboard.f12","v":2},"simulated.keyinfo.rotate_mode":{"orig":"key.keyboard.tab","target":"key.keyboard.f9","v":2},"tombstone.message.knowledge_of_death":{"orig":"key.keyboard.unknown","target":"key.keyboard.k:SHIFT"},"treechop.key.open_settings_overlay":{"orig":"key.keyboard.n","target":"key.keyboard.unknown"}}
'@
# END VYX-KEYBINDS-V1 TABLE
            $migObj = $keybindMigrationJson | ConvertFrom-Json
            $migMap = @{}
            foreach ($prop in $migObj.PSObject.Properties) {
                $migMap[$prop.Name] = $prop.Value
            }

            $rawText = [System.IO.File]::ReadAllText($optFile, $utf8NoBom)
            if ($rawText.Length -gt 0 -and [int]$rawText[0] -eq 0xFEFF) {
                $rawText = $rawText.Substring(1)
            }
            $eol = if ($rawText.Contains("`r`n")) { "`r`n" } else { "`n" }
            $hasTrailing = $rawText.EndsWith("`n")
            $lines = [System.Collections.Generic.List[string]]::new()
            foreach ($ln in ($rawText -split "`r?`n")) { $lines.Add($ln) }
            if ($hasTrailing -and $lines.Count -gt 0 -and $lines[$lines.Count - 1] -eq "") {
                $lines.RemoveAt($lines.Count - 1)
            }

            $migratedCount = 0
            for ($i = 0; $i -lt $lines.Count; $i++) {
                $ln = $lines[$i]
                if ($ln.StartsWith("key_")) {
                    $colonIdx = $ln.IndexOf(":")
                    if ($colonIdx -gt 4) {
                        $kid = $ln.Substring(4, $colonIdx - 4)
                        if ($migMap.ContainsKey($kid)) {
                            $curVal = $ln.Substring($colonIdx + 1)
                            $entry = $migMap[$kid]
                            if ($curVal -eq $entry.orig -and (-not $hadV1 -or $entry.v -eq 2)) {
                                $lines[$i] = "key_" + $kid + ":" + $entry.target
                                $migratedCount++
                            }
                        }
                    }
                }
            }

            $backupFile = Join-Path $Dir "options.txt.vyx-keybinds-backup"
            if (-not (Test-Path -LiteralPath $backupFile)) {
                Copy-Item -LiteralPath $optFile -Destination $backupFile -Force
            }
            if ($migratedCount -gt 0) {
                $outText = [string]::Join($eol, $lines) + $(if ($hasTrailing) { $eol } else { "" })
                Write-TextAtomicUtf8NoBom -Path $optFile -Content $outText
                Write-Host "[Vyx-Craft] Migrated $migratedCount default keybinds in options.txt (backup: options.txt.vyx-keybinds-backup)."
            }
            [System.IO.File]::WriteAllText($kbMarker, "1", $utf8NoBom)
        }
    } catch {
        Write-Host "[Vyx-Craft] Note: keybind migration skipped ($($_.Exception.Message))."
    }
}

$shaUrl = "$BaseUrl/client-manifest.sha256"
$manifestUrl = "$BaseUrl/client-manifest.json"
$localShaFile = Join-Path $TargetDir ".vyx-client-manifest.sha256"
$stateFile = Join-Path $TargetDir ".vyx-sync-manifest.json"
$tmpFile = Join-Path $TargetDir ".vyx-download.tmp"

# 1. Fast online hash check (never block offline play if GitHub is unreachable)
try {
    $remoteSha = (Invoke-WebRequest -Uri $shaUrl -UseBasicParsing -TimeoutSec 6 -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }).Content.Trim().ToLower()
} catch {
    Write-Host "[Vyx-Craft] Offline or GitHub unreachable ($($_.Exception.Message)) — launching with existing files."
    Invoke-VyxOneTimeMigrations -Dir $TargetDir
    exit 0
}

if (-not ($remoteSha -match '^[0-9a-f]{64}$')) {
    Write-Host "[Vyx-Craft] Unexpected manifest hash response — skipping update."
    Invoke-VyxOneTimeMigrations -Dir $TargetDir
    exit 0
}

if (Test-Path -LiteralPath $localShaFile) {
    $localSha = (Get-Content -LiteralPath $localShaFile -Raw).Trim().ToLower()
    if ($localSha -eq $remoteSha) {
        Write-Host "[Vyx-Craft] Up to date ($($remoteSha.Substring(0,8))) — launching!"
        Invoke-VyxOneTimeMigrations -Dir $TargetDir
        exit 0
    }
}

Write-Host "[Vyx-Craft] Update detected ($($remoteSha.Substring(0,8))) — fetching manifest..."
try {
    $tmpManifest = Join-Path ([System.IO.Path]::GetTempPath()) ("vyx-manifest-" + [System.Guid]::NewGuid().ToString("N") + ".json")
    Invoke-WebRequest -Uri $manifestUrl -OutFile $tmpManifest -UseBasicParsing -TimeoutSec 20 -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }
    # The .sha256 was fetched moments earlier: if a new manifest was pushed in between, the bytes
    # just downloaded may not match it. Hash the file itself and refuse to record a mismatch.
    $manifestSha = (Get-FileHash -LiteralPath $tmpManifest -Algorithm SHA256).Hash.ToLower()
    if ($manifestSha -ne $remoteSha) { throw "manifest changed while downloading; will retry next launch" }
    $manifestText = [System.IO.File]::ReadAllText($tmpManifest, $utf8NoBom)
    Remove-Item -LiteralPath $tmpManifest -Force -ErrorAction SilentlyContinue
    $manifest = $manifestText | ConvertFrom-Json
} catch {
    Write-Host "[Vyx-Craft] Failed to fetch client manifest ($($_.Exception.Message)) — launching with existing files."
    Invoke-VyxOneTimeMigrations -Dir $TargetDir
    exit 0
}

$prevManaged = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)
$prevOverrideHashes = @{}
if (Test-Path -LiteralPath $stateFile) {
    try {
        $prev = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        foreach ($f in $prev.files) { $null = $prevManaged.Add($f) }
        if ($null -ne $prev.overrideHashes) {
            foreach ($prop in $prev.overrideHashes.PSObject.Properties) {
                $prevOverrideHashes[$prop.Name] = ([string]$prop.Value).ToLower()
            }
        }
    } catch {}
}
$currentManaged = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)

# 2. Sync mods, shaders, and resource packs (SHA-1 verified, bracket-safe)
$dlCount = 0
$skipCount = 0
$failCount = 0
foreach ($item in $manifest.files) {
    if (-not (Test-VyxSafeRelPath -Rel $item.path -BaseDir $TargetDir)) {
        Write-Host "[Vyx-Craft] WARNING: skipping file with unsafe path in manifest: $($item.path)"
        $failCount++
        continue
    }
    $null = $currentManaged.Add($item.path)
    $relWin = $item.path -replace '/', '\'
    $dest = Join-Path $TargetDir $relWin
    $destParent = Split-Path -Parent $dest
    if (-not (Test-Path -LiteralPath $destParent)) {
        New-Item -ItemType Directory -Force -Path $destParent | Out-Null
    }
    $need = $true
    if (Test-Path -LiteralPath $dest) {
        $existingSha1 = (Get-FileHash -LiteralPath $dest -Algorithm SHA1).Hash.ToLower()
        if ($existingSha1 -eq $item.sha1.ToLower()) {
            $need = $false
            $skipCount++
        }
    }
    if ($need) {
        Write-Host ("[Vyx-Craft] Downloading {0}" -f $item.path)
        if (Get-VyxVerifiedFile -Url $item.url -Dest $dest -Tmp $tmpFile -Algorithm SHA1 -Hash $item.sha1 -Label $item.path) { $dlCount++ } else { $failCount++ }
    }
}

# 3. Sync configs, quests, KubeJS scripts, and self-updater (SHA-256 verified)
$ovCount = 0
$ovSkip = 0
$newOverrideHashes = @{}
foreach ($ov in $manifest.overrides) {
    if (-not (Test-VyxSafeRelPath -Rel $ov.path -BaseDir $TargetDir)) {
        Write-Host "[Vyx-Craft] WARNING: skipping override with unsafe path in manifest: $($ov.path)"
        $failCount++
        continue
    }
    $null = $currentManaged.Add($ov.path)
    # "keep" files left the pack: never downloaded again, never deleted where they exist.
    if ($ov.keep) { $ovSkip++; continue }
    $relWin = $ov.path -replace '/', '\'
    $dest = Join-Path $TargetDir $relWin
    $destParent = Split-Path -Parent $dest
    if (-not (Test-Path -LiteralPath $destParent)) {
        New-Item -ItemType Directory -Force -Path $destParent | Out-Null
    }
    $existingSha256 = $null
    if (Test-Path -LiteralPath $dest) {
        # "once" files hold the player's own preferences (shaders, map, video): only written when missing.
        if ($ov.once) { $ovSkip++; continue }
        $existingSha256 = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
        if ($existingSha256 -eq $ov.sha256.ToLower()) {
            $newOverrideHashes[$ov.path] = $ov.sha256.ToLower()
            $ovSkip++
            continue
        }
    }
    # Back up before overwriting when the player changed the file since we wrote it,
    # or when we have no record of writing it. Unchanged pack files need no backup.
    $backupPath = ""
    if ($null -ne $existingSha256) {
        $prevHash = $prevOverrideHashes[$ov.path]
        if ($null -eq $prevHash -or $prevHash -ne $existingSha256) {
            $backupPath = ($dest + ".vyx-bak")
        }
    }
    if (Get-VyxVerifiedFile -Url $ov.url -Dest $dest -Tmp $tmpFile -Algorithm SHA256 -Hash $ov.sha256 -Label $ov.path -BackupPath $backupPath) {
        $newOverrideHashes[$ov.path] = $ov.sha256.ToLower()
        $ovCount++
    } else {
        $failCount++
        $prevHash2 = $prevOverrideHashes[$ov.path]
        if ($null -ne $prevHash2) { $newOverrideHashes[$ov.path] = $prevHash2 }
    }
}

# 4. Remove retired pack-managed files (never touches user-added mods, saves, options.txt, or waypoints).
# A file that cannot be deleted counts as a failure and stays in the written state, so the
# next launch retries it instead of losing track of it.
$rmCount = 0
$failedDeletes = New-Object System.Collections.Generic.List[string]
$deleteSet = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)
foreach ($oldRel in $prevManaged) {
    if (-not $currentManaged.Contains($oldRel)) { $null = $deleteSet.Add([string]$oldRel) }
}
foreach ($rq in @($manifest.retired | Where-Object { $_ })) {
    $rqKey = [string]$rq
    if (-not $currentManaged.Contains($rqKey)) { $null = $deleteSet.Add($rqKey) }
}
foreach ($delRel in $deleteSet) {
    if (-not (Test-VyxSafeRelPath -Rel $delRel -BaseDir $TargetDir)) {
        # Not a retry case: it can never succeed, so forget it instead of failing every launch.
        Write-Host "[Vyx-Craft] WARNING: refusing to delete unsafe path from manifest: $delRel"
        continue
    }
    $delPath = Join-Path $TargetDir ($delRel -replace '/', '\')
    if (Test-Path -LiteralPath $delPath) {
        try {
            Remove-Item -LiteralPath $delPath -Force -ErrorAction Stop
        } catch {
            Write-Host "[Vyx-Craft] WARNING: could not delete retired file $delRel ($($_.Exception.Message))."
        }
        if (Test-Path -LiteralPath $delPath) {
            $failCount++
            $failedDeletes.Add($delRel)
        } else {
            $rmCount++
        }
    }
}

# 5. Run one-time migrations (textures + keybinds)
Invoke-VyxOneTimeMigrations -Dir $TargetDir

# 6. Record synced manifest state (files that failed to delete stay tracked for a retry)
$stateFilesSet = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)
foreach ($cf in $currentManaged) { $null = $stateFilesSet.Add($cf) }
foreach ($fd in $failedDeletes) { $null = $stateFilesSet.Add($fd) }
$sortedFiles = @($stateFilesSet | Sort-Object)
$hashParts = New-Object System.Collections.Generic.List[string]
foreach ($hk in @($newOverrideHashes.Keys | Sort-Object)) {
    $ek = ([string]$hk).Replace('\', '\\').Replace('"', '\"')
    $ev = ([string]$newOverrideHashes[$hk]).Replace('\', '\\').Replace('"', '\"')
    $hashParts.Add('"' + $ek + '":"' + $ev + '"')
}
$stateJson = '{"files":' + (ConvertTo-VyxJsonArray $sortedFiles) + ',"overrideHashes":{' + ($hashParts -join ",") + "}}`n"
Write-TextAtomicUtf8NoBom -Path $stateFile -Content $stateJson
if ($failCount -gt 0) {
    Write-Host "[Vyx-Craft] $failCount file(s) could not be updated — will retry next launch."
} else {
    [System.IO.File]::WriteAllText($localShaFile, $remoteSha, $utf8NoBom)
}

Write-Host "[Vyx-Craft] Synced v$($manifest.version): $dlCount mods/packs downloaded ($skipCount unchanged), $ovCount configs/scripts updated ($ovSkip unchanged), $rmCount retired removed."
exit 0
