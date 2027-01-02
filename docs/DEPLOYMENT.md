# Local deployment

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


## Select a workload

| Workload | Runtime | Writes | Network |
|---|---|---|---|
| V3–V5 preview | One Python container, host Node and FFmpeg | Temporary job | Disabled in renderer |
| V6 pilot excerpt | Host Node and FFmpeg | Temporary job | No service required after npm install |
| Planner | Root Compose service | Ephemeral /state | Disabled at runtime |
| Historical production | Host-specific workers and adapters | External media and ledgers | Varies by component |

Use [Quickstart](QUICKSTART.md) for video. This repository has no tested Kubernetes deployment. Kubernetes is the subject of the lessons.

## Preview a calendar

From the repository root with Docker running, execute each command separately.

~~~sh
docker compose config -q
docker compose build planner
docker compose run --rm planner
docker compose run --rm --entrypoint python planner -m unittest test_motion
~~~

Expect LOCAL ONLY, 260 English slots and 17 tests. The container uses a read-only filesystem, a temporary state mount, half a CPU and 256 MiB memory. Exiting removes its calendar.

## Keep the CSV without installing Python on Windows

~~~powershell
$folder = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("calendar-" + [guid]::NewGuid()))
docker compose run --rm -v "$($folder.FullName):/export" -e STATE_DIR=/export planner
if ($LASTEXITCODE) { throw 'Planner failed' }
(Import-Csv "$folder/calendar.csv").Count
(Get-ChildItem "$folder/outbox" -Filter *.txt).Count
$folder.FullName
~~~

Expect two counts of 260. Open calendar.csv and compare a row with its matching outbox caption. The application prints a generic state path even when STATE_DIR is overridden. A planned slot does not imply a rendered or delivered video.

## Inspect n8n without enabling publication

1. Read the [workflow inventory](../automation/README.md). Select a single JSON file under automation/linkedin/flows. Inspect triggers, destinations and expressions as text.
2. If you have an isolated n8n test instance, use its workflow import control for a single workflow object. For an array export, first extract a single object into a separate test file. Leave the imported workflow inactive and disconnected from real credentials.
3. Replace external actions with local test outputs and use a manual trigger in a disposable copy. Check that the input ID survives the transformation once. Review retry and duplicate handling before connecting anything.
4. Production scheduling also requires the audit service, PostgreSQL lock, writer state and authorized destinations. The export contains 23 inactive templates. Integration and live publishing are outside the verified workshop.

Do not run the nested writer stack as a substitute for the root sandbox. See [operations](runbooks/README.md) for recovery.
