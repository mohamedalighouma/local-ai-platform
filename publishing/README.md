# Publishing and account boundaries

~~~mermaid
flowchart TD
  N[n8n schedule] --> A[Audit service and PostgreSQL lock]
  A --> S[SQLite reservation]
  S --> B[Buffer API]
  B --> L[LinkedIn queue receipt]
  M[QA approved master] --> Y[YouTube OAuth and resumable upload]
  Y --> R[Receipt and processing audit]
  R --> P[Playlist set difference]
  P --> V[Verify membership]
~~~

[Campaign YouTube adapter](../kubernetes-motion-2027/youtube/yt_direct.py) handles OAuth 2.0, refresh and upload session offsets. [V6 transfer](../motion-studio-v6/YouTube-Season-01/transfer.py) stages English transfers. [English release](../motion-studio-v6/YouTube-Season-01/Release-06-15/publish.py) and [Arabic release](../motion-studio-v6/YouTube-Season-01/Release-AR/publish_ar.py) have distinct guards. Transient errors including 408, 429 and selected 5xx responses trigger bounded backoff and an offset query against the same session.

The [overnight publisher](tonight/publish.py) replaces its receipt file atomically, distinguishes blocked work from completed entries and consults the remote catalog. The [playlist organizer](tonight/playlist-organizer.py) reads completed public receipts and published SQLite rows. It verifies ownership, paginates existing members, computes missing IDs, checks channel and visibility, inserts missing entries and verifies responses. Its quota branch waits 24 hours. Other failures back off up to a day. It uses separate OAuth material.

Archived processing checks show English 01–15 and Arabic 01–03 as public, processed HD with successful status. The first five English records recur in the later audit. Count them once. These observations do not verify current availability, audience or playlist completion.

## Configuration

The [empty template](.env.example) names channel and playlist settings. EXPECTED_FIRST_FIVE is an ordered comma-separated list of five verified IDs for the historical English guard. Keep account identifiers and OAuth files outside source control. Use distinct test identities in isolated installations. No publisher is part of the root Compose project. Historical scripts can act on import and must never be imported by CI.
