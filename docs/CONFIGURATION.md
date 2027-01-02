# Configuration reference

## Workshop

Use command arguments for version and duration. No .env file is required. The launcher uses the OS temporary directory, the local lap-history-tests image and the repository's Canvas install. It supplies NODE_PATH to its own V6 child process. There is no global environment edit.

## Planner and writer

| Setting | Meaning | Workshop guidance |
|---|---|---|
| MODE | Writer operation mode | Keep preview. The root Compose service sets it explicitly. |
| STATE_DIR | Calendar, outbox, proofs and ledger | Container default /state. Use a new empty directory for persistent work. |
| AI_REVIEW_REQUIRED | Require a valid proof before delivery | Root sandbox sets true. Standalone code defaults to false. |
| OLLAMA_MODEL | Reviewer and writer model identity | Default qwen3:8b. Changing this requires new review evidence. |
| CONNECTED_ON | Connection age reminder | Leave unset for offline work. |
| BUFFER_API_KEY | Delivery credential | Omit for local work. |
| BUFFER_ORG_ID, BUFFER_CHANNEL_ID, BUFFER_PROFILE_NAME | Expected destination identity | Only configure in a separately authorized integration. |
| TEST_VOICE_PATH | Arabic model root override | Defaults to /models in the Arabic worker. |

[Root Compose](../compose.yaml) · [Writer](../kubernetes-motion-2027/app.py) · [Buffer client](../kubernetes-motion-2027/buffer_api.py)

The root .env.example controls the Compose project name. The nested campaign Compose file expects its own environment and persistent storage. Do not copy production secrets into a checkout. Keep account tokens, personal state and models out of commits, screenshots and release assets.
