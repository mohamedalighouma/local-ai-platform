# Motion Studio v4 — Evidence before animation

## Full episode · The Checkout That Vanished

The historical experiment lasts 210 seconds. This new adaptation uses the V4 engine with the 80-scene V4.3 project 01 script, dialogue and timing. The original short film remains a separate experiment. V4 averages the two answer times, whereas V4.3 uses the later cue.

[v4-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v4
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v4.3/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["v4 MotionScene"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v4 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4/v4.mp4)

V4 separates a reproducible loopback observation from the explanation on screen. Use it to teach why a running application can still be unreachable.

![The app is up. Why is checkout down? at four seconds](../../docs/previews/v4.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["case.json"]
  A --> B["demo.py loopback"]
  B --> C["evidence.py transcript"]
  C --> D["motifs.MotionScene"]
  D --> E["bilingual player"]
~~~

The full pipeline records evidence before drawing the lesson. The workshop uses the opening in case.json.

## From a clean machine to v4.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](case.json) and [the implementation](demo.py). Compare the course and scenes keys. Find the destination in the opening question, then inspect the listener and client in demo.py. A connection refusal occurs before an HTTP response. Distinguish it from a 404 returned by a reachable handler.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v4:/engine:ro" -w /engine --entrypoint python lap-history-tests -m unittest test_demo
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v4 1
node workshop/first-video.cjs v4
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Look for the opening question and the destination clue. The preview reads the authored case. The separate test below exercises loopback in its own network namespace.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

Move reviewed cases into separate project directories for V4.3. Keep each evidence file with its own inputs. Avoid binding the historical ports on your host.

## Historical implementation

![Evidence before animation](../../docs/infographics/v4.svg)

Show why a healthy listener can still produce a failed request. The planner used seven curated references for ten candidate outlines. Only One Wrong Port is counted as a film.

## How the pipeline works

demo.py observes loopback refusal, HTTP success and absent evidence. evidence.py turns the results into lesson data. adaptive.py reuses static layers. Piper and ONNX Runtime feed the bilingual timing and FFmpeg path.

## Evidence

The decode log records 2,520 frames, 49 English and 46 French subtitle cues. The roadmap reports 298 reused frames. No speed improvement was measured.

## Failure handling and limits

Eight tests passed in isolated Linux networking. On Windows the occupied-port and connection behavior differed. Use the container for repeatability. The 450 MiB workspace applied to the short cut. The lab models one hop without a cluster.

## Inspect the implementation

[demo.py](../../versions/v4/demo.py) · [evidence.py](../../versions/v4/evidence.py) · [adaptive.py](../../versions/v4/adaptive.py) · [test_demo.py](../../versions/v4/test_demo.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
