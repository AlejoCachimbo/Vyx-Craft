@echo off
setlocal
title Vyx-Craft Dedicated Server Updater
set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
cd /d "%HERE%"
echo Checking GitHub for Vyx-Craft server updates in "%HERE%"...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%HERE%\setup-server.ps1" -TargetDir "%HERE%" -UpdateFromGitHub
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [ERROR] Server update exited with code %RC%. See details above.
) else (
    echo Server update complete! Your world/, server.properties, user_jvm_args.txt, and eula.txt were preserved.
)
pause
exit /b %RC%
