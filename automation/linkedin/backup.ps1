$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$day=Get-Date -Format yyyyMMdd
$folder="backup/$day"
[void][IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot $folder))
docker compose exec -T db pg_dump -U motion -Fc -f /tmp/night.dump
if($LASTEXITCODE){throw 'dump failed'}
docker compose exec -T db pg_restore -l /tmp/night.dump | Out-Null
if($LASTEXITCODE){throw 'dump invalid'}
docker compose cp db:/tmp/night.dump "$folder/motion.dump"
if($LASTEXITCODE){throw 'copy failed'}
docker compose exec -T audit python -c "import sqlite3;sqlite3.connect('file:/state/motion-2027.sqlite3?mode=ro',uri=True).backup(sqlite3.connect('/backup/$day/ledger.db'))"
if($LASTEXITCODE){throw 'ledger failed'}
$source='../Kubernetes-Motion-2027'
Copy-Item "$source/state/calendar.csv","$source/state/approval-integrity.json","$source/motion/copy.json" $folder
Compress-Archive -Path "$source/state/ollama-review" -DestinationPath "$folder/reviews.zip" -Force
[IO.File]::WriteAllText("$PSScriptRoot/$folder/config.dpapi",((Get-Content .env -Raw | ConvertTo-SecureString -AsPlainText -Force) | ConvertFrom-SecureString))
Copy-Item extension/motion/copy.json "$folder/extension.json"
Compress-Archive -Path extension/state/ollama-review,extension/motion/*.mp4 -DestinationPath "$folder/extension.zip" -Force
docker compose exec -T db psql -U motion -c "COPY (SELECT id,due AT TIME ZONE 'Europe/Paris' AS paris,due AS utc,caption FROM campaign.calendar ORDER BY due) TO STDOUT WITH CSV HEADER" | Set-Content "$folder/complete-calendar.csv"
if($LASTEXITCODE){throw 'calendar failed'}
docker compose exec -T crosspost python -c "import sqlite3;sqlite3.connect('file:/data/routes.db?mode=ro',uri=True).backup(sqlite3.connect('/data/snapshot.db'))"
if($LASTEXITCODE){throw 'crosspost backup failed'}
Copy-Item cross-data/snapshot.db "$folder/crosspost.db" -Force
