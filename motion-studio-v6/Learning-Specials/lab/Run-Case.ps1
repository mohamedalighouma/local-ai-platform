# Original desktop only. Two pinned local images, fixed fictional input and a read-only model directory.
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$img='sha256:668c3d617fb5909328accbb74eb435e2fde5573a6b8227636c6d90fa0abf52b5'
$cli='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22'
if((Test-Path .\case.json) -or (Test-Path .\memory.txt)){ throw 'Choose a clean folder for a new run' }
if([int](node -e "console.log(Math.floor(require('os').freemem()/2**20))") -lt 7200){throw 'Host busy'}
$cid=docker run --pull=never -d --rm --name mag-v6-lesson-local-03 --network none --read-only --memory=4200m --memory-swap=4200m --cpus=2 --tmpfs /root/.ollama:rw,size=8m --tmpfs /tmp:rw,exec,size=128m --mount type=volume,source=mag-kubernetes-ollama-models,destination=/models,volume-subpath=models,readonly,volume-nocopy -e OLLAMA_MODELS=/models -e OLLAMA_NO_CLOUD=1 -e OLLAMA_NUM_PARALLEL=1 -e OLLAMA_MAX_LOADED_MODELS=1 -e OLLAMA_HOST=127.0.0.1:11434 $img serve
if ($LASTEXITCODE -ne 0 -or $cid -notmatch '^[a-f0-9]{64}$'){ throw 'Unable to start isolated server' }
try {
    Start-Sleep -Seconds 2
    $baseline=docker exec $cid cat /sys/fs/cgroup/memory.current
    if($LASTEXITCODE -ne 0){throw 'Unable to read server baseline'}
    $output=docker run --pull=never --rm --name mag-v6-lesson-03-client --network "container:$cid" --read-only --tmpfs /tmp:rw,size=8m --memory=192m --cpus=0.25 --mount "type=bind,source=$PSScriptRoot,target=/lab,readonly" -w /lab --entrypoint python $cli -B local_case.py
    if($LASTEXITCODE -ne 0){throw 'Unable to complete ten practice labels'}
    $peak=docker exec $cid cat /sys/fs/cgroup/memory.peak
    if($LASTEXITCODE -ne 0){throw 'Unable to read server peak'}
    $output | Set-Content -Encoding ascii .\case.json
    @($baseline, $peak) | Set-Content -Encoding ascii .\memory.txt
    Write-Output 'Recorded all ten labels'
} finally { docker stop --time 2 $cid | Out-Null }
