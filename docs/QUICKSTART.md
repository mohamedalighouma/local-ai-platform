# Render a lesson locally

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


Choose V6 for a character scene without Docker. Choose V3 for the Python renderer. Both routes use Node.js 24 and FFmpeg. [Install the tools](INSTALLATION.md) before starting. Initial downloads need internet access.

## 1. Get the code

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
~~~

## 2. Make a V6 scene

~~~sh
npm ci --prefix motion-studio-v6
node workshop/first-video.cjs v6.0
~~~

If PowerShell blocks npm.ps1, run `npm.cmd ci --prefix motion-studio-v6` and repeat the Node command. The last line is an absolute path ending in v6.0.mp4. Open it in your video player. You should see the pilot characters move. Silent playback is intentional.

![V6 sample](previews/v6.0.jpg)

## 3. Try the Python engine

Start Docker with Linux containers. Stay at the repository root.

~~~sh
docker build -t lap-history-tests -f tests/Dockerfile tests
node workshop/first-video.cjs v3
~~~

Look for the blue checkout mystery. The scene uses the historical Pillow renderer. The test image supplies Python, Pillow and NumPy.

## 4. Continue

[Save the clip and add speech](FIRST-VIDEO.md), [choose another version](VERSIONS.md) or [solve an error](TROUBLESHOOTING.md). The root Compose command runs a separate calendar planner. It never starts a renderer.
