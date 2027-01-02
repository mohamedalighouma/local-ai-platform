# Motion Studio V6.0  /  The Kubernetes Adventures

[Build Season 01 Module 01 in English or Arabic](../production/README.md) for a complete 30-minute episode from a clean clone. The short pilot uses a different pipeline.


> For a clean Git clone, [render a V6 scene](../versions/v6.0/README.md). References below to supplied dialogue and installed assets apply to the original workstation.
>
> This guide describes the original installation. Media, private state and host dependencies are excluded from this source export. Start with the [offline sandbox](../README.md) before using any launcher.

**Journey into the AI Cluster**  
Created by Mohamed Ali Ghouma · English · Episode 01 · The CrashLoopBackOff Mystery

Pip has one job tonight. Get a lighthouse working before the last ferry reaches the rocks. The application cannot parse a port, and the crew’s smartest investigator is following the smell of breakfast.

This is a local, single-episode 2D production prototype. The pilot has an authored performance, a reusable cast, five sets, a 24 fps camera and an offline audio cache. Its review state is **awaiting the creator’s decision**. There is no publishing action, scheduler, mass-render command, Kubernetes API client or background service.

## Current release

Signal Flight is now the default opening. The full episode runs 5 minutes 22 seconds. Read [OPENING.md](OPENING.md) for the updated workflow, future episodes and timing. The production files and measurements below describe the original five-minute story master.

## Open the cut

On the original PC, the V6 folder is under `%LOCALAPPDATA%\AI-Agents-365\Motion-Studio-v6.0`. Open `Watch.html` for the offline scene index or use the MP4 under `release`. The review page reads the local release path. If the MP4 is stored separately, select it using Open a local MP4. The web player supplies dialogue captions when a browser lacks native MP4 caption support. The SRT alongside the MP4 also includes sound cues. Run `node review.cjs` after verification to refresh this page. Select the English subtitle track or load the identically named English SRT. The source archive is separate from the movie. Extract it into an empty directory for a fresh build. Keep the 5.0 directory and the reviewed cut untouched.

## Reproduce the pilot

Node.js 24, FFmpeg and ffprobe must be on PATH. The FFmpeg build needs H.264 via libx264, AAC, MOV text, Opus decoding, ebur128, blackdetect and freezedetect. The dependency lock pins the canvas runtime. The first dependency install needs access to npm or a populated package cache. The existing Windows installation already has the canvas package. A fresh copy can use these commands, one at a time.

```powershell
npm.cmd ci --ignore-scripts --no-audit --no-fund
node pipeline.cjs preview
node pipeline.cjs board
node pipeline.cjs pilot
```

The preview covers seconds 96–103. The board command renders a representative image per shot. The pilot command builds the mix, streams the full animation to FFmpeg, checks the muxed file and creates a release only on success. Use `node pipeline.cjs verify` for an existing work cut. The original NTFS release and its story master can share a hard link. The new Signal Flight edition has a separate delivery directory. Preserve both versions. If a render is interrupted, keep the old directory and work in a new copy. The lock prevents two normal stages running together in a directory. No background retries occur.

## Production stages

| Stage | Source and output | Editing rule |
| --- | --- | --- |
| Story | storyroom.py, seed.json | Turn an incident seed into eight beats with the offline outline command. The actual dialogue is authored. |
| Screenplay | story.txt and shots.txt → docs/episode.json and SCREENPLAY.md | Each line has an absolute start, speaker, mood and text. A shot records time, set, action key, blocking, zoom and direction. |
| Character continuity | cast.cjs, docs/CAST.md | Keep role IDs and the silhouette, palette and accessory vocabulary stable. |
| Storyboard | render.cjs board → work/boards | Thumbnails share the exact shot ledger and director. |
| Set and vehicle | sets.cjs, props.cjs, assets.cjs | The set painter caches scenery. Pass MS_LAYERS=1 for the optional separate planes. |
| Performance | director.cjs, cast.cjs | Jointed poses, blinks, gaze, tilts, floating, walking and action-specific motion. |
| Speech | voice.py → audio/dialogue.opus and cues.json | One model in memory, short utterances, loudness shaping and bounded tempo correction. |
| Mouth timing | sound.cjs → work/lips.json | A 24 Hz energy envelope sets jaw opening. A two-band spectral estimate selects broad mouth shapes. |
| Camera | director.cjs | Apply dolly, bank, shake and tracked subject motion to the scene before compositing. |
| Score and effects | sound.cjs, audio, docs/MUSIC.md | A fixed original suite is edited to picture. A dialogue envelope ducks the music. |
| Delivery | render.cjs, sound.cjs | 7,200 RGBA frames go directly to FFmpeg. English captions are a default selectable stream plus a sidecar. |
| Acceptance | quality.cjs, incident.py | Check media and incident logic separately. Audience reaction remains a human decision. |

Run `node pipeline.cjs assets` for the reusable transparent cast and vehicle exports, painted location references and group portrait. These files are included in the archive. They are derived from editable geometry. The performer does not distort still images.

### Writing and documentation

Python 3.10+ suffices for outline, compile and the local fixture. Python is optional for playing and rebuilding the cached pilot. The illustrated book also uses ReportLab. After compiling the script, rendering the board and exporting the assets, run book.py to rebuild the PDF. Layout on systems without Space Grotesk and Lato uses a Helvetica fallback. The attached book was typeset and inspected in the companion workspace.

```text
python storyroom.py outline seed.json
python storyroom.py compile
python incident.py
python book.py
```

The optional `suggest` subcommand takes a seed and an already installed Ollama model name. Its only destination is the local loopback Ollama endpoint. It prints a JSON draft for a writer, never changes the script and never accepts a proposed change automatically. This adapter was not exercised against a live model. Keep existing automation and its model service isolated. Do not use this option during rendering.

### Recasting on the original PC

The supplied dialogue is sufficient to rerender. To synthesize changed lines, use a fresh copy, then `node pipeline.cjs speech` before rendering. This optional mode expects Docker and the already installed, pinned V5-compatible image with Python, Piper, NumPy, ONNX Runtime and FFmpeg. It mounts existing Norman and John files read-only, and expects the Kristin and LJSpeech medium ONNX files and their matching JSON files inside V6’s voices folder. Only the original PC has those model files. The archive excludes weights. It includes a copy of the illustrated book, the technical audit and the review measurements in the docs directory. The review player combines the original shot boards with a new opening and name card. Verify the SHA-256 pins in voice.py before use. The voice container has no network, a read-only system, two CPU cores, 1,600 MiB memory and one writable dialogue output directory. It exits after synthesis. The read-only runtime may log an in-memory telemetry ID warning.

All four voices are synthetic. Editing cue text demands new speech. Altering the length, cast or number of cues requires updating the pilot acceptance criteria, shot timings and audio edit. The current director contains episode-specific choreography. It cannot turn arbitrary prose into a finished cartoon without new blocking and editorial review.

### Technical limits

This pipeline uses limited character animation and painted planes. It does not solve facial muscles, phoneme alignment, 3D camera geometry, cloth, continuous hand contact or physical collisions. For more precise speech, export forced-aligner phones from the recorded takes, map consonants to extra mouth drawings and compare with frame-level dialogue. For stronger motion, storyboard a new acting pass with pose transitions and hand-drawn breakdowns. Pilot only. Any future Blender work should begin with a small isolated camera test against the measured 2D baseline.
