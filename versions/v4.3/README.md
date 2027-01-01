# Motion Studio v4.3 — Recover a batch by chapter

![Recover a batch by chapter](../../docs/infographics/v4.3.svg)

Scale the prototype to ten distinct field tests. V4.1 introduced project inputs, V4.2 recovery and V4.3 comparison across the collection.

## How the pipeline works

project.py binds lessons to experiment output. batch.py schedules chapters sequentially. render.py checks version, frame count and SHA-256 before reuse. An offline Docker worker had a three-CPU and 1,800 MiB limit. The EN/FR narration and captions share one 12 fps timeline.

## Evidence

Ten 1,800-second masters matched Production.json hashes. The 9,008.328 seconds in the report measure production time. Ten job copies and 100 picture fragments add no lesson hours.

## Failure handling and limits

Ten engine tests passed. The roadmap records a controlled exit after chapter one and successful reuse. It does not establish safety during a partial write. Sampling started at episode 02 and includes file cache.

## Inspect the implementation

[project.py](../../versions/v4.3/project.py) · [batch.py](../../versions/v4.3/batch.py) · [render.py](../../versions/v4.3/render.py) · [audit_tracks.py](../../versions/v4.3/audit_tracks.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
