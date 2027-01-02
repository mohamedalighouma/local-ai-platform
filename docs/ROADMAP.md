# Roadmap

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


The [full episode report](../production/WINDOWS.md) covers existing lessons. The [workshop report](WINDOWS-VALIDATION.md) covers short scenes. These items are proposals with acceptance checks.

| Priority | Work | Completion check |
|---|---|---|
| 1 | Verify a clean Linux install | Build both routes on a fresh machine and decode eight clips. |
| 2 | Package a redistributable speech fixture | Verify licensing, reproduce captions and measure cue drift on two languages. |
| 3 | Provide a standalone authoring example | Edit a new lesson outside the archive, validate inputs and render it without changing historical seals. |
| 4 | Extend recorded-track reproduction to new scripts | Pin speech images and separately licensed model manifests, then synthesize a complete new script and check cue drift. |
| 5 | Test scheduling in isolation | Import disabled n8n templates and confirm replay against a mock sink produces no duplicates. |
| 6 | Evaluate cluster execution | Decide on storage and resource limits, then test one disposable Job with no publication credentials. |
