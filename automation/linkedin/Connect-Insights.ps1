$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
Set-Location $PSScriptRoot
$session='motion-buffer-login'
docker run -d --name $session --security-opt no-new-privileges --cap-drop ALL --shm-size=256m --memory=1500m --cpus=1 -p 127.0.0.1:6081:6080 -v "linkedin-2027-n8n_insights_profile:/profile" -v "${PWD}/insights:/service:ro" --entrypoint sh linkedin-2027-n8n-insights /service/login.sh
$result=docker wait $session
docker rm $session
if($result -ne '0'){throw 'Buffer authentication incomplete'}
docker compose exec -T insights python -c "import urllib.request as u;print(u.urlopen(u.Request('http://localhost:8070/collect',data=b''),timeout=150).read())"
docker compose exec -T audit python -c "import urllib.request as u;print(u.urlopen(u.Request('http://localhost:8090/weekly',data=b''),timeout=60).read())"


