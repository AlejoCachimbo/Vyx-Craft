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
        # Scan every output line: JAVA_TOOL_OPTIONS pick-up notices can precede the version line.
        $out = (& $JavaExe -version 2>&1 | ForEach-Object { $_.ToString() }) -join "`n"
        $ErrorActionPreference = $oldErr
        if ($out -match '"(\d+)(?:\.(\d+))?') {
            if ([int]$Matches[1] -eq 1 -and $Matches[2]) { return [int]$Matches[2] }
            return [int]$Matches[1]
        }
    } catch {}
    return 0
}

function Find-Java21 {
    $candidates = New-Object System.Collections.Generic.List[string]
    if ($env:JAVA_HOME) {
        $homeJava = Join-Path $env:JAVA_HOME "bin\java.exe"
        if (Test-Path -LiteralPath $homeJava) { $candidates.Add($homeJava) }
    }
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

# Refuse to rewrite mods while the server is running: the live world would keep old classes loaded
# and the next restart could crash on a half-swapped mod set. session.lock is held with an
# exclusive share by the running server, so opening it FileShare.None detects that directly.
$sessionLock = Join-Path $TargetDir "world\session.lock"
if (Test-Path -LiteralPath $sessionLock) {
    $lockStream = $null
    try {
        $lockStream = [System.IO.File]::Open($sessionLock, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    } catch {
        throw "The server looks like it is running (world\session.lock is locked) in $TargetDir. Stop the server first, then re-run."
    } finally {
        if ($lockStream) { $lockStream.Dispose() }
    }
}

# 2. Load server-manifest.json (fetch latest from GitHub when -UpdateFromGitHub is set or local missing)
$localManifest = Join-Path $ScriptDir "server-manifest.json"
if ($UpdateFromGitHub -or -not (Test-Path -LiteralPath $localManifest)) {
    Write-Host "==> Fetching latest server-manifest.json from GitHub..."
    $manifestRaw = $null
    $manifestErr = $null
    for ($attempt = 1; $attempt -le 3 -and -not $manifestRaw; $attempt++) {
        try {
            $manifestRaw = (Invoke-WebRequest -Uri $ManifestUrl -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-ServerSetup/1.0" }).Content
        } catch {
            $manifestErr = $_.Exception.Message
            if ($attempt -lt 3) { Start-Sleep -Seconds (1 + ($attempt - 1) * 2) }
        }
    }
    if (-not $manifestRaw) { throw "Could not download server-manifest.json ($manifestErr). Check the connection and re-run." }
    [System.IO.File]::WriteAllText($localManifest, [string]$manifestRaw, $utf8NoBom)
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

    # Always download fresh beside the target name and move into place: an interrupted download
    # must never be reused as if it were the real installer on the next run.
    Write-Host "==> Downloading NeoForge server installer ($nfVersion)..."
    $installerTmp = "$installerPath.part"
    $installerOk = $false
    $installerErr = $null
    for ($attempt = 1; $attempt -le 3 -and -not $installerOk; $attempt++) {
        try {
            if (Test-Path -LiteralPath $installerTmp) { Remove-Item -LiteralPath $installerTmp -Force }
            Invoke-WebRequest -Uri $installerUrl -OutFile $installerTmp -UseBasicParsing
            if (-not (Test-Path -LiteralPath $installerTmp) -or (Get-Item -LiteralPath $installerTmp).Length -eq 0) { throw "downloaded installer is empty" }
            Move-Item -LiteralPath $installerTmp -Destination $installerPath -Force
            $installerOk = $true
        } catch {
            $installerErr = $_.Exception.Message
            if ($attempt -lt 3) { Start-Sleep -Seconds (1 + ($attempt - 1) * 2) }
        }
    }
    if (-not $installerOk) { throw "Could not download the NeoForge installer ($installerErr). Check the connection and re-run." }

    Write-Host "==> Running NeoForge --installServer (this takes ~15-30 seconds)..."
    Push-Location $TargetDir
    try {
        & $JavaExe -jar $installerName --installServer
        if ($LASTEXITCODE -ne 0) { throw "NeoForge installer exited with code $LASTEXITCODE" }
    } finally {
        Pop-Location
    }
    Remove-Item -Force -ErrorAction SilentlyContinue $installerPath, "$installerPath.log"
    [System.IO.File]::WriteAllText($nfMarker, $nfVersion, $utf8NoBom)
} else {
    Write-Host "==> NeoForge $nfVersion already installed; skipping server reinstall."
}

# Patch run.bat so it always launches with the detected Java 21 binary (even if PATH has Java 17!).
# Runs on every invocation: also replaces a stale quoted Java path from an earlier run, and
# rebinds a run.bat the NeoForge installer regenerated with a bare java line.
if (Test-Path $runBat) {
    $runContent = Get-Content -Raw -Path $runBat
    if ($runContent -match '(?m)^(?:"[^"]+"|java)(\s+@user_jvm_args\.txt)') {
        $javaQuoted = '"' + $JavaExe.Replace('$', '$$') + '"'
        $patched = $runContent -replace '(?m)^(?:"[^"]+"|java)(\s+@user_jvm_args\.txt)', ($javaQuoted + '$1')
        # Write without a BOM: Set-Content -Encoding UTF8 adds one on PowerShell 5.1, which breaks run.bat's first line.
        [System.IO.File]::WriteAllText($runBat, $patched, $utf8NoBom)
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
    [System.IO.File]::WriteAllText($eulaDst, "# By changing the setting below to TRUE you are indicating your agreement to Minecraft's EULA (https://aka.ms/MinecraftEULA).`r`neula=false", $utf8NoBom)
}

# Downloads to a temp file, verifies the hash (retrying transient failures), then moves into
# place. Throws when every attempt fails so a partial file is never installed as good.
function Invoke-VyxVerifiedDownload {
    param([string]$Url, [string]$Dest, [string]$Tmp, [string]$Algorithm, [string]$Hash, [string]$Label)
    $lastError = $null
    for ($attempt = 1; $attempt -le 3; $attempt++) {
        try {
            if (Test-Path -LiteralPath $Tmp) { Remove-Item -LiteralPath $Tmp -Force }
            Invoke-WebRequest -Uri $Url -OutFile $Tmp -UseBasicParsing -Headers @{ "User-Agent" = "Vyx-Craft-ServerSetup/1.0" }
            $gotHash = (Get-FileHash -LiteralPath $Tmp -Algorithm $Algorithm).Hash.ToLower()
            if ($gotHash -ne $Hash.ToLower()) { throw "checksum mismatch: expected $($Hash.ToLower()), got $gotHash" }
            if (Test-Path -LiteralPath $Dest) { [System.IO.File]::Delete($Dest) }
            [System.IO.File]::Move($Tmp, $Dest)
            return
        } catch {
            $lastError = $_.Exception.Message
            Remove-Item -LiteralPath $Tmp -Force -ErrorAction SilentlyContinue
            if ($attempt -lt 3) { Start-Sleep -Seconds (1 + ($attempt - 1) * 2) }
        }
    }
    throw "Could not download $Label after 3 attempts ($lastError)"
}

# Jars and override hashes this installer wrote last time (see .vyx-server-state.json in the
# server folder). Only jars recorded there are deleted when they leave the manifest.
$stateFile = Join-Path $TargetDir ".vyx-server-state.json"
$prevModNames = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)
$prevOverrideHashes = @{}
$stateOk = $false
if (Test-Path -LiteralPath $stateFile) {
    try {
        $savedState = Get-Content -LiteralPath $stateFile -Raw | ConvertFrom-Json
        foreach ($n in @($savedState.mods)) { if ($n) { $null = $prevModNames.Add([string]$n) } }
        if ($null -ne $savedState.overrideHashes) {
            foreach ($prop in $savedState.overrideHashes.PSObject.Properties) {
                $prevOverrideHashes[$prop.Name] = ([string]$prop.Value).ToLower()
            }
        }
        $stateOk = $true
    } catch {
        Write-Host "    WARNING: could not read .vyx-server-state.json ($($_.Exception.Message)); treating unknown jars as yours."
        $prevModNames.Clear()
        $prevOverrideHashes = @{}
    }
}
if (-not $stateOk) {
    # First run with this state file: the manifest retired list names the jars older
    # installs shipped, so those still count as ours.
    foreach ($rel in @($manifest.retired | Where-Object { $_ })) {
        $rkey = ([string]$rel).Replace('\', '/')
        if ($rkey.StartsWith('mods/') -and $rkey.ToLower().EndsWith('.jar')) {
            $leaf = $rkey.Substring($rkey.LastIndexOf('/') + 1)
            $null = $prevModNames.Add($leaf)
        }
    }
}
$newOverrideHashes = @{}

# 5. Sync all server-side mods (Modrinth + CurseForge CDN, SHA-1 verified)
Write-Host "==> Syncing $($manifest.mods.Count) server mods..."
$modsDir = Join-Path $TargetDir "mods"
New-Item -ItemType Directory -Force -Path $modsDir | Out-Null

$downloaded = 0
$skipped = 0
$expectedModNames = New-Object System.Collections.Generic.HashSet[string]([System.StringComparer]::OrdinalIgnoreCase)

$tmpFile = Join-Path $TargetDir ".vyx-download.tmp"
foreach ($m in $manifest.mods) {
    if (-not (Test-VyxSafeRelPath -Rel $m.path -BaseDir $TargetDir)) {
        Write-Host "    WARNING: skipping mod with unsafe path in manifest: $($m.path)"
        continue
    }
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
        Invoke-VyxVerifiedDownload -Url $m.url -Dest $dest -Tmp $tmpFile -Algorithm SHA1 -Hash $m.sha1 -Label $m.path
    }
}

# Remove only jars this installer placed in earlier runs (recorded in the state file,
# or named in the manifest retired list on the first run with a state file). Any other
# jar in mods/ belongs to the owner: leave it and warn.
$removed = 0
$keptUnknown = 0
Get-ChildItem -LiteralPath $modsDir -Filter "*.jar" -File -ErrorAction SilentlyContinue | ForEach-Object {
    if (-not $expectedModNames.Contains($_.Name)) {
        if ($prevModNames.Contains($_.Name)) {
            Write-Host "    Removing retired jar installed by Vyx-Craft: $($_.Name)"
            Remove-Item -LiteralPath $_.FullName -Force
            $removed++
        } else {
            $keptUnknown++
            Write-Host "    WARNING: keeping $($_.Name) in mods/ - Vyx-Craft did not install it. Delete it yourself if you do not want it."
        }
    }
}
Write-Host "    Mods synced: $downloaded downloaded, $skipped unchanged, $removed removed, $keptUnknown unknown kept."

# 6. Sync server configs, defaultconfigs, and KubeJS scripts (SHA-256 verified)
Write-Host "==> Syncing $($manifest.overrides.Count) server configs & scripts..."
$ovUpdated = 0
$ovSkipped = 0
$useLocalRepo = (Test-Path -LiteralPath (Join-Path $RepoRoot "pack.toml")) -and (Test-Path -LiteralPath (Join-Path $RepoRoot "kubejs"))
foreach ($ov in $manifest.overrides) {
    if (-not (Test-VyxSafeRelPath -Rel $ov.path -BaseDir $TargetDir)) {
        Write-Host "    WARNING: skipping override with unsafe path in manifest: $($ov.path)"
        continue
    }
    $relWin = $ov.path -replace '/', '\'
    $dest = Join-Path $TargetDir $relWin
    $destParent = Split-Path -Parent $dest
    if (-not (Test-Path -LiteralPath $destParent)) {
        New-Item -ItemType Directory -Force -Path $destParent | Out-Null
    }
    if (Test-Path -LiteralPath $dest) {
        $existingHash = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
        if ($existingHash -eq $ov.sha256.ToLower()) {
            $newOverrideHashes[$ov.path] = $ov.sha256.ToLower()
            $ovSkipped++
            continue
        }
        # Save the old copy when the owner changed it since we wrote it (or when we
        # have no record of writing it), before the update overwrites it.
        $prevHash = $prevOverrideHashes[$ov.path]
        if ($null -eq $prevHash -or $prevHash -ne $existingHash) {
            Copy-Item -LiteralPath $dest -Destination ($dest + ".vyx-bak") -Force
            Write-Host "    Backed up your changed file to $($ov.path).vyx-bak"
        }
    }
    $localSrc = Join-Path $RepoRoot $relWin
    if ($useLocalRepo -and (Test-Path -LiteralPath $localSrc)) {
        if ($localSrc -eq $dest) {
            $newOverrideHashes[$ov.path] = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
            $ovSkipped++
            continue
        }
        Copy-Item -LiteralPath $localSrc -Destination $dest -Force
    } else {
        # Overrides were previously installed unverified: a truncated config landed silently.
        Invoke-VyxVerifiedDownload -Url $ov.url -Dest $dest -Tmp $tmpFile -Algorithm SHA256 -Hash $ov.sha256 -Label $ov.path
    }
    $newOverrideHashes[$ov.path] = (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLower()
    $ovUpdated++
}
# Files older versions shipped and this one no longer has. A leftover quest chapter would clash with the new ones.
$ovRemoved = 0
foreach ($rel in @($manifest.retired | Where-Object { $_ })) {
    if (-not (Test-VyxSafeRelPath -Rel ([string]$rel) -BaseDir $TargetDir)) {
        Write-Host "    WARNING: skipping retired path with unsafe path in manifest: $rel"
        continue
    }
    $old = Join-Path $TargetDir ($rel -replace '/', '\')
    if (Test-Path -LiteralPath $old) {
        Remove-Item -LiteralPath $old -Force
        $ovRemoved++
    }
}
Write-Host "    Overrides synced: $ovUpdated updated, $ovSkipped unchanged, $ovRemoved removed."

# Vyx-Craft resource pack zips are client-only: drop copies an older install left here. Only files
# with our own name are touched; anything else in these folders belongs to the owner.
$isRepoTarget = $useLocalRepo -and ($TargetDir -eq $RepoRoot)
if (-not $isRepoTarget) {
    foreach ($rel in @("resourcepacks", "config\paxi\resourcepacks")) {
        $packDir = Join-Path $TargetDir $rel
        if (Test-Path -LiteralPath $packDir -PathType Container) {
            Get-ChildItem -LiteralPath $packDir -File | Where-Object { $_.Name -like "Vyx-Craft-*.zip" } | ForEach-Object {
                Remove-Item -LiteralPath $_.FullName -Force
                Write-Host "    Removed client-only pack left by an older install: $rel\$($_.Name)"
            }
        }
    }
}

# Mirror updated pack defaultconfigs/tombstone-server.toml into existing world/serverconfig
# if present. Same backup rule as other overrides: save a changed copy first as .vyx-bak.
$tombDefault = Join-Path $TargetDir "defaultconfigs\tombstone-server.toml"
$worldSrvCfgDir = Join-Path $TargetDir "world\serverconfig"
$tombKey = "world/serverconfig/tombstone-server.toml"
if ((Test-Path -LiteralPath $tombDefault) -and (Test-Path -LiteralPath $worldSrvCfgDir)) {
    $tombDst = Join-Path $worldSrvCfgDir "tombstone-server.toml"
    $tombSrcHash = (Get-FileHash -LiteralPath $tombDefault -Algorithm SHA256).Hash.ToLower()
    $tombNeedsCopy = $true
    if (Test-Path -LiteralPath $tombDst) {
        $tombCurHash = (Get-FileHash -LiteralPath $tombDst -Algorithm SHA256).Hash.ToLower()
        if ($tombCurHash -eq $tombSrcHash) {
            $tombNeedsCopy = $false
        } else {
            $tombPrevHash = $prevOverrideHashes[$tombKey]
            if ($null -eq $tombPrevHash -or $tombPrevHash -ne $tombCurHash) {
                Copy-Item -LiteralPath $tombDst -Destination ($tombDst + ".vyx-bak") -Force
                Write-Host ("    Backed up your changed file to " + $tombKey + ".vyx-bak")
            }
        }
    }
    if ($tombNeedsCopy) {
        Copy-Item -LiteralPath $tombDefault -Destination $tombDst -Force
    }
    $newOverrideHashes[$tombKey] = $tombSrcHash
}

# Record the jars and override hashes written by this run, through a temp file so an
# interruption cannot leave a half-written state file behind.
$hashParts = New-Object System.Collections.Generic.List[string]
foreach ($hk in @($newOverrideHashes.Keys | Sort-Object)) {
    $ek = ([string]$hk).Replace('\', '\\').Replace('"', '\"')
    $ev = ([string]$newOverrideHashes[$hk]).Replace('\', '\\').Replace('"', '\"')
    $hashParts.Add('"' + $ek + '":"' + $ev + '"')
}
$stateJson = '{"mods":' + (ConvertTo-VyxJsonArray @($expectedModNames | Sort-Object)) + ',"overrideHashes":{' + ($hashParts -join ",") + "}}`n"
$stateTmp = ($stateFile + ".tmp")
[System.IO.File]::WriteAllText($stateTmp, $stateJson, $utf8NoBom)
if (Test-Path -LiteralPath $stateFile) { [System.IO.File]::Delete($stateFile) }
[System.IO.File]::Move($stateTmp, $stateFile)

Write-Host ""
Write-Host "=========================================================="
Write-Host "  Vyx-Craft Dedicated Server Ready at:"
Write-Host "  $TargetDir"
Write-Host "=========================================================="
Write-Host "  1. Open eula.txt and change eula=false to eula=true"
Write-Host "  2. (Optional) Adjust RAM in user_jvm_args.txt (default: 12G)"
Write-Host "  3. Double-click run.bat to start the server!"
