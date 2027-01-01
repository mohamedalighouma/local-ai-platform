@echo off
call "%~dp0Refresh.cmd"
if errorlevel 1 (
  echo Open View-Plan-2027.html for the offline plan.
  pause
  exit /b 1
)
start "" "%~dp0Live.html"
