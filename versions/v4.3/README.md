# Motion Studio v4.3 — Recover a batch by chapter

## Full episode · Field test 01

The renderer prepares the first reviewed project with project.prepare, then paints 80 scenes. It leaves the other nine projects untouched.

[v4.3-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.3-30min.mp4)

1. Install Git, Node.js 24 and FFmpeg with FFprobe using the [full installation guide](../../production/README.md). Clone the repository once and open its root.
2. Run the default command for a 30-minute 1080p video. It downloads the verified picture, original recorded voices and subtitles. The last line is the finished MP4 path.

~~~sh
node production/episode.cjs v4.3
~~~

3. For a fresh render instead, start Docker Desktop in Linux container mode. The launcher builds the Python renderer automatically. Follow the [measured clock](../../production/cues/v4.3/timing.json) through the diagram below.

~~~mermaid
flowchart TD
  A["Recorded scene clock"] --> B["v4.3 MotionScene"]
  B --> C["H.264 picture"]
  D["Original EN and FR audio and captions"] --> E["FFmpeg track mapping"]
  C --> E
  E --> F["Verified 1800-second MP4"]
~~~

~~~sh
node production/episode.cjs v4.3 source
~~~

4. Verify the file with the [independent playback check](../../production/README.md#2-make-your-first-complete-film). Keep verification.json with the output. The following workshop is a separate silent excerpt.


[Workshop home](../../docs/QUICKSTART.md) · [Compare builds](../../docs/VERSIONS.md) · [Download the clip](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.3/v4.3.mp4)

V4.3 takes the single-case workflow to ten project directories. Review and recovery now belong to each individual episode.

![Would you restart checkout? at four seconds](../../docs/previews/v4.3.jpg)

## Architecture

~~~mermaid
flowchart TD
  A["projects/01 inputs"]
  A --> B["project.prepare"]
  B --> C["batch.py chapter jobs"]
  C --> D["render.py checkpoints"]
  D --> E["audit_tracks.py"]
~~~

The diagram describes the production path. The workshop exercises the visual engine with a temporary clock and skips narration and publication.

## From a clean machine to v4.3.mp4

1. Follow the [Windows or Linux prerequisites](../../docs/INSTALLATION.md) for Git, Node.js 24, FFmpeg and Docker with Linux containers. Open a terminal in a writable folder.
2. Clone once and install the isolated Python environment. If you already cloned the project, start at the repository root and skip the first two commands.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker build -t lap-history-tests -f tests/Dockerfile tests
~~~

3. Inspect [the input](projects/01/lesson.json) and [the implementation](project.py). Open review.json beside course.json in projects/01. Follow prepare through input verification and the lab. Find checkpoint in render.py. Reusing an old chapter after its source changes can mix two different lessons, so preserve the original review and use a new output directory.
4. Run this check from the root in PowerShell or Bash. The expected result is OK.

~~~sh
docker run --rm --network none --read-only --tmpfs /tmp -v "${PWD}/versions/v4.3:/engine:ro" -w /engine --entrypoint python lap-history-tests -m unittest test_engine
~~~

5. Render one scene from the repository root. Start with one second if you want to check dependencies first.

~~~sh
node workshop/first-video.cjs v4.3 1
node workshop/first-video.cjs v4.3
~~~

6. Open the last printed MP4 path. Each run creates a new temporary directory. The default clip has 180 frames at 12 fps, 1280 × 720, H.264 and no audio. Confirm that the question comes from project 01. The preview prepares one project and bypasses batch dispatch. No other episode should start.
7. Save the verified file outside the temporary directory using the [first video guide](../../docs/FIRST-VIDEO.md). If a check fails, use the [troubleshooting table](../../docs/TROUBLESHOOTING.md).

## Migration and review

For V4.5.1 take only the first case as a reference. Rebuild timings and reviews for redesigned scenes. Never move a checkpoint between project IDs.

## Historical implementation

![Recover a batch by chapter](../../docs/infographics/v4.3.svg)

Scale the prototype to ten distinct field tests. V4.1 introduced project inputs, V4.2 recovery and V4.3 comparison across the collection.

## How the pipeline works

project.py binds lessons to experiment output. batch.py schedules chapters sequentially. render.py checks version, frame count and SHA-256 before reuse. An offline Docker worker had a three-CPU and 1,800 MiB limit. The EN/FR narration and captions share one 12 fps timeline.

## Evidence

Ten 1,800-second masters matched Production.json hashes. The 9,008.328 seconds in the report measure production time. Ten job copies and 100 picture fragments add no lesson hours.

## Failure handling and limits

Ten engine tests passed. The roadmap records a controlled exit after chapter one and successful reuse. It does not establish safety during a partial write. Sampling started at episode 02 and includes file cache.

## Inspect the implementation

[project.py](../../versions/v4.3/project.py) · [batch.py](../../versions/v4.3/batch.py) · [render.py](../../versions/v4.3/render.py) · [audit_tracks.py](../../versions/v4.3/audit_tracks.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
