# Signal Flight in Motion Studio V6.0

**The Kubernetes Adventures — Journey into the AI Cluster**  
Created by Mohamed Ali Ghouma

Open **Watch.html** in the project root for the finished pilot. The local player supports English captions, a 67-shot index, direct access to the song and a skip button. The new pilot lives in `release/E01-The-CrashLoopBackOff-Mystery-Signal-Flight/`. Its MP4, English SRT, episode ledger, dialogue cue sheet, edit decisions, assessment and two new thumbnails travel together.

## Episode 01 timing

| In | Out | Picture and sound |
|---|---|---|
| 00:00.000 | 00:21.125 | Pip calls for help. Keep the three pings, the call and Kestrel's flight. |
| 00:21.125 | 00:46.125 | Play all 600 opening frames with the 48 kHz theme master and seven English lyric cues. |
| 00:46.125 | 00:48.917 | Reveal the episode name over the animated city, using the last 67 frames of the old title music. |
| 00:48.917 | 05:22.000 | Resume at the original first bridge frame. Sol starts at 00:49.400. Every subsequent line and shot moves 22 seconds later. |

The old title spans source frames 507 through 645 inclusive. The new sequence uses 667 frames. The original timing remains the source of truth for the cast, camera and lips. The delivery stage moves the rendered performances, audio and captions as a unit. The title music fades at the two joins in dialogue-free intervals. The song is lowered by 1.4 dB to match the episode. No dialogue is shortened or stretched.

## Default episode commands

Use Node.js 24 and FFmpeg with ffprobe on PATH. The included dependency lock pins the canvas package. On an existing Windows installation, work from the V6 folder. On another computer, extract the source archive, run `npm.cmd ci --ignore-scripts --no-audit --no-fund` once and use `node pipeline.cjs pilot` to recreate the base pilot and the finished cut. The cached theme and original cast recordings need no online service.

| Command | Result |
|---|---|
| `node pipeline.cjs pilot` | Renders the story if missing. Applies the configured theme and episode title. Reuses an existing matching verified master. |
| `node pipeline.cjs episode E02-Example.mp4` | Finishes another 1080p24 story with Signal Flight by default. |
| `node pipeline.cjs verify` | Decodes the finished pilot and repeats the audio, picture, caption and timeline checks. |
| `node pipeline.cjs verify E02-Example.mp4` | Rechecks that episode against its clean story master. |
| `node review.cjs` | Regenerates the pilot review page from the verified release. |
| `node test-opening.cjs` | Runs the regression test with a short local extract. Requires a built story master and an idle renderer. |

The finishing commands also work through `npm.cmd run pilot` and `npm.cmd run episode -- E02-Example.mp4`. Paths can be absolute. Keep a distinct file stem for each revision. Never feed an already finished episode back into the pipeline. The module checks its output name, tag and stored inputs to prevent duplicate insertion. Each later episode receives a separate Watch page. The preview and board tools continue to use original story time.

## Future episodes

By default the 25-second theme starts before frame zero of a clean story. Supply an aligned 1920 × 1080, 24 fps, constant-rate video with one 48 kHz English stereo mix. Place the matching English subtitles at `E02-Example.en.srt` or include a text subtitle stream. Include a companion `E02-Example.cues.json` with spoken line boundaries when available. It uses the same records as `audio/cues.json`, with t and end in seconds, id for the speaker and text for the words. Without a cue list the checker uses timed captions. Without either, the full original picture and audio are still retained and the opening lyrics remain available, but individual lines cannot be verified.

For a cold open, use an optional file beside the story master named `E02-Example.episode.json`. This example reserves a five-second title slot starting at 20 seconds. Frame numbers are zero-based, with an exclusive end.

```json
{
  "number": "02",
  "title": "The Missing Route",
  "titleSlot": { "start": 480, "end": 600 },
  "confirmSilentTitle": true,
  "episodeCardFrames": 60
}
```

Only mark an existing title section with no dialogue. The finisher checks supplied timings for overlap and refuses to replace a section that contains dialogue or other subtitle cues. The episode card uses the tail of the original title music. For stories with no slot, omit the titleSlot and episodeCardFrames fields. The opening will precede all original material.

## Source and verification

- `episode-opening.json` selects the exact verified Signal Flight master. A later music experiment does not silently replace the series theme.
- `episode.cjs` assembles sound, picture, English captions and chapters. `name-card.cjs` animates the episode-specific name against the original city set.
- `finish.cjs` and `episode-qc.cjs` check frame timing, black or frozen sections, chapter and subtitle timestamps, loudness, opening sync and short audio windows for each spoken line. Downscaled luminance comparisons cover every retained story frame and opening frame. These checks complement creative review.
- `work/pilot.mp4` and the earlier release remain unchanged. The new release is promoted from staging only after it passes the checks. The Windows installation keeps the previous launchers and review page under `work/before-signal-flight`.
- The source script, storyboards and original production book continue to refer to the five-minute story master. For editorial notes against the new cut, use the timeline in the new release directory. See `audio/SignalFlight/Rights-and-tools.md` for opening rights and credits.
