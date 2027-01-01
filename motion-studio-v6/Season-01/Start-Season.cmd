@echo off
setlocal
cd /d "%~dp0"
node.exe "%~dp0launch.cjs"
if errorlevel 1 (pause & exit /b 1)
timeout /t 3 /nobreak >nul
if exist "%LOCALAPPDATA%\AI-Agents-365\Motion-Studio-v6.0\Season-01\Watch.html" start "" "%LOCALAPPDATA%\AI-Agents-365\Motion-Studio-v6.0\Season-01\Watch.html"
