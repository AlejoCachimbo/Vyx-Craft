# Vyx-Craft Dedicated Server Installer & Updater (Windows PowerShell)
# Installs the exact NeoForge server version defined in pack.toml and syncs all
# server-side mods/configs/scripts via packwiz-installer-bootstrap.
#
# Usage:
#   .\server\setup-server.ps1 [-TargetDir "C:\vyx-server"] [-PackUrl "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml"]

param(
    [string]$TargetDir = "$PWD\vyx-server",
    [string]$PackUrl = ""
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptDir
$DefaultRemotePackUrl = "https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/pack.toml"
$BootstrapUrl = "https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar"

# 1. Verify Java 21+
$javaCmd = Get-Command java -ErrorAction SilentlyContinue
if (-not $javaCmd) {
    throw "Java 21+ is required on PATH."
}
$verLine = (& java -version 2>&1 | Select-Object -First 1).ToString()
if ($verLine -match '"(\d+)') {
    $javaMajor = [int]$Matches[1]
    if ($javaMajor -lt 21) {
        throw "Minecraft 1.21.1 / NeoForge requires Java 21+ (found Java $javaMajor)."
    }
}

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
$TargetDir = (Resolve-Path $TargetDir).Path

# 2. Parse Minecraft + NeoForge versions from pack.toml
if ($PackUrl) {
    $packToml = (Invoke-WebRequest -Uri $PackUrl -UseBasicParsing).Content
} elseif ((Test-Path (Join-Path $RepoRoot "pack.toml")) -and (Test-Path (Join-Path $RepoRoot "index.toml"))) {
    $packToml = Get-Content -Raw (Join-Path $RepoRoot "pack.toml")
} elseif (Test-Path (Join-Path $ScriptDir "pack.toml")) {
    $packToml = Get-Content -Raw (Join-Path $ScriptDir "pack.toml")
    $PackUrl = $DefaultRemotePackUrl
} else {
    $PackUrl = $DefaultRemotePackUrl
    $packToml = (Invoke-WebRequest -Uri $PackUrl -UseBasicParsing).Content
}

if ($packToml -match 'minecraft\s*=\s*"([^"]+)"') { $mcVersion = $Matches[1] } else { throw "Failed to parse minecraft version from pack.toml" }
if ($packToml -match 'neoforge\s*=\s*"([^"]+)"') { $nfVersion = $Matches[1] } else { throw "Failed to parse neoforge version from pack.toml" }

Write-Host "==> Vyx-Craft Server Setup"
Write-Host "    Minecraft : $mcVersion"
Write-Host "    NeoForge  : $nfVersion"
Write-Host "    Target    : $TargetDir"

# 3. Install exact NeoForge server version
$nfMarker = Join-Path $TargetDir ".neoforge-version"
$runBat = Join-Path $TargetDir "run.bat"
if (-not (Test-Path $nfMarker) -or ((Get-Content $nfMarker -Raw).Trim() -ne $nfVersion) -or -not (Test-Path $runBat)) {
    $installerName = "neoforge-$nfVersion-installer.jar"
    $installerUrl = "https://maven.neoforged.net/releases/net/neoforged/neoforge/$nfVersion/$installerName"
    $installerPath = Join-Path $TargetDir $installerName

    Write-Host "==> Downloading NeoForge server installer ($nfVersion)..."
    Invoke-WebRequest -Uri $installerUrl -OutFile $installerPath

    Write-Host "==> Running NeoForge --installServer..."
    Push-Location $TargetDir
    try {
        & java -jar $installerName --installServer
        if ($LASTEXITCODE -ne 0) { throw "NeoForge installer exited with code $LASTEXITCODE" }
    } finally {
        Pop-Location
    }
    Remove-Item -Force -ErrorAction SilentlyContinue $installerPath, "$installerPath.log"
    Set-Content -Path $nfMarker -Value $nfVersion -NoNewline
} else {
    Write-Host "==> NeoForge $nfVersion already installed; skipping server reinstall."
}

# 4. Copy recommended JVM args & server.properties
$jvmMarker = Join-Path $TargetDir ".vyx-jvm-applied"
if ((Test-Path (Join-Path $ScriptDir "user_jvm_args.txt")) -and -not (Test-Path $jvmMarker)) {
    Copy-Item (Join-Path $ScriptDir "user_jvm_args.txt") (Join-Path $TargetDir "user_jvm_args.txt")
    New-Item -ItemType File -Force -Path $jvmMarker | Out-Null
}
if ((Test-Path (Join-Path $ScriptDir "server.properties.template")) -and -not (Test-Path (Join-Path $TargetDir "server.properties"))) {
    Copy-Item (Join-Path $ScriptDir "server.properties.template") (Join-Path $TargetDir "server.properties")
}

# 5. Download packwiz-installer-bootstrap.jar
$bootstrapJar = Join-Path $TargetDir "packwiz-installer-bootstrap.jar"
if (-not (Test-Path $bootstrapJar)) {
    Write-Host "==> Downloading packwiz-installer-bootstrap.jar..."
    Invoke-WebRequest -Uri $BootstrapUrl -OutFile $bootstrapJar
}

# 6. Sync server-side mods & configs
$serveProc = $null
try {
    if (-not $PackUrl) {
        if (-not (Get-Command packwiz -ErrorAction SilentlyContinue)) {
            throw "Local mode requires 'packwiz' on PATH, or pass -PackUrl."
        }
        Write-Host "==> Starting temporary local packwiz server..."
        $serveProc = Start-Process -FilePath "packwiz" -ArgumentList "serve", "--port", "18080" -WorkingDirectory $RepoRoot -PassThru -NoNewWindow
        Start-Sleep -Seconds 2
        $PackUrl = "http://127.0.0.1:18080/pack.toml"
    }

    Write-Host "==> Syncing server-side mods & configs from $PackUrl..."
    Push-Location $TargetDir
    try {
        & java -jar packwiz-installer-bootstrap.jar -g -s server $PackUrl
        if ($LASTEXITCODE -ne 0) { throw "packwiz-installer-bootstrap exited with code $LASTEXITCODE" }
    } finally {
        Pop-Location
    }
} finally {
    if ($serveProc -and -not $serveProc.HasExited) {
        Stop-Process -Id $serveProc.Id -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "==> Done! Server ready at: $TargetDir"
Write-Host "    1. Set eula=true in $TargetDir\eula.txt and check user_jvm_args.txt"
Write-Host "    2. Start the server: cd `"$TargetDir`"; .\run.bat"
