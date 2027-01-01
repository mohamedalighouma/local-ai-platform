# Motion Studio v6.0 — Coordinate two language queues

![Coordinate two language queues](../../docs/infographics/v6.0.svg)

Move from lab explanations to a recurring cast and a bilingual interactive season. The existing motion-studio-v6 source path remains canonical.

## How the pipeline works

Node.js Canvas draws scenes. English speech loads one Piper model at a time. The Arabic worker runs Supertonic 3 through ONNX Runtime at 24 kHz with four speaker presets and seven steps. The opening retains English vocals with Arabic text. FFmpeg mixes the timelines and FFprobe checks stream structure.

## Evidence

The pilot and its opening revision run 300 and 322 seconds. Separately, 29 season QA files plus English special 03 cover 30 half-hour versions. The season hashes matched. The special also matched the SHA-256 in QA.md.

## Failure handling and limits

The Arabic queue simulation completed 15 modules and 12 blocked paths. Wait for the English prerequisite and reconcile locks before restart. The optional story adapter needs an independent inference test. No live transfer ran during recovery.

## Inspect the implementation

[pipeline.cjs](../../motion-studio-v6/pipeline.cjs) · [Season-01/engine/speech.py](../../motion-studio-v6/Season-01/engine/speech.py) · [Season-01-AR/engine/arabic.py](../../motion-studio-v6/Season-01-AR/engine/arabic.py) · [Season-01-AR/test-queue.cjs](../../motion-studio-v6/Season-01-AR/test-queue.cjs)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
