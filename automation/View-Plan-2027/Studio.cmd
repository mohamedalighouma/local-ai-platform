@echo off
setlocal
pushd "%~dp0" || exit /b 1
if "%~1"=="" goto help
if not exist "projects\" mkdir "projects" || exit /b 1
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if([IO.DriveInfo]::new((Get-Location).Drive.Root).AvailableFreeSpace -lt 11000000000){exit 1}; $active=docker ps --format '{{.Names}}'; if($LASTEXITCODE -ne 0 -or ($active -match '^mag-kubernetes-youtube-(shorts|render|tutorial-retry)')){exit 1}"
if errorlevel 1 goto hold
docker run --name mag-private-class-tool --rm --pull=never --network none --read-only --memory=1g --cpus=1 --tmpfs /tmp:rw,size=128m -e OPENBLAS_NUM_THREADS=1 -e OMP_NUM_THREADS=1 -v "%CD%:/kit:ro" -v "%CD%\projects:/projects:rw" -w /kit --entrypoint python mag-kubernetes-youtube:2027 -B %*
set "RESULT=%ERRORLEVEL%"
popd
exit /b %RESULT%
:hold
echo Check Docker, active rendering and 11 GB host headroom. No job started.
popd
exit /b 1
:help
echo Example from this directory: Studio.cmd lab/runbook.py B
echo Supply only trusted local tools. See Windows-Guide.md
popd
exit /b 0
