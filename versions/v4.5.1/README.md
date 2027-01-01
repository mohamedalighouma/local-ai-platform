# Motion Studio v4.5.1 — A more legible checkout lesson

![A more legible checkout lesson](../../docs/infographics/v4.5.1.svg)

Rework the first checkout lesson with new motion layouts and more deliberate speech. The export is a revision of episode 01.

## How the pipeline works

premium.py draws the new layouts offline. align.py handles pauses and spectral softening. voice.py adapts pronunciation while keeping the EN/FR Piper model pins. The renderer retains the V4 chapter checkpoint contract.

## Evidence

One 1,800-second export matched the release hash. Production.json records 1,753.228 seconds of build time. The separate V4.5 download is not treated as this source revision.

## Failure handling and limits

Sixteen tests passed, including breathing, sibilance, pronunciation and duplicate narration. Preserve the engine lock before reusing a job. Numeric signal checks cannot assess native fluency.

## Inspect the implementation

[premium.py](../../versions/v4.5.1/premium.py) · [align.py](../../versions/v4.5.1/align.py) · [voice.py](../../versions/v4.5.1/voice.py) · [test_engine.py](../../versions/v4.5.1/test_engine.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
