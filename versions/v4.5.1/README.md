# Motion Studio v4.5.1 — A more legible checkout lesson

## Full episode · Checkout redesign

The premium scene dispatcher uses the measured clock for 80 scenes. Compare the question and its reveal with the next edition, which shares the identical narration asset.

[v4.5.1-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.5.1-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v4.5.1
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v4.5.1/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["v4.5.1 MotionScene"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v4.5.1 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.5.1/v4.5.1.mp4)

V4.5.1 revisits the first field test. It gives the learner time to predict a result before the next piece of evidence appears.

![Would you restart the app? at four seconds](../../docs/previews/v4.5.1.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["reviewed lesson"]
  A --> B["voice.py phrasing"]
  B --> C["align.py timing"]
  C --> D["premium.py composition"]
  D --> E["motion frames"]
~~~

The diagram describes the production path. The workshop exercises the visual engine with a temporary clock and skips narration and publication.

## From a clean machine to v4.5.1.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](projects/01/lesson.json) and [the implementation](premium.py). Find scene 1 in SPECIAL and follow the dispatch in motifs.py. Compare the opening with V4.3. Read the English and French phrases aloud and identify the word that should coincide with the reveal. The synthetic timing used here cannot establish speech sync.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v4.5.1:/engine:ro" -w /engine --entrypoint python lap-history-tests -m unittest test_engine
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v4.5.1 1
node workshop/first-video.cjs v4.5.1
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Pause on the question and inspect the visual hierarchy. The learner should see the decision before having to read the explanation.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

When moving to V4.6 preserve the question, then author the camera and checkpoint cues independently. A matching title does not guarantee matching cue numbers.

## Historical implementation

![A more legible checkout lesson](../../docs/infographics/v4.5.1.svg)

Rework the first checkout lesson with new motion layouts and more deliberate speech. The export is a revision of episode 01.

## How the pipeline works

premium.py draws the new layouts offline. align.py handles pauses and spectral softening. voice.py adapts pronunciation while keeping the EN/FR Piper model pins. The renderer retains the V4 chapter checkpoint contract.

## Evidence

One 1,800-second export matched the release hash. Production.json records 1,753.228 seconds of build time. The separate V4.5 download is not treated as this source revision.

## Failure handling and limits

Sixteen tests passed, including breathing, sibilance, pronunciation and duplicate narration. Preserve the engine lock before reusing a job. Numeric signal checks cannot assess native fluency.

## Inspect the implementation

[premium.py](../../versions/v4.5.1/premium.py) · [align.py](../../versions/v4.5.1/align.py) · [voice.py](../../versions/v4.5.1/voice.py) · [test_engine.py](../../versions/v4.5.1/test_engine.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
