# Local AI Platform

**Mohamed Ali Ghouma · DevOps & AI Platform Engineer**

A Windows workstation produces two kinds of educational media. Kubernetes Motion 2027 prepares a year of technical posts. Motion Studio V6.0 renders interactive English and Arabic episodes. The engineering challenge is to keep expensive rendering, local model review and network delivery independent so a failed upload cannot silently trigger a second post.

![Two production paths, their quality gates and delivery boundaries](docs/architecture.svg)

**Start here** — The root Compose project runs the real calendar planner offline. Production media, account configuration, trained weights and live state stay on the original host. Kubernetes is the subject of the content. This project has no tested Kubernetes deployment.

[Motion Studio architecture by version](docs/motion-studio-versions.md) covers eight Windows builds from V3 through V6.0, including French editions and episode-level validation.

## Verified workload

Evidence inspected on 1 January 2027. These are production records, independent of CI simulations.

| Workload | Observed result | Evidence and limits |
|---|---:|---|
| Calendar | 260 distinct slots | Offline planner, 30 Dec 2026 through 28 Dec 2027 |
| AI review | 260 pass records | Local state/ollama-review JSON grouped by version 3, qwen3:8b and status. Historical verdicts, no fresh inference |
| Bilingual season | 30 × 1,800 seconds = 15 hours | 14 English and 15 Arabic QA-PASS reports with successful interaction checks. [English module 03](motion-studio-v6/Learning-Specials/QA.md) has a separate media report |

These figures measure prepared content. They do not establish upload counts, audience reach or uptime. The original masters were not rehashed for this review.

## Reproduce the offline deployment

Install Git and Docker with Linux containers and the Compose v2 plugin. Use a fresh clone and an authenticated GitHub account with read access. The initial build downloads the Python base and OS packages. The worker runs without network access.

~~~sh
git clone https://github.com/mohamedalighouma/local-ai-platform.git
cd local-ai-platform
docker compose config -q
docker compose build planner
docker compose run --rm planner
docker compose run --rm --entrypoint python planner -m unittest -v test_motion
docker compose -f kubernetes-motion-2027/compose.yaml config --no-env-resolution -q
~~~

Expect "LOCAL ONLY", 260 slots and 17 passing writer tests. The sandbox mounts only the catalog, limits CPU to half a core and memory to 256 MiB, drops capabilities and discards temporary state on exit. The root [.env.example](.env.example) shows the default project name. No secrets or recurring service subscription are needed.

For a persistent calendar and captions, run the following in a fresh checkout using Python 3.12 and Node.js 24. Use python3 if required. The plan writes to kubernetes-motion-2027/state by default. Keep STATE_DIR unset or point it at a new empty directory.

~~~sh
python kubernetes-motion-2027/app.py plan
cd motion-studio-v6/Season-01-AR
node test-queue.cjs
~~~

The simulation runs 15 modules and exercises 12 blocked paths using test doubles. For rendering development, run npm ci in motion-studio-v6 and separately in Learning-Specials. Install FFmpeg and FFprobe on PATH and install [studio requirements](kubernetes-motion-2027/studio/requirements.txt) in a dedicated Python environment. The [studio](motion-studio-v6/README.md) and [season](motion-studio-v6/Season-01/README.md) guides describe the full installation. Supply compatible licensed voices, fonts, opening assets and host images separately. Legacy launchers assume the original paths and may start real jobs.

## Architecture and technology

~~~mermaid
flowchart TD
    C[Catalog and source URLs] --> R[Python review_v3]
    R --> D[Allowlisted documentation]
    R --> O[Ollama Qwen3 8B]
    O --> R
    R --> P[Versioned review proof]
    P --> G{Writer checks proof and media}
    G -->|Changed or missing| H[Hold for review]
    G -->|Approved| S[SQLite jobs]
    S --> B[Buffer API]
    B --> L[LinkedIn]
    V[Node.js Canvas and Python speech workers] --> F[FFmpeg encode and FFprobe checks]
    F --> Q[Interactive and release QA]
    Q --> Y[YouTube REST upload]
~~~

