# Motion Studio · V2 & V3 developer preview

Mohamed Ali Ghouma | DevOps Engineer

**Scope.** This is an offline production pipeline for authored animated lessons. The pilot demonstrates how to improve evidence selection before connecting a language model. Its Python rules are deterministic. Each new subject needs a reviewed script, original evidence and its own demonstration. The pilot has an independent set of executable checks. The production tools do not issue Qwen approvals, access the Kubernetes campaign ledger, write channel data or publish.

## Stages

| Stage | What runs | Result |
|---|---|---|
| V2 motion design | `animate.py` and the supplied original illustrated assets | Code, process trace, comparison, quiz, detective, steps and bar-chart layouts with motion, focus cues and timed reveals |
| V2 rendering | `motion.py`, `render.py` | 1080p H.264 at 12 animation frames per second with one hash-bound checkpoint per chapter |
| V3 preflight | `studio.py`, `check.py` and `companion/test_practice.py` | Story shape and repeated text checks, pilot-specific source code, fixtures, answer keys and workshop tests |
| V3 speech | `voice.py` | Sequential English and French synthesis using the existing local Piper models with pinned ONNX hashes and a cache keyed by script, model and language |
| V3 alignment | `align.py` | A shared scene clock based on measured speech lengths, optional quiz pauses, exact audio length, cues, WAVs and chapter lists |
| V3 finishing | `complete.py` | Nine chapter markers for this lesson, two audio and two subtitle tracks, round-trip subtitle check and full picture/audio decode before sealing the MP4 |
| V3 verification | `atoms.py` and `Verify-Master.cmd` | An FFmpeg packet and MP4 track audit when the container lacks ffprobe, plus a native Windows ffprobe check on this pilot |

## Use on the original PC

Open Command Prompt in `%LOCALAPPDATA%\AI-Agents-365\Motion-Studio-v3`. Use `Watch.html` to view the film. Use `Verify-Master.cmd` to check this pilot. Run `Studio.cmd` to verify the existing build and reuse matching results. The launcher checks free resources and known running renderers, uses three CPUs and 1,800 MiB of container memory, mounts both existing voice folders read-only and disables container networking. Do not start it alongside another inference or render job. It never pulls an image.

Keep the existing `mag-kubernetes-youtube:2027` image and the existing model/config file pairs in `%LOCALAPPDATA%\Kubernetes-Motion-2027\youtube\state\voices` and `%LOCALAPPDATA%\AI-Agents-365\week1-detective-fr`. The image provides Python 3.12, Pillow, NumPy, ONNX Runtime, piper_tts and FFmpeg. Weights and the Docker image are excluded from this kit. Use a fresh project for any changed lesson. The exact pilot has a fixed course and storyboard digest.

The supplied ZIP contains the compact Opus mixes, timing, captions, fonts, artwork, lab and the engine. A fresh extraction reuses these mixes to build the pilot if the original environment is present. The original Windows project retains PCM audio and its upload components. The downloadable film and Windows master have the same script and timeline. Their bytes differ because the downloadable version is encoded separately from compact audio. The reference report identifies the downloadable encode only.

## One new private lesson

1. Create `projects/my-topic/` in this studio. Use lowercase letters, digits and hyphens. Copy the structure of `course.json` and `lesson.json` into the project with original content. Set `story` to `projects/my-topic/lesson.json`. Paths are relative to the studio root. Use trusted local files.
2. Write one bilingual scene per object. Give every scene a distinct title, an English takeaway, and an original English and French voice script. The diagrams share the English labels. See the supported field lengths in `check.py`. Use three entries for traces and two for comparisons, with `label | value` pairs. Bar values are non-negative whole numbers. Code screens take three to six lines. For a quiz use three choices and a `quiz` entry keyed by one-based scene number. The array gives the zero-based answer, then the English and French sentence numbers after which to pause. Chapter arrays hold the first scene number, English title and French title.
3. Review both scripts, run the underlying demo, verify attribution and facts against primary sources and compare the result to the visual examples. Add lesson-specific tests before wider use. Record the review in `projects/my-topic/editorial.json`. Fields `reviewer` and `evidence` hold the reviewer's name and the test and source references. Fields `story` and `course` hold lowercase SHA256 digests of the two files. Set `checked_en`, `checked_fr` and `demonstration_tested` to true only after real checks. This is a local review record. It cannot certify factual accuracy by itself.
4. Use `Studio.cmd my-topic`. A changed input, missing review, incomplete audio folder, broken checkpoint or unreadable export stops the run. Preserve any failed folder and inspect the cause. Avoid editing or deleting a validated output to make a run proceed. The included player and knowledge checks are designed for the pilot.
5. For long-term planning, count each verified original once. Neither a dub nor the second encoding adds minutes. Public visibility and watch hours must be measured separately. No calendar entries have been changed.

## Production limits

This pilot has 90 animated scenes, 34 code panels, 10 predictions and nine chapters. The downloadable master is about 126 MB for 30 minutes. At this bitrate, 730 hours of just these bilingual masters would occupy about 183 GB. This simple projection excludes checkpoints, dubs, working audio, backups and existing media. Retaining every intermediate for a year needs substantially more capacity. Measure each new format and preserve a safe reserve. No bulk production is enabled.

The project has no added subscription or API charge. Electricity and local storage still apply. The included font licenses are in `fonts`.
