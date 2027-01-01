# Kubernetes Motion 2027

> This guide describes the original installation. Media, private state and host dependencies are excluded from this source export. Start with the [offline sandbox](../README.md) before using any launcher.

Extract the complete folder first. Open **START-HERE.html** in a browser, or double-click **Start-Windows.cmd**. No installation or account is needed to watch the videos, copy a caption or search the 52 weeks. Press the arrow keys to navigate, or choose a week from the menu. The videos play silently and loop unless the browser prefers reduced motion.

**GROWTH.html** tracks progress toward 50,000 using the 6,803 followers recorded on December 26, 2026. The required pace is arithmetic, never a promise. The schedule replaces the earlier bilingual plan. The four opening examples run for 12 seconds. The remaining 256 videos run for nine seconds with a mix of illustrated comparisons, route diagrams, timelines, checklists and stacks.

The completed package includes every MP4 and the catalog in `motion/`. Match each ID in the calendar to `motion/<id>.mp4` and `state/outbox/<id>.txt`. Only the MP4 and caption are intended for an individual public post. Keep the strategy, automation and private configuration local.

## Offline verification

Python 3.11 or newer can validate the schedule locally without contacting Buffer. Use the commands below from the extracted folder. The optional studio needs FFmpeg on the path and the Python packages in `studio/requirements.txt`. The rendering container bundles both. 

```sh
python app.py preview
python -m unittest -v
```

Open `state/calendar.csv` for all 260 captions, descriptions, reference links and local and UTC times. The exact publication text also appears in `state/outbox/<id>.txt`. The process checks file sizes, MP4 signatures and duplicate media hashes. Review incomplete rows in `state/preview.json`. These checks cannot verify playback, factual accuracy or publication. Preview again after adding a pack. The preview refreshes the same files without creating remote work. Run `python app.py plan` to skip media checks.

## Calendar

The 260 English posts run every weekday from Wednesday, December 30, 2026 through Tuesday, December 28, 2027. The source catalog retains its editorial dates for review integrity. Use state/calendar.csv for the publication schedule. Monday, Wednesday and Friday run at 08:15. Tuesday and Thursday run at 12:15. Times follow Europe/Paris, including daylight saving. The first Friday of 2027 falls before the first full week.

The order of 260 unique IDs in `motion/copy.json` defines the schedule. Each item must have an `id`, `lang` set to `EN`, a `caption`, an `alt` description and a nonempty `sources` list of HTTPS URLs. Extra fields are accepted. A `title` can appear in the report. An optional `date` does not override the fixed slots. The publishing payload contains the caption and matching video. References and descriptions are local editorial notes unless included in the caption.

## Optional automatic publishing via Buffer

The offline preview needs no account. To enable automatic public posts separately, install Docker Desktop with Linux containers, connect your personal LinkedIn profile in Buffer, and create a private Buffer API key with `account:read`, `posts:read`, `posts:write` and `assets:write`. Keep the key and local `.env` file private.

1. Run `python configure.py` from the extracted directory. This uses the network for Docker and Buffer account checks. Enter the key locally, then select your personal profile.
2. Review the selected name, schedule, captions and videos. Press Enter to stay in preview. Only typing `LIVE` here starts automatic scheduling. For a previously configured folder, confirm the channel settings and set `MODE=live` in the local `.env` before running `docker compose up -d --force-recreate writer`.
3. Inspect the Buffer queue and `docker compose logs --tail=80 writer`. Leave Docker running. The worker checks every 12 hours, looks seven days ahead and limits the channel queue to ten pending posts. It skips occupied Buffer days, expired slots and any slot less than an hour away. Missing or invalid videos are held separately and checked again next cycle. A newly added video can be queued automatically in live mode.
4. Watch `state/performance.csv` and `state/week.json` for reported outcomes. A scheduled receipt only confirms acceptance by Buffer. Check the post link when available. Run `docker compose run --rm writer count 6803`, replacing the sample with your current follower count, to track weekly changes. Check for channel reconnection notices and update `CONNECTED_ON` in `.env` after refreshing the connection.

To configure manually, copy `.env.example` to `.env`, add your key locally and run `docker compose build writer` followed by `docker compose run --rm writer discover`. Copy the selected organization, channel and profile name into `.env`. Run `docker compose run --rm writer verify` and `docker compose run --rm writer preview` before enabling live mode.

## Avoid duplicate posts

Preserve `state/motion-2027.sqlite3`, use one active writer and keep the original ID order. The ledger records the channel, slot, caption and media digest before transmission. Network failures with an uncertain result stop further submissions. After inspecting Buffer, reconcile with `docker compose run --rm writer resolve traffic BUFFER_POST_ID`, substituting the correct ID and receipt. To retire that slot without sending it again, replace the receipt with `skip`. Do not launch an older campaign on the same profile at the same time. This worker cannot see native LinkedIn schedules or queues in other services.

To stop adding slots, run `docker compose run --rm writer pause` and `docker compose stop writer`. Pause or cancel existing posts in Buffer separately. Resume with `docker compose run --rm writer resume` and `docker compose up -d writer`. The final publication slot is December 31, 2027. Stop the worker after collecting January follow-up metrics.

The supplied tests use simulated responses. No live account or publication is bundled. Buffer capabilities and permissions can change. See [authentication](https://developers.buffer.com/guides/authentication.html), [media uploads](https://developers.buffer.com/guides/hosting-media.html) and [scheduled posts](https://developers.buffer.com/examples/create-scheduled-post.html).

## Regenerate a diagram

The catalog stores the weekly theme, title, diagram type, illustrations, explanations, caption, references and description. Edit a future episode in motion/copy.json and regenerate it before it enters the publishing queue. The four opening scenes are drawn in studio/features.py. Review generated media and its references before enabling publication, particularly if Kubernetes behavior changes. Regeneration cannot update an existing Buffer queue entry.

PowerShell commands from this folder follow. The rendering image is separate from the optional scheduling service. Rendering never needs your Buffer key. Replace 39 with a chosen episode number. Multiple numbers are accepted. To generate only missing MP4s, substitute python studio/render.py --jobs 4 for python review_update.py 39.

```powershell
docker build --tag mag-kubernetes-motion:2027 .\studio
docker run --rm --network none --mount "type=bind,source=$($PWD.Path),target=/work" mag-kubernetes-motion:2027 python review_update.py 39
docker run --rm --network none --mount "type=bind,source=$($PWD.Path),target=/work" mag-kubernetes-motion:2027 python studio/verify.py
```

The media check decodes each H.264 file, compares frames from the body of the infographic and writes state/video-qa.csv. The thumbnail moving in the header is excluded from that check. The original fonts and licenses are in studio/fonts. Keep a private local working copy outside cloud sync when configuring live publishing. No API credentials are included here.