| Layer | Implementation |
|---|---|
| Host and scheduling | Windows, PowerShell, Docker and Compose. Sequential season queues limit contention with inference and uploads |
| Workflow automation | A separate n8n installation runs alongside audit, insights and crosspost services. Its workflow definitions and credentials are outside this export. The Python writer owns Buffer reservations |
| Local inference | [Review worker](kubernetes-motion-2027/review_v3.py), Ollama HTTP chat, Qwen3, JSON evidence and source cache |
| Media | Node.js CommonJS, @napi-rs/canvas, Python, Piper speech tools, ReportLab, PyMuPDF, FFmpeg and FFprobe |
| State and delivery | SQLite, JSON proofs, SHA-256, [Buffer adapter](kubernetes-motion-2027/buffer_api.py), LinkedIn reporting and [YouTube OAuth and resumable uploads](kubernetes-motion-2027/youtube/yt_direct.py) |

### Inference and artifact integrity

The v3 reviewer expects /work/motion and /work/state. It retrieves evidence from kubernetes.io, helm.sh and argo-cd.readthedocs.io. It calls http://mag-kubernetes-ollama:11434/api/chat on the host Docker network with JSON output, temperature 0, an 8,192-token context and a 900-second timeout. Keep the model service internal. The optional [story adapter](motion-studio-v6/storyroom.py) uses loopback /api/generate and needs its own connectivity test.

Set AI_REVIEW_REQUIRED=true in the writer environment to enforce the gate. The source defaults to false when omitted. The writer compares version, model, pass status, support, canonical content digest and MP4 SHA-256. A changed artifact needs a fresh review. Hashes bind the reviewed bytes to the upload and rely on a trusted proof directory.

### Publishing and recovery

~~~mermaid
stateDiagram-v2
    [*] --> Eligible
    Eligible --> Held: conflict or failed gate
    Eligible --> Reserved: SQLite BEGIN IMMEDIATE
    Reserved --> Eligible: upload failed before scheduling
    Reserved --> Scheduled: verified remote receipt
    Reserved --> Uncertain: ambiguous schedule response
    Uncertain --> Scheduled: exact queue match
    Uncertain --> Investigation: no unique match
~~~

[The writer](kubernetes-motion-2027/app.py) checks occupied days and normalized captions, then commits a reservation with state uncertain before the network call. The reservation survives a process crash. A confirmed scheduling response must match the requested time. Keep a single sender and a single ledger per channel.

| Symptom | Operator procedure |
|---|---|
| Review pending or changed video | Check the model tag, source availability, review version and both digests. Correct the input and rerun review before releasing |
| Upload failed before scheduling | Check connectivity and media integrity. Confirm the provisional row was released, then allow the next eligible cycle |
| Timeout after schedule request | Pause delivery, inspect the remote queue and compare channel, text and due time. Allow exact reconciliation. Preserve ambiguous rows and investigate before resuming |
| Locked database or interrupted queue | Check for another worker. Preserve the ledger with a consistent SQLite backup. Compare job state and remote receipts before restarting a single worker |
| Resource pressure | Defer new renders, let the current transfer finish and inspect Docker stats, free disk and model memory before resuming sequential work |

## Security and delivery boundaries

The nested [writer Compose file](kubernetes-motion-2027/compose.yaml) targets a persistent installation and defaults to a loop. Keep it separate from the sandbox. Its [.env.example](kubernetes-motion-2027/.env.example) starts in preview mode. Store Buffer credentials in a private environment file and mount YouTube secrets separately under /ytsecrets. Restrict host file access. Never share credentials with renderers or CI. Verify channel ownership, existing queues and explicit approval before enabling live delivery.

[GitHub Actions](.github/workflows/checks.yml) runs sequentially with read-only repository access. It scans Git history with Gitleaks, checks Python with Ruff and JavaScript with Node, exercises recovery and duplicate prevention, validates both Compose files, builds and tests the writer, audits both npm lockfiles and runs Trivy on the tree and image. The image gate targets fixable high and critical findings. No image push, social publication or cluster deployment runs in CI.

**Future work** — Package the remaining renderer dependencies, lock Python transitive versions, export sanitized n8n workflows and exercise a full disposable render with licensed fixtures. The offline deployment covers planning and simulated delivery.

**Author** — [Mohamed Ali Ghouma](https://github.com/mohamedalighouma)
