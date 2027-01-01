param([Parameter(Mandatory)][string]$Payload)
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location $PSScriptRoot
docker compose cp ./buffer_counts.py audit:/tmp/buffer_counts.py
$Payload | docker compose exec -T audit python /tmp/buffer_counts.py
docker compose exec -T audit python -c "import urllib.request as u;print(u.urlopen(u.Request('http://localhost:8090/weekly',data=b''),timeout=60).read().decode())"
