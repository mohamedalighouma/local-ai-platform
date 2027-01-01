$ErrorActionPreference='Continue'
Set-Location $PSScriptRoot
$log=Join-Path $PWD 'state\activation.log'
function Status($m) {Add-Content -Path $log -Value ("{0} {1}" -f (Get-Date -Format o),$m)}
$lock=Join-Path $PWD 'state\activation.lock'
try {$lockHandle=[IO.File]::Open($lock,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::Write,[IO.FileShare]::None)} catch {Status 'Activation already running';exit 1}
try {
  Status 'Waiting for local Buffer API key and verified personal channel; no credentials logged.'
  $deadline=(Get-Date).AddHours(24)
  while ((Get-Date) -lt $deadline) {
    $cfg=[IO.File]::ReadAllText((Join-Path $PWD '.env'))
    if ($cfg -match '(?m)^BUFFER_API_KEY=[^\r\n\s]+' -and $cfg -match '(?m)^BUFFER_CHANNEL_ID=[^\r\n\s]+' -and $cfg -match '(?m)^BUFFER_ORG_ID=[^\r\n\s]+') {break}
    Start-Sleep -Seconds 20
  }
  if ((Get-Date) -ge $deadline) {throw 'Configuration was not entered within 24h; run Activate-Publishing.ps1 again after setup.'}
  if (Test-Path state\PAUSE) {throw 'Local pause exists. No posting.'}
  docker compose run --rm -T writer verify 2>&1 | ForEach-Object {Status $_}
  if ($LASTEXITCODE -ne 0) {throw 'Buffer connection verification failed; no posting.'}
  if (!(Test-Path state\probe-confirmation.json)) {
    $scriptMount=("{0}\publish_probe.py:/app/publish_probe.py:ro" -f $PWD.Path)
    $postMount=("{0}\probe_post.json:/probe_post.json:ro" -f $PWD.Path)
    docker compose run --rm -T -v $scriptMount -v $postMount --entrypoint python writer /app/publish_probe.py 2>&1 | ForEach-Object {Status $_}
    if ($LASTEXITCODE -ne 0) {throw 'Probe failed or remains unconfirmed. No automatic retries or live campaign; inspect Buffer.'}
  }
  $receipt=Get-Content state\probe-confirmation.json -Raw | ConvertFrom-Json
  if ($receipt.status -ne 'sent' -or !$receipt.url) {throw 'No confirmed LinkedIn post URL.'}
  Status ("Public probe confirmed: "+$receipt.url)
  $cfg=[IO.File]::ReadAllText((Join-Path $PWD '.env'))
  $cfg=[regex]::Replace($cfg,'(?m)^MODE=.*$','MODE=live')
  if ($cfg -notmatch '(?m)^AI_REVIEW_REQUIRED=') {$cfg+="`nAI_REVIEW_REQUIRED=true"}
  if ($cfg -notmatch '(?m)^OLLAMA_MODEL=') {$cfg+="`nOLLAMA_MODEL=qwen3:4b"}
  $tmp=Join-Path $PWD '.env.activation.tmp'
  [IO.File]::WriteAllText($tmp,$cfg,[Text.UTF8Encoding]::new($false))
  Move-Item -Force $tmp .env -ErrorAction Stop
  docker compose up -d --force-recreate writer 2>&1 | ForEach-Object {Status $_}
  if ($LASTEXITCODE -ne 0) {throw 'Writer startup failed; check Docker Compose.'}
  Status 'Live campaign worker started with mandatory Ollama review gate.'
} catch {Status ("BLOCKED: "+$_.Exception.Message); exit 1} finally {$lockHandle.Dispose()}
