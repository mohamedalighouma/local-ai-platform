# Motion Studio v4.7 — Make the failure reproducible

## Full episode · Gateway replay

Project preparation reproduces the local evidence. Look for the direct and gateway responses in scene 75. Check the repair against the subsequent evidence.

[v4.7-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.7-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v4.7
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v4.7/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["v4.7 MotionScene"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v4.7 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.7/v4.7.mp4)

V4.7 connects the cluster drawing to command output and a repeatable gateway experiment. This workshop selects scene 75 to show the comparison.

![One cart. Two different answers. at four seconds](../../docs/previews/v4.7.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["lab.py and demo.py"]
  A --> B["project.prepare checks"]
  B --> C["gateway transcript"]
  C --> D["gateway46 and stage46"]
  D --> E["scene 75"]
~~~

The diagram describes the production path. The workshop exercises the visual engine with a temporary clock and skips narration and publication.

## From a clean machine to v4.7.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](projects/01/expected.json) and [the implementation](projects/01/lab.py). Find gateway in expected.json. The direct request returns 200 with cart-v7. The broken upstream returns 503 with upstream-refused. After repair the gateway returns 200 with cart-v7. A 503 here comes from the gateway and does not prove that the cart process died.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v4.7:/engine:ro" -w /engine --entrypoint python lap-history-tests -m unittest test_engine
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v4.7 1
node workshop/first-video.cjs v4.7
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Compare the two responses. In project.py find the check against s[74]. Python counts from zero, so the learner sees scene 75. Other scenes use terminal47.py and cluster47.py.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

For V5 convert observations into explicit release criteria. Preserve the distinction between a connection failure, a gateway error and a business-level failure.

## Historical implementation

![Make the failure reproducible](../../docs/infographics/v4.7.svg)

Turn the checkout explanation into an interactive troubleshooting exercise. The learner can compare direct and gateway observations.

## How the pipeline works

projects/01/lab.py supplies the executable experiment. terminal47.py replays observed output. The browser lab pauses playback and models the change from upstream port 8081 to 8080. EN/FR audio and captions retain the V4 timing pipeline.

## Evidence

One 1,800-second master matched the hash. Production time was 1,478.727 seconds. The archived player test reports bilingual playback, replay and ten answers at widths of 375 and 1,366 pixels.

## Failure handling and limits

Sixteen engine tests passed. The player report is historical. A local refusal does not establish a production routing diagnosis. Recheck evidence and engine locks before reuse.

## Inspect the implementation

[projects/01/lab.py](../../versions/v4.7/projects/01/lab.py) · [terminal47.py](../../versions/v4.7/terminal47.py) · [test_player.cjs](../../versions/v4.7/test_player.cjs) · [test_engine.py](../../versions/v4.7/test_engine.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
