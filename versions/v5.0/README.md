# Motion Studio v5.0 — Localize the picture and the voice

## Full episode · Episode 11

The engine collects the release fixture and paints 75 scenes. English labels are drawn into the picture. Use the selectable French narration and subtitles for the second language.

[v5.0-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v5.0-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v5.0
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v5.0/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["Evidence and picture.Shot"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v5.0 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v5.0/v5.0.mp4)

V5 adds a release decision lab, French screen localization and separate batch workers. The workshop uses the English Episode 11 engine, independent of the mini tutorial batches.

![Would you ship this release? at four seconds](../../docs/previews/v5.0.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["lab/replay.json"]
  A --> B["gate.py cases"]
  B --> C["evidence.collect"]
  C --> D["picture.Shot"]
  D --> E["Episode 11 frames"]
~~~

The diagram describes the production path. The workshop exercises the visual engine with a temporary clock and skips narration and publication.

## From a clean machine to v5.0.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](lab/replay.json) and [the implementation](picture.py). Compare phase with the readiness of the EndpointSlice in early. Follow gate.py into evidence.collect and find the case key in lesson.json. The worker collects real local command results. The scenario is a fixture and contacts no production cluster.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v5.0:/engine:ro" -w /engine/Production-2027 --entrypoint python lap-history-tests -m unittest discover
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v5.0 1
node workshop/first-video.cjs v5.0
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Check that LAB 011 and the release question appear. Inspect Edition-FR/picture_fr.py to see how text painted into a frame differs from a subtitle track.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

Keep the French edition and the credited and uncredited batch directories distinct. V6 uses a cast and shot list, so storyboard a new scene instead of reusing a V5 batch receipt.

## Historical implementation

![Localize the picture and the voice](../../docs/infographics/v5.0.svg)

Expand On-Call Lab from bilingual playback to French-localized visuals and scheduled batches of shorter lessons.

## How the pipeline works

Edition-FR/edition.py rebuilds pictures against the checked episode 11 audio. FFmpeg remaps French audio and subtitles first. Production-2027/worker.cjs checks competing jobs and launches an offline read-only worker with three CPUs and 2,300 MiB. The batch Studio workers use Piper narration, authored boards, horizontal and vertical encodes, then audit receipts.

## Evidence

Episode 11 French QA records 43,200 frames, 75 scenes, 15 chapters and 300 visual tests. Two batch reports cover 800 five-minute outputs. Episode 13 also has distinct credited and uncredited encodes. See the multilingual inventory for counting rules.

## Failure handling and limits

Six release-selector tests passed, including French CLI output. The uncredited 51–200 tree was incomplete. Never resume it against the credited output. Batch masters use external captions. The reports do not certify publication.

## Inspect the implementation

[Edition-FR/edition.py](../../versions/v5.0/Edition-FR/edition.py) · [Edition-FR/picture_fr.py](../../versions/v5.0/Edition-FR/picture_fr.py) · [Production-2027/worker.cjs](../../versions/v5.0/Production-2027/worker.cjs) · [Production-2027/verify.py](../../versions/v5.0/Production-2027/verify.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
