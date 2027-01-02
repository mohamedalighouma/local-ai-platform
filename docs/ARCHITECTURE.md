# Architecture and data boundaries

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


## Workshop

~~~mermaid
flowchart TD
  A["Version and duration"] --> B{"Engine"}
  B -->|V3 through V5| C["Read-only Python engine in Docker"]
  B -->|V6| D["Temporary Node Canvas pilot"]
  C --> E["Numbered JPEG frames"]
  D --> E
  E --> F["FFmpeg H.264 encode"]
  F --> G{"FFprobe checks"}
  G -->|Pass| H["Print MP4 path"]
  G -->|Fail| I["Keep workspace for diagnosis"]
~~~

[The launcher](../workshop/first-video.cjs) creates a unique host workspace. The [Python adapter](../workshop/frames.py) uses a uniform timeline and the source scene classes. It replays project checks in V4.3–V4.7 and collects lab evidence in V5. The [V6 adapter](../workshop/frames.cjs) copies only the drawing modules and shots and supplies empty speech cues. Each route uses the original scene code. Neither calls a publication API.

## Full production paths

~~~mermaid
flowchart TD
  A["Script and evidence"] --> B["Speech and alignment"]
  A --> C["Scene design"]
  B --> D["Timed rendering"]
  C --> D
  D --> E["Track and playback QA"]
  E --> F["Creator review"]
  F --> G["Optional YouTube delivery"]
  H["Campaign catalog"] --> I["Source checks and Ollama"]
  I --> J["Proof and media checks"]
  K["n8n schedule"] --> L["Audit lock"]
  L --> J
  J --> M["Writer ledger"]
  M --> N["Optional Buffer delivery"]
~~~

The campaign catalog and the studio have different state. A successful render provides no evidence of upload. A planner slot is a scheduled intention. A reviewer pass binds a particular content digest and video hash. The writer must reconcile a delivery with uncertain remote status before retrying.

[Version diagrams](motion-studio-versions.md) · [Platform design](architecture/README.md) · [Delivery recovery](../publishing/README.md)
