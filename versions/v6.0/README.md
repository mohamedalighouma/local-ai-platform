# Motion Studio v6.0 — Coordinate two language queues

## Full episode · The Fifth Move

Use Season 01 Module 01 for a full story. The 25-second opening precedes 1,775 seconds of Canvas animation. English and Arabic are separate productions, each with its own dialogue and captions.

[v6.0-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v6.0-30min.mp4) · [v6.0-ar-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v6.0-ar-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v6.0
node production/episode.cjs v6.0-ar
~~~

3. For a fresh render instead, use the locked Canvas install and an FFmpeg build with libx264. The launcher installs Canvas on first use. Follow the [measured clock](../../production/cues/v6.0/1.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Eight chapter sheets"] --> B["Season director and Canvas"]
  B --> C["H.264 picture"]
  D["Original EN or AR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v6.0 source
node production/episode.cjs v6.0-ar source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v6.0/v6.0.mp4)

V6 introduces a recurring cast and shot choreography. The short pilot, English season and Arabic season have distinct inputs and validation rules.

![The CrashLoopBackOff Mystery at four seconds](../../docs/previews/v6.0.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["shots.txt"]
  A --> B["director.cjs"]
  B --> C["sets and cast"]
  C --> D["Canvas frames"]
  D --> E["FFmpeg and QA"]
~~~

The director reads the camera and actor cues. The preview adapter samples the visual track without starting a production queue.

## From a clean machine to v6.0.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Node.js 24 and FFmpeg with libx264. Docker is optional for this clip. Open a terminal in a writable folder.
2. Clone once and install the locked Canvas dependencies. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
npm ci --prefix motion-studio-v6
~~~

3. Inspect [the input](../../motion-studio-v6/shots.txt) and [the implementation](../../motion-studio-v6/director.cjs). Read the first shot as time, set, key, cast, zoom and action. Follow actor positions into cast.cjs. The adapter stages a separate pilot with empty dialogue and lip arrays. Sampling every second 24 fps frame preserves the clock at 12 fps.
4. Run this check from the root in PowerShell or Bash. Change into the queue directory first so that relative fixtures resolve.

~~~sh
cd motion-studio-v6/Season-01-AR
node test-queue.cjs
cd ../..
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v6.0 1
node workshop/first-video.cjs v6.0
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Inspect the staging and character movement. Resting mouths are intentional. The archive excludes generated speech. The season queue test below should report 15 modules and 12 blocked paths.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

Keep the original 300-second story distinct from the 322-second opening revision and 1,800-second season episodes. A new story needs new blocking, dialogue, cues and QA.

## Historical implementation

![Coordinate two language queues](../../docs/infographics/v6.0.svg)

Move from lab explanations to a recurring cast and a bilingual interactive season. The existing motion-studio-v6 source path remains canonical.

## How the pipeline works

Node.js Canvas draws scenes. English speech loads one Piper model at a time. The Arabic worker runs Supertonic 3 through ONNX Runtime at 24 kHz with four speaker presets and seven steps. The opening retains English vocals with Arabic text. FFmpeg mixes the timelines and FFprobe checks stream structure.

## Evidence

The pilot and its opening revision run 300 and 322 seconds. Separately, 29 season QA files plus English special 03 cover 30 half-hour versions. The season hashes matched. The special also matched the SHA-256 in QA.md.

## Failure handling and limits

The Arabic queue simulation completed 15 modules and 12 blocked paths. Wait for the English prerequisite and reconcile locks before restart. The optional story adapter needs an independent inference test. No live transfer ran during recovery.

## Inspect the implementation

[pipeline.cjs](../../motion-studio-v6/pipeline.cjs) · [Season-01/engine/speech.py](../../motion-studio-v6/Season-01/engine/speech.py) · [Season-01-AR/engine/arabic.py](../../motion-studio-v6/Season-01-AR/engine/arabic.py) · [Season-01-AR/test-queue.cjs](../../motion-studio-v6/Season-01-AR/test-queue.cjs)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
