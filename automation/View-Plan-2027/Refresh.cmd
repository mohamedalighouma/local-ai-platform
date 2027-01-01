@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "SNAPTMP=%CD%\snapshot-%RANDOM%-%RANDOM%.tmp"
if exist "%SNAPTMP%" goto failed
docker exec -i mag-kubernetes-youtube-publish python -B - < snapshot.py > "%SNAPTMP%"
if errorlevel 1 goto failed
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $a=[IO.File]::ReadAllText($env:SNAPTMP).Trim(); $snap=ConvertFrom-Json -InputObject $a; if ($snap.schema -ne 1 -or $snap.mapping -ne 'edecb6ae34e3fb3113f6e7c5f2ba84a1ef3eb196c44d8b98e14ec687e7bc29cb' -or $a.Contains([string][char]60)){throw 'Invalid snapshot'}; $html=[IO.File]::ReadAllText((Join-Path $PWD 'View-Plan-2027.html')); $marker='id='+[char]34+'receipt'+[char]34; $at=$html.IndexOf($marker); if($at -lt 0){throw 'Missing receipt data'}; $i=1+$html.IndexOf([char]62,$at); $j=$html.IndexOf(([string][char]60+'/script'+[char]62),$i); if($j -le $i){throw 'Invalid template'}; $next=$html.Substring(0,$i)+$a+$html.Substring($j); $dst=Join-Path $PWD 'Live.html'; $tmp=$env:SNAPTMP+'.html'; [IO.File]::WriteAllText($tmp,$next,[Text.UTF8Encoding]::new($false)); if([IO.File]::Exists($dst)){if(-not [IO.File]::ReadAllText($dst).Contains($marker)){throw 'Unexpected Live file'}; [IO.File]::Replace($tmp,$dst,($tmp+'.bak')); [IO.File]::Delete($tmp+'.bak')}else{[IO.File]::Move($tmp,$dst)}; Write-Output ('Refreshed local receipts '+$snap.date+'  paths '+($snap.diskCounts -join '/'))"
if errorlevel 1 goto failed
del "%SNAPTMP%"
popd
exit /b 0
:failed
echo Refresh stopped. Existing pages may be stale. Review the calendars and Docker status before using receipts.
popd
exit /b 1
