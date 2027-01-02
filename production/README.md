# Build a full 30-minute episode

This guide starts from a public clone. Choose one lesson below. The result is a local 1920 × 1080 H.264 MP4 with original AAC narration and selectable subtitles. No cloud account, API key, Python installation or speech model is required. The commands never schedule or publish a video.

[Download a complete film](WINDOWS.md) · [Browse all verified outputs](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/full-episodes-1)

![Frames from each edition](editions.jpg)

## 1. Prepare a clean Windows workstation

Install [Git](https://git-scm.com/downloads/win), [Node.js 24](https://nodejs.org/en/download) and [FFmpeg with FFprobe](https://ffmpeg.org/download.html). Put the FFmpeg bin directory on PATH and reopen PowerShell. Use [the installation guide](../docs/INSTALLATION.md) if a command below fails. Reserve several GB of free space for downloads and output. Source builds also need room for the Docker image or Canvas modules and intermediate video.

~~~powershell
git --version
node --version
ffmpeg -version
ffprobe -version
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
~~~

## 2. Make your first complete film

~~~powershell
node production/episode.cjs v4.7
~~~

The first run downloads a video-only layer and a separate audio and caption container from GitHub Releases. Each is checked against the byte count and SHA-256 in this checkout. FFmpeg combines the tracks without transcoding them. The program checks the new file before renaming it. Look for PASS and open the MP4 path on the last line. Select English or French in the player's audio menu. Some players show a single track by default.

To capture the output and run an independent check, use this PowerShell example. Each invocation gets its own directory.

~~~powershell
$version = 'v4.7'
$result = node production/episode.cjs $version
if ($LASTEXITCODE) { throw 'Build failed' }
$movie = $result[-1]
node production/validate.cjs $version "$movie"
if ($LASTEXITCODE) { throw 'Validation failed' }
Start-Process $movie
~~~

On Linux use the same Node commands and pass the printed path in quotes. The validation report covers Windows.

## 3. Choose an edition

| ID | Complete lesson | Audio and subtitles | Source of the picture |
|---|---|---|---|
| [v3](../versions/v3/README.md) | The Blue Checkout | EN + FR | Original V3 lesson |
| [v4](../versions/v4/README.md) | The Checkout That Vanished | EN + FR | New V4 rendering of the V4.3 course |
| [v4.3](../versions/v4.3/README.md) | Field test 01 | EN + FR | First reviewed batch project |
| [v4.5.1](../versions/v4.5.1/README.md) | Checkout redesign | EN + FR | Premium compositions |
| [v4.6](../versions/v4.6/README.md) | Directed checkout | EN + FR | Gateway and checkpoint staging |
| [v4.7](../versions/v4.7/README.md) | Gateway replay | EN + FR | Cluster and terminal scenes |
| [v5.0](../versions/v5.0/README.md) | Stop a Release Before the First Failed Request | EN + FR | Episode 11, English on-screen text |
| [v6.0](../versions/v6.0/README.md) | The Fifth Move | EN | Season 01, Module 01 |
| [v6.0-ar](../versions/v6.0/README.md) | The Fifth Move, Arabic edition | AR | Separate Arabic season direction and voice track |

V4 originally shipped as a 210-second experiment. Its 30-minute adaptation uses the V4 drawing code, the V4.3 project 01 script and measured bilingual timing, and that project's original narration. The short experiment remains intact. V4.5.1 and V4.6 share an identical audio and subtitle asset. V6 uses a complete season story, separate from the short CrashLoopBackOff pilot. The opening includes its original vocals.

## 4. Render from scene code

Use **source** to generate all body frames locally. It takes substantially longer than assembly. Keep the computer awake, allow only one job at a time and wait for PASS.

For V3 through V5, install Docker Desktop, select Linux containers and start the engine. The launcher builds [the image](Dockerfile) from Python 3.12, FFmpeg and [pinned Python packages](../tests/requirements.txt). The render itself has no network access. Only the version sources and production folder are mounted read-only and the fresh job directory is writable.

~~~powershell
docker info --format '{{.OSType}}'
node production/episode.cjs v4.7 source
~~~

For V6, use the local Node runtime. On an empty installation the launcher runs npm ci against the committed lockfile. FFmpeg needs libx264. The cast and sets are painted by the corresponding season director, using eight recorded timing sheets. The 25-second opening visual precedes 1,775 seconds of freshly drawn scenes.

~~~powershell
node production/episode.cjs v6.0 source
node production/episode.cjs v6.0-ar source
~~~

Source mode samples at 12 fps. It preserves the recorded voice and scene clock. Historical frame rates and encoders vary, so expect different video hashes. Use **draft** to run the same timeline at one frame per second for fast diagnosis. Motion is intentionally coarse in this mode.

~~~powershell
node production/episode.cjs v5.0 draft
~~~

## 5. Understand the pipeline

~~~mermaid
flowchart TD
  A["Edition"] --> B["Verify original audio and captions"]
  A --> C{"Picture mode"}
  C -->|assemble| D["Verify cached video layer"]
  C -->|source or draft| E{"Engine"}
  E -->|V3 through V5| F["Python scene clock in Docker"]
  E -->|V6| G["Season Canvas director and opening"]
  F --> H["H.264 picture"]
  G --> H
  B --> I["Map tracks with FFmpeg"]
  D --> I
  H --> I
  I --> J["Verify duration, tracks and packet hashes"]
  J --> K["MP4 and verification report"]
~~~

[Launcher](episode.cjs) · [Python renderer](paint.py) · [Season renderer](season.cjs) · [Independent validator](validate.cjs) · [Windows evidence](WINDOWS.md)

## 6. Operate and troubleshoot

- **Downloads.** The [audio manifest](assets.json) and [picture manifest](pictures.json) contain exact byte counts. The first assembly downloads approximately 100–504 MB depending on edition. Run `node production/episode.cjs v6.0 fetch` to warm the assembly cache. Later assembly works offline with those files. V6 source also needs the opening and Canvas. Docker builds may need package registry access.
- **Storage.** The .cache/episode directory holds verified downloads. Keep renders outside Git. Each job writes under renders/ID-MODE-RANDOM with verification.json and the final MP4. Source jobs also keep intermediate pictures. Save the finished MP4 before removing an old directory.
- **Integrity.** If the launcher reports a corrupt file, move just that file out of the cache and retry. Never edit digests to bypass a mismatch. A failed job may leave pending.mp4. Only use the renamed output after PASS.
- **Playback.** In a player with track selection, switch audio and subtitle tracks independently. Check the first explanation, a middle scene and the ending. The validator decodes the complete audio and samples picture frames at 0, 900 and 1,799 seconds. It compares compressed audio and subtitle packets with the verified source.
- **Docker.** If an engine seal fails, check out a clean copy. If a volume is denied, use a local folder shared with Docker. A local Python alias opening Microsoft Store is irrelevant to the container.
- **Canvas.** If a previous npm installation is incomplete, use a fresh clone and run `npm.cmd ci --prefix motion-studio-v6`. Make sure Arabic-capable system fonts are installed for the Arabic director.
- **Editing a story.** These builds reproduce a supplied performance. Changing subtitles or a script does not synthesize new speech. New words require separately licensed voices, new timing and editorial review. See [speech dependencies](../docs/AI-MODELS.md). Model weights and account credentials are excluded.
