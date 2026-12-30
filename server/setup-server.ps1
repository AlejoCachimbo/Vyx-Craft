# Vyx-Craft Dedicated Server Installer & Updater (Windows PowerShell)
# - Auto-detects Java 21+ (even when PATH points to Java 17!) and wires run.bat to it
# - Installs the exact NeoForge server version (21.1.269)
# - Downloads ALL server-side Modrinth AND CurseForge mods directly with SHA-1 verification
# - Syncs server configs, defaultconfigs, and KubeJS scripts with SHA-256 verification
#
# Usage:
#   Double-click install-server.bat   (recommended!)
#   OR: powershell -ExecutionPolicy Bypass -File .\setup-server.ps1 [-TargetDir "."]

param(
    [string]$TargetDir = "",
    [string]$ManifestUrl = "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/server/server-manifest.json",
    [switch]$UpdateFromGitHub
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir

if (-not $TargetDir) {
    if (Test-Path (Join-Path $ScriptDir "server-manifest.json")) {
        $TargetDir = $ScriptDir
    } else {
        $TargetDir = Join-Path $PWD "vyx-server"
    }
}

$TargetDir = $TargetDir.Trim().Trim('"').TrimEnd('\')
New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
$TargetDir = (Resolve-Path $TargetDir).Path

# 1. Auto-locate Java 21+ (even if system PATH has Java 17 first!)
function Get-JavaMajor([string]$JavaExe) {
    try {
        $oldErr = $ErrorActionPreference
        $ErrorActionPreference = "Continue"
        $out = & $JavaExe -version 2>&1 | Select-Object -First 1
        $ErrorActionPreference = $oldErr
        if ($out -and $out.ToString() -match '"(\d+)') {
            return [int]$Matches[1]
        }
    } catch {}
    return 0
}

function Find-Java21 {
    $candidates = New-Object System.Collections.Generic.List[string]
    $onPath = Get-Command java -ErrorAction SilentlyContinue
    if ($onPath) { $candidates.Add($onPath.Source) }

    $searchRoots = @(
        "C:\Program Files\Java",
        "C:\Program Files\Microsoft",
        "C:\Program Files\Eclipse Adoptium",
        "C:\Program Files\Zulu",
        "C:\Program Files\Temurin",
        (Join-Path $env:APPDATA "PrismLauncher\java")
    )
    foreach ($root in $searchRoots) {
        if (Test-Path $root) {
            Get-ChildItem -Path $root -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object {
                $exe = Join-Path $_.FullName "bin\java.exe"
                if (Test-Path $exe) { $candidates.Add($exe) }
            }
        }
    }

    foreach ($c in ($candidates | Select-Object -Unique)) {
        $maj = Get-JavaMajor $c
        if ($maj -ge 21) {
            return @{ Path = $c; Major = $maj }
        }
    }
    return $null
}

$javaInfo = Find-Java21
if (-not $javaInfo) {
    throw "Java 21+ not found! Install Java 21 (Temurin/Microsoft/Oracle JDK 21) and re-run install-server.bat."
}
$JavaExe = $javaInfo.Path
Write-Host "==> Using Java $($javaInfo.Major): $JavaExe"

# 2. Load server-manifest.json (fetch latest from GitHub when -UpdateFromGitHub is set or local missing)
$localManifest = Join-Path $ScriptDir "server-manifest.json"
if ($UpdateFromGitHub -or -not (Test-Path -LiteralPath $localManifest)) {
    Write-Host "==> Fetching latest server-manifest.json from GitHub..."
    $manifestRaw = (Invoke-WebRequest -Uri $ManifestUrl -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-ServerSetup/1.0" }).Content
    Set-Content -LiteralPath $localManifest -Value $manifestRaw -Encoding UTF8
    $manifest = $manifestRaw | ConvertFrom-Json
} else {
    Write-Host "==> Reading local server-manifest.json..."
    $manifest = Get-Content -LiteralPath $localManifest -Raw | ConvertFrom-Json
}

$mcVersion = $manifest.minecraft
$nfVersion = $manifest.neoforge
Write-Host "==> Vyx-Craft Dedicated Server Setup"
Write-Host "    Minecraft : $mcVersion"
Write-Host "    NeoForge  : $nfVersion"
Write-Host "    Mods      : $($manifest.mods.Count) server-side mods"
Write-Host "    Target    : $TargetDir"

# 3. Install exact NeoForge server version (skip if already installed)
$nfMarker = Join-Path $TargetDir ".neoforge-version"
$runBat = Join-Path $TargetDir "run.bat"
if (-not (Test-Path $nfMarker) -or ((Get-Content $nfMarker -Raw).Trim() -ne $nfVersion) -or -not (Test-Path $runBat)) {
    $installerName = "neoforge-$nfVersion-installer.jar"
    $installerUrl = "https://maven.neoforged.net/releases/net/neoforged/neoforge/$nfVersion/$installerName"
    $installerPath = Join-Path $TargetDir $installerName

    if (-not (Test-Path $installerPath)) {
        Write-Host "==> Downloading NeoForge server installer ($nfVersion)..."
        Invoke-WebRequest -Uri $installerUrl -OutFile $installerPath -UseBasicParsing
    }

    Write-Host "==> Running NeoForge --installServer (this takes ~15-30 seconds)..."
    Push-Location $TargetDir
    try {
        & $JavaExe -jar $installerName --installServer
        if ($LASTEXITCODE -ne 0) { throw "NeoForge installer exited with code $LASTEXITCODE" }
    } finally {
        Pop-Location
    }
    Remove-Item -Force -ErrorAction SilentlyContinue $installerPath, "$installerPath.log"
    Set-Content -Path $nfMarker -Value $nfVersion -NoNewline
} else {
    Write-Host "==> NeoForge $nfVersion already installed; skipping server reinstall."
}

# Patch run.bat so it always launches with the detected Java 21 binary (even if PATH has Java 17!)
if (Test-Path $runBat) {
    $runContent = Get-Content -Raw -Path $runBat
    if ($runContent -match '(?m)^java\s+@user_jvm_args\.txt') {
        $patched = $runContent -replace '(?m)^java(\s+@user_jvm_args\.txt)', "`"$JavaExe`"`$1"
        Set-Content -Path $runBat -Value $patched -NoNewline
        Write-Host "==> Bound run.bat to Java $($javaInfo.Major) ($JavaExe)"
    }
}

# 4. Copy recommended JVM args, server.properties, and eula.txt template
$jvmSrc = Join-Path $ScriptDir "user_jvm_args.txt"
$jvmDst = Join-Path $TargetDir "user_jvm_args.txt"
$jvmMarker = Join-Path $TargetDir ".vyx-jvm-applied"
if ((Test-Path $jvmSrc) -and (-not (Test-Path $jvmMarker)) -and ($jvmSrc -ne $jvmDst)) {
    Copy-Item $jvmSrc $jvmDst -Force
    New-Item -ItemType File -Force -Path $jvmMarker | Out-Null
}
$propSrc = Join-Path $ScriptDir "server.properties.template"
$propDst = Join-Path $TargetDir "server.properties"
if ((Test-Path $propSrc) -and (-not (Test-Path $propDst))) {
    Copy-Item $propSrc $propDst
}
$eulaDst = Join-Path $TargetDir "eula.txt"
if (-not (Test-Path $eulaDst)) {
    Set-Content -Path $eulaDst -Value "# By changing the setting below to TRUE you are indicating your agreement to Minecraft's EULA (https://aka.ms/MinecraftEULA).`r`neula=false"
}

# 5. Sync all server-side mods (Modrinth + CurseForge CDN, SHA-1 verified)
Write-Host "==> Syncing $($manifest.mods.Count) server mods..."
$modsDir = Join-Path $TargetDir "mods"
New-Item -ItemType Directory -Force -Path $modsDir | Out-Null

$downloaded = 0
$skipped = 0
$expectedModNames = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)

$tmpFile = Join-Path $TargetDir ".vyx-download.tmp"
foreach ($m in $manifest.mods) {
    $dest = Join-Path $TargetDir ($m.path -replace '/', '\')
    $null = $expectedModNames.Add((Split-Path -Leaf $dest))
    $needDownload = $true
    if (Test-Path -LiteralPath $dest) {
        $existingHash = (Get-FileHash -LiteralPath $dest -Algorithm SHA1).Hash.ToLower()
        if ($existingHash -eq $m.sha1.ToLower()) {
            $needDownload = $false
            $skipped++
        }
    }
    if ($needDownload) {
        $downloaded++
        Write-Host ("  [{0}/{1}] Downloading {2}" -f ($downloaded + $skipped), $manifest.mods.Count, (Split-Path -Leaf $dest))
        if (Test-Path -LiteralPath $tmpFile) { Remove-Item -LiteralPath $tmpFile -Force }
        Invoke-WebRequest -Uri $m.url -OutFile $tmpFile -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-ServerSetup/1.0" }
        $gotHash = (Get-FileHash -LiteralPath $tmpFile -Algorithm SHA1).Hash.ToLower()
        if ($gotHash -ne $m.sha1.ToLower()) {
            Remove-Item -LiteralPath $tmpFile -Force -ErrorAction SilentlyContinue
            throw "SHA-1 mismatch for $($m.path): expected $($m.sha1), got $gotHash"
        }
        if (Test-Path -LiteralPath $dest) { [System.IO.File]::Delete($dest) }
        [System.IO.File]::Move($tmpFile, $dest)
    }
}

# Remove stale/client-only jars previously in mods/ that are not in the server manifest
$removed = 0
Get-ChildItem -LiteralPath $modsDir -Filter "*.jar" -File -ErrorAction SilentlyContinue | ForEach-Object {
    if (-not $expectedModNames.Contains($_.Name)) {
        Remove-Item -LiteralPath $_.FullName -Force
        $removed++
    }
}
Write-Host "    Mods synced: $downloaded downloaded, $skipped unchanged, $removed removed."

# 6. Sync server configs, defaultconfigs, and KubeJS scripts (SHA-256 verified)
Write-Host "==> Syncing $($manifest.overrides.Count) server configs & scripts..."
$ovUpdated = 0
$ovSkipped = 0
$useLocalRepo = (Test-Path -LiteralPath (Join-Path $RepoRoot "pack.toml")) -and (Test-Path -LiteralPath (Join-Path $RepoRoot "kubejs"))
foreach ($ov in $manifest.overrides) {
    $relWin = $ov.path -replace '/', '\'
    $dest = Join-Path $TargetDir $relWin
    $destParent = Split-Path -Parent $dest
    if (-not (Test-Path -LiteralPath $destParent)) {
        New-Item -ItemType Directory -Force -Path $destParent | Out-Null
    }
    if (Test-Path -LiteralPath $dest) {
        $existingHash = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
        if ($existingHash -eq $ov.sha256.ToLower()) {
            $ovSkipped++
            continue
        }
    }
    $localSrc = Join-Path $RepoRoot $relWin
    if ($useLocalRepo -and (Test-Path -LiteralPath $localSrc)) {
        Copy-Item -LiteralPath $localSrc -Destination $dest -Force
    } else {
        if (Test-Path -LiteralPath $tmpFile) { Remove-Item -LiteralPath $tmpFile -Force }
        Invoke-WebRequest -Uri $ov.url -OutFile $tmpFile -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-ServerSetup/1.0" }
        if (Test-Path -LiteralPath $dest) { [System.IO.File]::Delete($dest) }
        [System.IO.File]::Move($tmpFile, $dest)
    }
    $ovUpdated++
}
# Files older versions shipped and this one no longer has. A leftover quest chapter would clash with the new ones.
$ovRemoved = 0
foreach ($rel in @($manifest.retired | Where-Object { $_ })) {
    $old = Join-Path $TargetDir ($rel -replace '/', '\')
    if (Test-Path -LiteralPath $old) {
        Remove-Item -LiteralPath $old -Force
        $ovRemoved++
    }
}
Write-Host "    Overrides synced: $ovUpdated updated, $ovSkipped unchanged, $ovRemoved removed."

# Mirror updated pack defaultconfigs/tombstone-server.toml into existing world/serverconfig if present
$tombDefault = Join-Path $TargetDir "defaultconfigs\tombstone-server.toml"
$worldSrvCfgDir = Join-Path $TargetDir "world\serverconfig"
if ((Test-Path -LiteralPath $tombDefault) -and (Test-Path -LiteralPath $worldSrvCfgDir)) {
    Copy-Item -LiteralPath $tombDefault -Destination (Join-Path $worldSrvCfgDir "tombstone-server.toml") -Force
}

Write-Host ""
Write-Host "=========================================================="
Write-Host "  Vyx-Craft Dedicated Server Ready at:"
Write-Host "  $TargetDir"
Write-Host "=========================================================="
Write-Host "  1. Open eula.txt and change eula=false to eula=true"
Write-Host "  2. (Optional) Adjust RAM in user_jvm_args.txt (default: 12G)"
Write-Host "  3. Double-click run.bat to start the server!"
