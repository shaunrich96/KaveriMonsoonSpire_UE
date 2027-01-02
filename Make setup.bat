@echo off
rem Double-click this on a Windows PC with Unreal Engine 5.9 to make setup.exe, the installer of the game
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Installer\make_setup.ps1" %*
set RESULT=%ERRORLEVEL%
if not defined CI pause
exit /b %RESULT%
