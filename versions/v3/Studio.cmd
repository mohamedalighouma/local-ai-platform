@echo off
setlocal
cd /d "%~dp0"
set "MODE=%~1"
if not defined MODE set "MODE=pilot"
set "ROOT=%LOCALAPPDATA%\AI-Agents-365"
set "VOICES=%LOCALAPPDATA%\Kubernetes-Motion-2027\youtube\state\voices"
if not exist "%VOICES%\en_US-norman-medium.onnx" exit /b 4
if not exist "%ROOT%\week1-detective-fr\fr_FR-tom-medium.onnx" exit /b 4
powershell -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if($env:MODE -cnotmatch '^[a-z][a-z0-9-]{0,40}$'){throw 'Use a project slug'};if((Get-PSDrive (Get-Location).Drive.Name).Free -lt 14e9 -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3500000){throw 'Wait for free memory and 14 GB of disk'};$other=docker ps --format '{{.Names}}'|Where-Object {$_ -match '^mag-(class3-|kubernetes-youtube-(shorts|render|tutorial-retry))'}; if($LASTEXITCODE -ne 0 -or $other){throw 'Docker unavailable or another worker is active'}"
if errorlevel 1 exit /b 5
docker run --rm --name mag-class3-studio --pull=never --network none --read-only --memory=1800m --cpus=3 --tmpfs /tmp:rw,size=180m -e OPENBLAS_NUM_THREADS=1 -e OMP_NUM_THREADS=1 -v "%CD%:/studio" -v "%ROOT%\week1-detective-fr:/fr:ro" -v "%VOICES%:/en:ro" -w /studio --entrypoint python mag-kubernetes-youtube:2027 -u -B studio.py "%MODE%"
exit /b %errorlevel%
