@echo off
setlocal
cd /d "%~dp0"
echo KUBERNETES MOTION 2027 - Buffer activation
echo This will verify your personal profile, publish one authorized bonus video, and enable the 2027 worker only after confirmed delivery.
echo Create your private key in Buffer Settings ^> API. Paste it only in the hidden local prompt.
docker compose run --rm -v "%CD%:/config" -v "%CD%\setup_buffer.py:/app/setup_buffer.py:ro" --entrypoint python writer /app/setup_buffer.py
if errorlevel 1 goto failed
docker compose run --rm -T -v "%CD%\publish_probe.py:/app/publish_probe.py:ro" -v "%CD%\probe_post.json:/probe_post.json:ro" --entrypoint python writer /app/publish_probe.py
if errorlevel 1 goto failed
docker compose run --rm -T -v "%CD%:/config" -v "%CD%\setup_buffer.py:/app/setup_buffer.py:ro" --entrypoint python writer /app/setup_buffer.py activate
if errorlevel 1 goto failed
docker compose up -d --force-recreate writer
if errorlevel 1 goto failed
echo DONE - Live automation enabled. View state\probe-confirmation.json for the real LinkedIn link.
pause
exit /b 0
:failed
echo STOPPED - No blind retry. Review the error and Buffer queue before another attempt.
pause
exit /b 1
