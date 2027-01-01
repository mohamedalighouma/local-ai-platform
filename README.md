# Local AI Platform

**Mohamed Ali Ghouma | DevOps & AI Platform Engineering**

A local-first technical content production, validation and delivery platform. This repository is a source-only portfolio snapshot of the existing Windows project, not a fully portable distribution or a Kubernetes deployment.

## Components

- `kubernetes-motion-2027/`: Python production and review workers, local Ollama/Qwen3 evidence-assisted quality checks, FFmpeg media processing, and publishing integration. The live installation has 260 AI review records.
- `motion-studio-v6/`: Node.js/Python animated production engine, local speech synthesis, English and Arabic season workers, sequential queues, QA checks, and release/publishing helpers. Existing reports describe 30 technically verified half-hour language versions (15 hours).

## Architecture

```mermaid
flowchart LR
  A[Official documentation and content] --> B[Python / Node workers]
  B --> C[Ollama + Qwen3 local review]
  C -->|rework| B
  C --> D[Quality gates / SHA-256]
  D --> E[SQLite delivery ledger]
  E --> F[n8n / REST publishing integrations]
```

Ollama runs in a local Docker container. The established short-form review worker calls its service internally; the V6 optional script-writing adapter has a different default endpoint and needs configuration and a fresh integration test. The media renderer is separate from network-enabled publishing. No live Kubernetes cluster is accessed by Motion Studio.

## Safety and reproducibility

This is a reviewed-for-secrets source snapshot, not an unattended installer. Do not execute live publishing commands without reviewing the target account and explicitly enabling the intended mode. The original host remains unchanged. Model weights, cached synthetic voices, media, fonts, production databases, logs, private account configuration, secrets, and generated outputs are intentionally excluded. Several legacy production scripts rely on host-local assets or cached images; obtain those dependencies lawfully and configure them before rendering. No licence for third-party material is granted by this snapshot. Source files retain their original implementation and may contain local paths; publishing adapters require configuration.

See the component READMEs for implementation details and the existing offline test/preflight mechanisms. Static source checks are not a claim that the exported snapshot has passed an end-to-end render or publishing test.
