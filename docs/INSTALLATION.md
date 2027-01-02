# Install the workshop

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


Use a fresh checkout in a writable location. Keep existing production directories separate. A GPU, Python on the host, Kubernetes, cloud accounts and model weights are unnecessary for the samples.

## Windows

1. Open Windows PowerShell. Check for existing tools with the commands below. Install only missing packages. Use [Git for Windows](https://git-scm.com/downloads/win), [Node.js 24](https://nodejs.org/en/download), and a [Windows FFmpeg build](https://ffmpeg.org/download.html) containing FFprobe and libx264. Add the FFmpeg bin directory to your user PATH if needed.
2. For V3 through V5 or calendar work, install [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) with its Linux backend. Follow the installer prompts for virtualization and WSL. Start Docker and wait for the engine.
3. Reopen PowerShell. Run the checks below. If PowerShell blocks npm.ps1, type npm.cmd instead of npm. The workshop needs no PowerShell policy changes.

~~~powershell
git --version
node --version
npm.cmd --version
ffmpeg -version
ffprobe -version
ffmpeg -hide_banner -encoders 2>&1 | Select-String libx264
docker info --format '{{.OSType}}'
docker compose version
~~~

Expect Node v24.x, an encoder named libx264, Linux containers and Compose v2 or newer. Skip Docker checks for V6 alone. The tour also uses drawtext.

## Linux (Debian or Ubuntu)

~~~sh
sudo apt-get update
sudo apt-get install -y git ffmpeg
~~~

Install Node 24 with npm from the [Node distribution](https://nodejs.org/en/download). For the older engines use the [Docker Engine guide](https://docs.docker.com/engine/install/) for your distribution with the Compose plugin. Confirm that your account can run Docker.

~~~sh
git --version
node --version
npm --version
ffprobe -version
ffmpeg -hide_banner -encoders | grep libx264
docker info --format '{{.OSType}}'
docker compose version
~~~

## Clone and prepare

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
git status --short
docker build -t lap-history-tests -f tests/Dockerfile tests
npm ci --prefix motion-studio-v6
~~~

A clean checkout produces no status lines. Skip the Docker build for V6 alone or the npm install for V3 through V5. Use the committed lockfile. Do not copy node_modules between operating systems. The Python image installs the [test pins](../tests/requirements.txt). Building pulls a base image and wheels. The actual Python render has no external network.

Continue to [the first video](FIRST-VIDEO.md). If clone fails, check account access with Git Credential Manager. Keep tokens out of URLs.
