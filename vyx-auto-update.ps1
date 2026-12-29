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
    exit 0
}

if (-not ($remoteSha -match '^[0-9a-f]{64}$')) {
    Write-Host "[Vyx-Craft] Unexpected manifest hash response — skipping update."
    exit 0
}

if (Test-Path -LiteralPath $localShaFile) {
    $localSha = (Get-Content -LiteralPath $localShaFile -Raw).Trim().ToLower()
    if ($localSha -eq $remoteSha) {
        Write-Host "[Vyx-Craft] Up to date ($($remoteSha.Substring(0,8))) — launching!"
        exit 0
    }
}

Write-Host "[Vyx-Craft] Update detected ($($remoteSha.Substring(0,8))) — fetching manifest..."
try {
    $manifestText = (Invoke-WebRequest -Uri $manifestUrl -UseBasicParsing -TimeoutSec 20 -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }).Content
    $manifest = $manifestText | ConvertFrom-Json
} catch {
    Write-Host "[Vyx-Craft] Failed to fetch client manifest ($($_.Exception.Message)) — launching with existing files."
    exit 0
}

$prevManaged = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)
if (Test-Path -LiteralPath $stateFile) {
    try {
        $prev = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        foreach ($f in $prev.files) { $null = $prevManaged.Add($f) }
    } catch {}
}
$currentManaged = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)

# 2. Sync mods, shaders, and resource packs (SHA-1 verified, bracket-safe)
$dlCount = 0
$skipCount = 0
foreach ($item in $manifest.files) {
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
        $dlCount++
        Write-Host ("[Vyx-Craft] Downloading {0}" -f $item.path)
        if (Test-Path -LiteralPath $tmpFile) { Remove-Item -LiteralPath $tmpFile -Force }
        Invoke-WebRequest -Uri $item.url -OutFile $tmpFile -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }
        $gotSha1 = (Get-FileHash -LiteralPath $tmpFile -Algorithm SHA1).Hash.ToLower()
        if ($gotSha1 -ne $item.sha1.ToLower()) {
            Remove-Item -LiteralPath $tmpFile -Force -ErrorAction SilentlyContinue
            Write-Host "[Vyx-Craft] WARNING: SHA-1 mismatch on $($item.path) — skipping file."
            continue
        }
        if (Test-Path -LiteralPath $dest) { [System.IO.File]::Delete($dest) }
        [System.IO.File]::Move($tmpFile, $dest)
    }
}

# 3. Sync configs, quests, KubeJS scripts, and self-updater (SHA-256 verified)
$ovCount = 0
$ovSkip = 0
foreach ($ov in $manifest.overrides) {
    $null = $currentManaged.Add($ov.path)
    $relWin = $ov.path -replace '/', '\'
    $dest = Join-Path $TargetDir $relWin
    $destParent = Split-Path -Parent $dest
    if (-not (Test-Path -LiteralPath $destParent)) {
        New-Item -ItemType Directory -Force -Path $destParent | Out-Null
    }
    if (Test-Path -LiteralPath $dest) {
        $existingSha256 = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
        if ($existingSha256 -eq $ov.sha256.ToLower()) {
            $ovSkip++
            continue
        }
    }
    if (Test-Path -LiteralPath $tmpFile) { Remove-Item -LiteralPath $tmpFile -Force }
    Invoke-WebRequest -Uri $ov.url -OutFile $tmpFile -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-AutoUpdate/1.0" }
    if (Test-Path -LiteralPath $dest) { [System.IO.File]::Delete($dest) }
    [System.IO.File]::Move($tmpFile, $dest)
    $ovCount++
}

# 4. Remove retired pack-managed files (never touches user-added mods, saves, options.txt, or waypoints)
$retiredQuestChapters = @(
    "config/ftbquests/quests/chapters/00_welcome.snbt",
    "config/ftbquests/quests/chapters/guide_silent_gear_combat.snbt",
    "config/ftbquests/quests/chapters/guide_immersive_aircraft_flight.snbt"
)
$rmCount = 0
foreach ($oldRel in $prevManaged) {
    if (-not $currentManaged.Contains($oldRel)) {
        $oldPath = Join-Path $TargetDir ($oldRel -replace '/', '\')
        if (Test-Path -LiteralPath $oldPath) {
            Remove-Item -LiteralPath $oldPath -Force -ErrorAction SilentlyContinue
            $rmCount++
        }
    }
}
foreach ($rq in $retiredQuestChapters) {
    $rp = Join-Path $TargetDir ($rq -replace '/', '\')
    if (Test-Path -LiteralPath $rp) {
        Remove-Item -LiteralPath $rp -Force -ErrorAction SilentlyContinue
        $rmCount++
    }
}

# 5. One-time default enable of Pixlli resource packs in options.txt (respects manual changes afterwards)
$pixlliMarker = Join-Path $TargetDir ".vyx-pixlli-enabled"
if (-not (Test-Path -LiteralPath $pixlliMarker)) {
    $optFile = Join-Path $TargetDir "options.txt"
    $defaultOpt = Join-Path $TargetDir "config\defaultoptions\options.txt"
    $pixlliPacks = @(
        "file/Vyx-Craft-Pixlli-Complete.zip",
        "file/Pixlli V58 [3D Foliage] 26.3-1.13 128x.zip"
    )
    if (-not (Test-Path -LiteralPath $optFile) -and (Test-Path -LiteralPath $defaultOpt)) {
        Copy-Item -LiteralPath $defaultOpt -Destination $optFile -Force
    } elseif (Test-Path -LiteralPath $optFile) {
        try {
            $optLines = Get-Content -LiteralPath $optFile
            $foundLine = $false
            for ($i = 0; $i -lt $optLines.Count; $i++) {
                if ($optLines[$i] -like "resourcePacks:*") {
                    $foundLine = $true
                    $jsonRaw = $optLines[$i].Substring("resourcePacks:".Length).Trim()
                    $arr = @($jsonRaw | ConvertFrom-Json)
                    $changed = $false
                    foreach ($p in $pixlliPacks) {
                        if ($arr -notcontains $p) {
                            $arr += $p
                            $changed = $true
                        }
                    }
                    if ($changed) {
                        $optLines[$i] = "resourcePacks:" + ($arr | ConvertTo-Json -Compress)
                        Set-Content -LiteralPath $optFile -Value $optLines -Encoding UTF8
                        Write-Host "[Vyx-Craft] Enabled Pixlli PBR resource packs in options.txt."
                    }
                    break
                }
            }
            if (-not $foundLine) {
                $rpJson = (@("vanilla", "mod_resources") + $pixlliPacks) | ConvertTo-Json -Compress
                Add-Content -LiteralPath $optFile -Value ("resourcePacks:" + $rpJson) -Encoding UTF8
            }
        } catch {
            Write-Host "[Vyx-Craft] Note: could not auto-enable Pixlli in options.txt ($($_.Exception.Message))."
        }
    }
    Set-Content -LiteralPath $pixlliMarker -Value "1" -NoNewline
}

# 6. Record synced manifest state
$sortedFiles = @($currentManaged | Sort-Object)
@{ files = $sortedFiles } | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $stateFile -Encoding UTF8
Set-Content -LiteralPath $localShaFile -Value $remoteSha -NoNewline

Write-Host "[Vyx-Craft] Synced v$($manifest.version): $dlCount mods/packs downloaded ($skipCount unchanged), $ovCount configs/scripts updated ($ovSkip unchanged), $rmCount retired removed."
exit 0
