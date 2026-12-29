@echo off
setlocal
title Vyx-Craft Dedicated Server Installer
cd /d "%~dp0"
echo Starting Vyx-Craft Dedicated Server Setup in "%~dp0"...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup-server.ps1" -TargetDir "%~dp0"
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [ERROR] Server setup exited with code %RC%. See details above.
) else (
    echo Server setup completed successfully!
)
pause
exit /b %RC%
