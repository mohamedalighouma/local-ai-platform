# Windows validation · 2 January 2027

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


A fresh Git checkout of recovery commit 1823b7c was used with the workshop changes, Windows PowerShell, Node.js 24.24.0, Docker Desktop Linux containers and host FFmpeg. Tools and Docker caches were already present. The host Python alias was unavailable. The Python renderers ran inside Docker. V6 ran directly on Windows.

| Check | Observed result |
|---|---|
| Historical test image | 90 passed across eight suites, including the two V3 suites |
| Calendar | 260 CSV rows, 260 caption files and 17 writer tests passed |
| Arabic queue simulation | 15 modules and 12 blocked paths passed from its own directory |
| V3, V4, V4.3, V4.5.1, V4.6, V4.7, V5.0, V6.0 | Eight H.264 MP4 files, each 1280 × 720, 15 seconds, 180 decoded frames |
| Archive validator | Five checks passed, including source seals and local documentation links |
| Tour | 120 seconds, 1,440 decoded frames and eight annotated stills |
| V5 voice exercise | Windows desktop speech mixed into a separate H.264 and AAC file. Video duration 15 seconds, audio about 14.95 seconds. |

## How to reproduce

1. Follow [Installation](INSTALLATION.md) and [the offline test commands](runbooks/README.md).
2. Run the [sequential tour loop](USER-GUIDE.md). The launcher checks the codec, size, duration and decoded frame count. A failed check terminates the job.
3. Repeat the [V5 narration exercise](FIRST-VIDEO.md). Testing used a temporary destination and FFprobe, without opening a desktop player.

## Boundaries

The first queue attempt from the repository root halted. Running it from Season-01-AR passed. The pilot director required missing speech metadata. The preview stages empty cue arrays in a temporary directory. Speech alignment and character lip sync remain outside this test.

These checks cover short excerpts with synthetic timing. They do not certify a full episode rebuild, original voices, every visual frame, a new Linux host, live inference, n8n import, Kubernetes deployment or publication to social accounts.
