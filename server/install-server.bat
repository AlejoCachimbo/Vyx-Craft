@echo off
setlocal
title Vyx-Craft Dedicated Server Installer
cd /d "%~dp0"
set "HERE=%~dp0"
if "%HERE:~-1%"=="\" set "HERE=%HERE:~0,-1%"
echo Starting Vyx-Craft Dedicated Server Setup in "%HERE%"...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%HERE%\setup-server.ps1" -TargetDir "%HERE%"
set "RC=%ERRORLEVEL%"
echo.
if not "%RC%"=="0" (
    echo [ERROR] Server setup exited with code %RC%. See details above.
) else (
    echo Server setup completed successfully!
)
pause
exit /b %RC%
