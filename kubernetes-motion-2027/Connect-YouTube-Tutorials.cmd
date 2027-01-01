@echo off
setlocal
cd /d "%~dp0"
echo Kubernetes Motion 2027 - YouTube weekly tutorial authorization
if not exist "youtube\secrets\client_secret.json" (
  echo Create a Google Cloud project, enable YouTube Data API v3, and create a Desktop OAuth client.
  echo Save its downloaded JSON as:
  echo %~dp0youtube\secrets\client_secret.json
  echo Set OAuth consent publishing status to In production for persistent refresh tokens.
  start "" "https://console.cloud.google.com/apis/library/youtube.googleapis.com"
  pause
  exit /b 1
)
echo Choose the already-connected dali YouTube channel in Google consent.
docker run --rm -it --name mag-yt-oauth -p 127.0.0.1:8765:8765 -v "%CD%\youtube\secrets:/ytsecrets" -v "%CD%\youtube\yt_common.py:/work/youtube/yt_common.py:ro" -v "%CD%\youtube\yt_direct.py:/work/youtube/yt_direct.py:ro" --entrypoint python kubernetes-motion-2027-writer:latest /work/youtube/yt_direct.py
if errorlevel 1 (
  echo Authorization did not complete. No tutorial was uploaded.
  pause
  exit /b 1
)
docker restart mag-kubernetes-youtube-publish
echo Authorization succeeded. The publisher will schedule approved tutorials.
pause
