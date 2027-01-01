# Motion Studio v3 — A shared clock for two voices

![A shared clock for two voices](../../docs/infographics/v3.svg)

Build a bilingual debugging workshop around Blue Checkout. The V2 drawing primitives survive inside this developer preview. There is no separate V2 checkout.

## How the pipeline works

studio.py checks the authored story and exercises. voice.py pins Norman and Tom ONNX models and keys cached speech by text, language and model. align.py measures both takes before assigning a common scene duration. Pillow and NumPy generate 1080p frames at 12 fps. complete.py assembles chapters and checks the subtitle round trip.

## Evidence

The master contains two AAC and two selectable text tracks. The report lists 21,600 frames. A separate English upload input and a different download with the same title are excluded from the master count.

## Failure handling and limits

18 companion and clinic tests passed. Reuse a chapter only if the stored input and output hashes match. The rules do not certify new scripts or perform translation.

## Inspect the implementation

[studio.py](../../versions/v3/studio.py) · [voice.py](../../versions/v3/voice.py) · [align.py](../../versions/v3/align.py) · [complete.py](../../versions/v3/complete.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
