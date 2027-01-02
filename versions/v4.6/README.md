# Motion Studio v4.6 — Direct the viewer’s attention

## Full episode · Directed checkout

The opening, stage, quiz and gateway modules use the recorded cue positions. The audio and captions match V4.5.1 byte for byte. The picture layer is unique to V4.6.

[v4.6-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.6-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v4.6
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v4.6/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["v4.6 MotionScene"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v4.6 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.6/v4.6.mp4)

V4.6 divides the opening, stage, gateway and quiz into dedicated drawing modules. The route and the decision can now have different visual timing.

![Would you restart the app? at four seconds](../../docs/previews/v4.6.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["lesson and cue sheet"]
  A --> B["motifs.py dispatch"]
  B --> C["intro46 or gateway46"]
  C --> D["stage46 footer"]
  D --> E["quiz46 checkpoints"]
~~~

The diagram groups drawing responsibilities. The dispatcher selects a branch for each scene. The quiz runs on designated scenes only.

## From a clean machine to v4.6.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](projects/01/lesson.json) and [the implementation](intro46.py). Follow scene 1 into intro46.paint. Compare the opening to V4.5.1, then locate the packet drawing in gateway46.py and the answer reveal in quiz46.py. These are separate branches of the scene dispatcher.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v4.6:/engine:ro" -w /engine --entrypoint python lap-history-tests -m unittest test_engine
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v4.6 1
node workshop/first-video.cjs v4.6
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Inspect the cold open. The first clip does not include the later quiz. Review its cue conditions separately before accepting a voiced cut.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

To move to V4.7 pair every terminal observation with a recorded lab case. Preserve the route drawing, then compare the direct response with the gateway response.

## Historical implementation

![Direct the viewer’s attention](../../docs/infographics/v4.6.svg)

Refine the opening and explain gateway behavior while preserving the original bilingual lesson structure.

## How the pipeline works

intro46.py draws the cold open against the existing cue sheet. stage46.py directs one teaching beat at a time. gateway46.py and quiz46.py supply dedicated visual elements. The player switches narration and questions while screen diagrams remain English.

## Evidence

One 1,800-second film matched the release digest. The production record gives 1,578.608 build seconds. Preflight backups and ten picture fragments are outside the release count.

## Failure handling and limits

Sixteen tests passed. Validate the cue sheet before restarting a chapter. The English diagrams limit visual localization even when French audio and subtitles are selected.

## Inspect the implementation

[intro46.py](../../versions/v4.6/intro46.py) · [stage46.py](../../versions/v4.6/stage46.py) · [gateway46.py](../../versions/v4.6/gateway46.py) · [quiz46.py](../../versions/v4.6/quiz46.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
