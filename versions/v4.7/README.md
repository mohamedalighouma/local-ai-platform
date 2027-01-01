# Motion Studio v4.7 — Make the failure reproducible

![Make the failure reproducible](../../docs/infographics/v4.7.svg)

Turn the checkout explanation into an interactive troubleshooting exercise. The learner can compare direct and gateway observations.

## How the pipeline works

projects/01/lab.py supplies the executable experiment. terminal47.py replays observed output. The browser lab pauses playback and models the change from upstream port 8081 to 8080. EN/FR audio and captions retain the V4 timing pipeline.

## Evidence

One 1,800-second master matched the hash. Production time was 1,478.727 seconds. The archived player test reports bilingual playback, replay and ten answers at widths of 375 and 1,366 pixels.

## Failure handling and limits

Sixteen engine tests passed. The player report is historical. A local refusal does not establish a production routing diagnosis. Recheck evidence and engine locks before reuse.

## Inspect the implementation

[projects/01/lab.py](../../versions/v4.7/projects/01/lab.py) · [terminal47.py](../../versions/v4.7/terminal47.py) · [test_player.cjs](../../versions/v4.7/test_player.cjs) · [test_engine.py](../../versions/v4.7/test_engine.py)

[Offline tests and dependencies](../../docs/runbooks/README.md) · [Compare versions](../../docs/version-history/README.md) · [Track inventory](../../docs/multilingual-production/README.md)
