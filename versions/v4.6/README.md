# Motion Studio v4.6 — Direct the viewer’s attention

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
