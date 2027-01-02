# Motion Studio v3 — A shared clock for two voices

[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v3/v3.mp4)

A single checkout lesson established the shared clock used by later bilingual films. Start here to understand time alignment before adding a live experiment.

![The mystery of the blue checkout at four seconds](../../docs/previews/v3.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["course.json and lesson.json"]
  A --> B["voice.py and Piper"]
  B --> C["align.py shared clock"]
  C --> D["animate.Scene"]
  D --> E["complete.py master"]
~~~

The diagram describes the production path. The workshop exercises the visual engine with a temporary clock and skips narration and publication.

## From a clean machine to v3.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](lesson.json) and [the implementation](animate.py). Read the first items array alongside the two narration fields. Imagine that the French recording finishes later. If the scene changes at the English boundary, the French listener loses the last clue. Alignment gives both voices one scene boundary.
4. Run this check from the root in PowerShell or Bash. The expected result is OK. This selects the companion suite. The [full regression run](../../docs/runbooks/README.md) includes extended tests.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v3:/engine:ro" -w /engine/companion --entrypoint python lap-history-tests -m unittest discover
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v3 1
node workshop/first-video.cjs v3
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Follow the mystery title into the first evidence card. Compare the chapter label with the first entry in course.json.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

Keep chapter indices one-based. Carry the story and its evidence into V4 as a new reviewed case. The V3 clock alone cannot prove a port mismatch.

## Historical implementation

![A shared clock for two voices](../../docs/infographics/v3.svg)

Build a bilingual debugging workshop around Blue Checkout. The V2 drawing primitives survive inside this developer preview. There is no separate V2 checkout.

## How the pipeline works

studio.py checks the authored story and exercises. voice.py pins Norman and Tom ONNX models and keys cached speech by text, language and model. align.py measures both takes before assigning a common scene duration. Pillow and NumPy generate 1080p frames at 12 fps. complete.py assembles chapters and checks the subtitle round trip.

## Evidence

The master contains two AAC and two selectable text tracks. The report lists 21,600 frames. A separate English upload input and a different download with the same title are excluded from the master count.

## Failure handling and limits

18 companion and clinic tests passed. Reuse a chapter only if the stored input and output hashes match. The rules do not certify new scripts or perform translation.

## Inspect the implementation

[studio.py](../../versions/v3/studio.py) · [voice.py](../../versions/v3/voice.py) · [align.py](../../versions/v3/align.py) · [complete.py](../../versions/v3/complete.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
