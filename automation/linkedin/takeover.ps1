param([Parameter(Mandatory)][ValidateSet("Approved2027")]$Approval)
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location $PSScriptRoot
$writer='kubernetes-motion-2027-writer-1'
function Test-CampaignReadiness {
 docker compose exec -T audit python -c "import urllib.request as u
for t in ('inventory','auth','duplicates','recovery','health'):
 print(t,u.urlopen(u.Request('http://localhost:8090/'+t,data=b''),timeout=300).read())"
}
Test-CampaignReadiness
if(Test-Path ../Kubernetes-Motion-2027/state/PAUSE){throw 'Campaign paused'}
if((docker inspect $writer --format '{{.State.Running}}') -ne 'true'){throw 'Check writer ownership'}
./backup.ps1
docker update --restart=no $writer
docker stop -t 180 $writer
if((docker inspect $writer --format '{{.State.Running}}') -ne 'false'){throw 'Old writer still running'}
Test-CampaignReadiness
if((docker compose exec -T db psql -U motion -Atc 'select count(*) from campaign.gaps') -ne '0'){throw 'Calendar gaps'}
Copy-Item production.yaml compose.override.yaml -ErrorAction Stop
docker compose up -d audit
Start-Sleep -Seconds 4
Test-CampaignReadiness
