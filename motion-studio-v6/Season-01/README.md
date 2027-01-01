# The Kubernetes Adventures — Journey into the AI Cluster

Created by Mohamed Ali Ghouma  
Motion Studio V6.0 · Windows production package · English

## Run the season

This archive contains the production engine, scripts, artwork, episode-specific challenges and reusable sound assets. It is designed for the existing Motion Studio V6 setup on the original workstation. It does not contain fourteen finished videos. The separate Module 01 preview uses temporary voices and belongs outside this production folder.

1. Extract the entire archive to an ordinary folder such as Downloads. Keep Docker Desktop running. Leave the PC awake. No cluster or internet connection is needed to render with the existing dependencies.
2. Double-click **Start-Season.cmd**. A Node worker installs only missing files in the new Season-01 folder under V6. It launches once and continues when the launcher closes. A second launch checks for an active worker. The existing five-minute pilot, Module 03, other exports, LinkedIn and V5 stay in their original locations.
3. **Watch.html** opens the local status page. After a successful verification, choose **Play with quizzes** or the MP4. The player runs offline in Chrome or Edge. Turn on **Pause for questions** for a scored adventure. The extra practice case allows hints and retries. The MP4 provides the same story with a timed pause for each decision.
4. To reopen the dashboard later, press Win+R and enter the following path.

~~~text
%LOCALAPPDATA%\AI-Agents-365\Motion-Studio-v6.0\Season-01\Watch.html
~~~

If Windows puts the machine to sleep, the worker can resume after waking. After a reboot, launch the same command file again once Docker is running. It rechecks completed episodes and resumes the unfinished episode. Wait for old render processes to exit first. No start-at-login entry or scheduled task is installed.

## What the worker checks

The order is **01, 02, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15**. Module 03 is a separate pre-existing episode. Each new job starts only after the prior job's full verification and hash check. The engine does not parallelize jobs. It retains intermediate results locally.

| Stage | Acceptance criteria |
|---|---|
| Input | Eight chapters with 24 English dialogue cues each, four assigned characters and a unique question in each chapter |
| Speech | Pinned local voice files, bounded container, speech segmentation, audio energy checks and eight chapter checksums |
| Player | A temporary browser profile opens the local player, checks both media lengths, renders 16 samples, tests eight answers and three practice decisions |
| Assembly | 25 seconds of Signal Flight, a 1,775-second story and stereo English audio, each complete track at 1,800 seconds |
| Verification | H.264 at 1920 × 1080, 21,900 frames, 48 kHz AAC, nine chapter markers, embedded English captions compared with the SRT, packet timing and audio stream identity |
| Decode | Full FFmpeg decode with errors stopping the process, checks for black and silent intervals, near-still shots and loudness, then a 20-panel contact sheet |
| Release | QA-PASS.json contains timings, technical results and checksums for the episode files. The worker verifies the hashes again before advancing. |

This is a technical test. It checks which English script and voice assets generated the audio. It does not independently transcribe the audio or judge an actor's pronunciation, comedy or audience enjoyment. The animation uses 2D character rigs at 12 fps after a 24 fps opening. Mouth shapes are driven by audio energy and spectrum. Watch the review cut before publishing. No publishing is automated.

## Watch a verified episode

Within each Module-NN folder, keep player.html, episode.js, mix.m4a and opening.mp4 together. The non-interactive video is named Module-NN.mp4. It has a selectable English subtitle track. A separate Module-NN.en.srt, Transcript.md, Review.jpg and QA-PASS.json sit beside it. Characters, dialogue and scene files are editable in the source package.

In the player use Space to pause, C for captions and F for full screen. Pick a chapter in the sidebar. After the eight scored questions, the practice lab gives you three new decisions. Save the crew log to keep your notes. All incidents are fictional and use simulated lab data.

## Pause or recover

The dashboard refreshes while the worker is active. queue.json and history.jsonl give the current stage and history. Each module has separate logs. During rendering, each line of render.log gives completed body frames, target frames, elapsed milliseconds and process memory in MB.

- To pause after the current stage, create an empty file named STOP-AFTER-STAGE in Season-01. Remove that marker and relaunch to continue. A running stage finishes first.
- A failed check halts the queue. Inspect the reported log and fix the cause before resuming. Keep the failed files for diagnosis. A candidate in frames is provisional. The dashboard lists verified files only.
- An interrupted render starts that episode's silent body again. Previously verified episodes are protected. A hash mismatch stops the worker. Keep the original module folder until the mismatch has been investigated.
- Run the optional source check with node preflight.cjs in the extracted folder. It parses the catalog and simulates ordered execution plus eight failure modes in temporary folders. It produces no video and never writes a release record into the actual production directory.

## Environment and credits

The original Windows installation supplies Node 24, FFmpeg and ffprobe, the existing Canvas dependency in the V6 folder, Chrome or Edge and the cached Docker speech environment. The four Piper voice files remain on the host. Norman voices Sol, Kristin voices Rin, John voices Luma and LJSpeech voices Pip. The worker reads these model directories through read-only mounts, uses one model at a time and disables network access in the speech container. No Docker image download is allowed. The worker checks for at least 16 GB free disk space and 4.25 GiB free memory before compute stages. It runs below normal priority and uses a bounded encoder. Resource consumption varies with other applications.

The season reuses the supplied Signal Flight opening and the original Cluster City score, underwater cues and sound effects. The artists' character rigs, city and ocean environments and episode props are implemented in the engine. The learning sequence follows the 15 modules in the Agentic DevOps Visual Handbook. This package has no Kubernetes command execution, live model administration, cloud deployment, social media integration or recurring subscription.
