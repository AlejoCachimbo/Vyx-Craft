@echo off
setlocal
title Vyx-Craft Dedicated Server Updater
set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
cd /d "%HERE%"
set "VYX_HERE=%HERE%"
echo Checking GitHub for Vyx-Craft server updates in "%HERE%"...
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/AlejoCachimbo/Vyx-Craft/main/server/setup-server.ps1' -OutFile ($env:VYX_HERE + '\setup-server.ps1.tmp') -UseBasicParsing -Headers @{ 'User-Agent' = 'Vyx-Craft-ServerSetup/1.0' }; Move-Item -LiteralPath ($env:VYX_HERE + '\setup-server.ps1.tmp') -Destination ($env:VYX_HERE + '\setup-server.ps1') -Force } catch { Write-Host ('[WARN] Could not refresh setup-server.ps1: ' + $_.Exception.Message); exit 1 }"
if not "%ERRORLEVEL%"=="0" (
    echo [WARN] Could not refresh setup-server.ps1 from GitHub; continuing with local copy.
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%HERE%\setup-server.ps1" -TargetDir "%HERE%" -UpdateFromGitHub
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [ERROR] Server update exited with code %RC%. See details above.
) else (
    echo Server update complete! Your world, server.properties, user_jvm_args.txt, and eula.txt were kept. If an update overwrote a config you had changed, the old copy is saved next to it as .vyx-bak.
)
pause
exit /b %RC%
