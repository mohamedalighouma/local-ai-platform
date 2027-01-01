$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$all = @(Get-Content motion\copy.json -Raw -Encoding UTF8 | ConvertFrom-Json)
$reviews = @(Get-ChildItem state\ollama-review -Filter *.json | ForEach-Object {
  try { Get-Content $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json } catch {}
} | Where-Object { $_.review_version -eq 3 -and $_.model -eq 'qwen3:8b' })
$passed = @($reviews | Where-Object { $_.status -eq 'pass' }).Count
$held = @($reviews | Where-Object { $_.status -eq 'hold' }).Count
$repaired = @($reviews | Where-Object { $_.revised -eq $true }).Count
Write-Output "Kubernetes Motion 2027: $($all.Count) videos / $passed approved / $held held / $($all.Count-$passed-$held) pending / $repaired repaired"
if (Test-Path state\review-calibration.json) {
  $cal = Get-Content state\review-calibration.json -Raw | ConvertFrom-Json
  Write-Output "Qwen3 8B calibration: $($cal.passed)"
}
if (Test-Path state\performance.csv) {
  $performance = @(Import-Csv state\performance.csv | Where-Object { $_.slot -ne 'bonus-2026-service-selector' })
  Write-Output "Campaign: $(@($performance | Where-Object { $_.status -eq 'scheduled' }).Count) scheduled / $(@($performance | Where-Object { $_.status -eq 'sent' }).Count) confirmed sent"
}
docker ps --filter name=kubernetes-motion-2027-writer --filter name=mag-kubernetes-review-v3 --filter name=mag-kubernetes-ollama --format '{{.Names}} {{.Status}}'
docker logs --tail 5 mag-kubernetes-review-v3
docker logs --tail 8 kubernetes-motion-2027-writer-1
