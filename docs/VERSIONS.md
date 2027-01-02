# Pick an engine

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


[Two-minute tour with English captions](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-1.0.0/Motion-Studio-Tour.mp4) · [Technical history](version-history/README.md) · [Historical evidence](multilingual-production/README.md)

Start with V3 for timing, V4.7 for gateway diagnosis, V5 for release engineering or V6 for animation. Click the version for its architecture, installation, lab and migration notes.

| Tour | Build | Learning goal | Sample | Release |
|---|---|---|---|---|
| 00:00 | [V3](../versions/v3/README.md) | Synchronize two narrations | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v3/v3.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v3) |
| 00:15 | [V4](../versions/v4/README.md) | Explain a refused connection | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4/v4.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v4) |
| 00:30 | [V4.3](../versions/v4.3/README.md) | Recover one chapter | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.3/v4.3.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v4.3) |
| 00:45 | [V4.5.1](../versions/v4.5.1/README.md) | Make evidence readable | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.5.1/v4.5.1.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v4.5.1) |
| 01:00 | [V4.6](../versions/v4.6/README.md) | Direct attention to the route | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.6/v4.6.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v4.6) |
| 01:15 | [V4.7](../versions/v4.7/README.md) | Replay a gateway failure | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v4.7/v4.7.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v4.7) |
| 01:30 | [V5.0](../versions/v5.0/README.md) | Decide whether to release | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v5.0/v5.0.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v5.0) |
| 01:45 | [V6.0](../versions/v6.0/README.md) | Stage a character scene | [MP4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/workshop-v6.0/v6.0.mp4) | [Notes](https://github.com/mohamedalighouma/local-ai-platform/releases/tag/workshop-v6.0) |

## What the numbers mean

The recovery tag recovery-2027-01-01 identifies the imported archive. The workshop-v tags point to a shared revision containing the guides and executable previews. They document recovered designs and do not assign historical release dates. V2, V4.1 and V4.2 survive as embedded stages. V4.5 has a media candidate. None of these four has an independent workshop engine.

## Reproduce a particular guide

~~~sh
git clone --branch workshop-v4.7 --depth 1 https://github.com/mohamedalighouma/local-ai-platform.git gateway-workshop
cd gateway-workshop
docker build -t lap-history-tests -f tests/Dockerfile tests
node workshop/first-video.cjs v4.7
~~~

A tag checkout is detached. Use a new branch to experiment. Keep reviewed inputs, engine locks and batch receipts together. Move editable story ideas into a fresh project, regenerate evidence and retime speech before comparing the two outputs.
