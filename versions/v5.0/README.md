# Motion Studio v5.0 — Localize the picture and the voice

![Localize the picture and the voice](../../docs/infographics/v5.0.svg)

Expand On-Call Lab from bilingual playback to French-localized visuals and scheduled batches of shorter lessons.

## How the pipeline works

Edition-FR/edition.py rebuilds pictures against the checked episode 11 audio. FFmpeg remaps French audio and subtitles first. Production-2027/worker.cjs checks competing jobs and launches an offline read-only worker with three CPUs and 2,300 MiB. The batch Studio workers use Piper narration, authored boards, horizontal and vertical encodes, then audit receipts.

## Evidence

Episode 11 French QA records 43,200 frames, 75 scenes, 15 chapters and 300 visual tests. Two batch reports cover 800 five-minute outputs. Episode 13 also has distinct credited and uncredited encodes. See the multilingual inventory for counting rules.

## Failure handling and limits

Six release-selector tests passed, including French CLI output. The uncredited 51–200 tree was incomplete. Never resume it against the credited output. Batch masters use external captions. The reports do not certify publication.

## Inspect the implementation

[Edition-FR/edition.py](../../versions/v5.0/Edition-FR/edition.py) · [Edition-FR/picture_fr.py](../../versions/v5.0/Edition-FR/picture_fr.py) · [Production-2027/worker.cjs](../../versions/v5.0/Production-2027/worker.cjs) · [Production-2027/verify.py](../../versions/v5.0/Production-2027/verify.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
