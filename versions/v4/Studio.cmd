@echo off
setlocal
cd /d "%~dp0"
set "MODE=build"
if /I "%~1"=="verify" set "MODE=verify"
if /I "%~1"=="tests" set "MODE=tests"
if /I "%~1"=="build" set "MODE=build"
if not "%~1"=="" if /I not "%~1"=="%MODE%" exit /b 4
set "ROOT=%LOCALAPPDATA%\AI-Agents-365"
set "VOICES=%LOCALAPPDATA%\Kubernetes-Motion-2027\youtube\state\voices"
if not exist "%VOICES%\en_US-norman-medium.onnx" exit /b 4
if not exist "%ROOT%\week1-detective-fr\fr_FR-tom-medium.onnx" exit /b 4
if not exist "exports" mkdir "exports"
powershell -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $disk=(Get-PSDrive (Get-Location).Drive.Name).Free; if ($disk -lt 12e9 -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 4194304){throw 'Wait for free memory or disk'}; $active=docker ps --format '{{.Names}}'|Where-Object {$_ -match '^mag-(class3-|class4-|kubernetes-youtube-(shorts|render|tutorial-retry))'}; if($LASTEXITCODE -ne 0 -or $active){throw 'Docker offline or another worker is active'}; $ai=docker exec mag-kubernetes-ollama ollama ps | Select-Object -Skip 1; if ($LASTEXITCODE -ne 0 -or $ai) {throw 'Wait until the local model is idle and unloaded'}; $image=docker image inspect --format '{{.Id}}' mag-kubernetes-youtube:2027; if ($image -ne 'sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22'){throw 'Image changed, review before use'}; $home4=(Get-Location).Path; $base=$env:ROOT; $voice=$env:VOICES; docker run --rm --name mag-class4-studio --pull=never --network none --read-only --memory=1800m --cpus=3 --tmpfs /tmp:rw,size=64m --tmpfs /work:rw,size=450m -e OPENBLAS_NUM_THREADS=1 -e OMP_NUM_THREADS=1 -e HOST_FREE_BYTES=$disk -v ('{0}:/studio:ro' -f $home4) -v ('{0}\exports:/exports' -f $home4) -v ('{0}\week1-detective-fr:/fr:ro' -f $base) -v ('{0}:/en:ro' -f $voice) -w /work --entrypoint python $image -u -B /studio/runner.py $env:MODE; exit $LASTEXITCODE"
exit /b %errorlevel%
