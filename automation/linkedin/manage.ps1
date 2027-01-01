param([ValidateSet("pause","resume","status")]$Action="status")
Set-Location $PSScriptRoot
$flag=Join-Path $env:LOCALAPPDATA 'Kubernetes-Motion-2027/state/PAUSE'
if($Action -eq 'pause'){New-Item $flag -ItemType File -Force | Out-Null}
if($Action -eq 'resume' -and (Test-Path $flag)){Remove-Item -LiteralPath $flag}
"Local scheduling paused = $(Test-Path $flag). Existing Buffer queue unaffected."
docker compose ps
