@echo off
cd /d "%~dp0"
node launch.cjs
if errorlevel 1 (pause & exit /b 1)
timeout /t 2 /nobreak >nul
if exist Watch.html start "" "Watch.html"
