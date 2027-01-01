# Operations and reproduction

## Safe verification

From the repository root use Git, Docker with Linux containers, Python 3.12 and Node.js 24. Build one image at a time. Initial builds require registry access. No account credentials, host work volumes or GPU are needed.

~~~sh
python tests/test_archive.py
docker compose config -q
docker compose build planner
docker compose run --rm planner
docker compose run --rm --entrypoint python planner -m unittest test_motion
docker build -t lap-history-tests -f tests/Dockerfile tests
docker run --rm --network none --read-only --cap-drop ALL --tmpfs /tmp:rw,size=128m --memory 512m --cpus 1 -v "${PWD}/versions:/archive:ro" lap-history-tests
cd motion-studio-v6/Season-01-AR
node test-queue.cjs
~~~

Use PowerShell or a POSIX shell. V4 binds two loopback ports. Running directly on Windows can change refusal and port reuse behavior. The isolated test image gives it a separate network namespace. The history runner uses Pillow and NumPy. It never mounts a Docker socket, OAuth directory, production ledger or media.

## Restoring a workshop

1. Start from the [version index](../version-history/README.md). Preserve version-local imports. Keep the archived V4 engine hashes intact. Original artwork is shared by content across snapshots. Font licenses accompany the font files.
2. Use a disposable workspace. Provide compatible FFmpeg, FFprobe, Piper, ONNX Runtime and the specific model versions named in voice.py. Confirm the model hashes and licenses independently. Use the V6 package lock with npm ci for Canvas. Install the Arabic model separately and mount it read-only at /models. Reserve /out for disposable work.
3. Review the historical Docker image pins and absolute paths before invoking a worker. Some images and local player packages are unavailable in this archive. Never relax a hash check to accept another build. Assemble new receipts under a separate version.
4. Verify the track map with ffprobe -v error -show_streams -show_format -of json FILE.mp4 and compare Get-FileHash -Algorithm SHA256 FILE.mp4 with the appropriate manifest. Do not equate metadata inspection with decoding.

## Recovery decisions

| Incident | First response | Resume condition |
|---|---|---|
| Invalid chapter | Quarantine the partial output and retain receipts | Source version, frame count and SHA-256 agree or an isolated rebuild is approved |
| Queue lock remains | Check process ownership and the last confirmed module | No live owner and prerequisite release has passed |
| High memory pressure | Defer new jobs and inspect Docker stats and disk | Capacity for one bounded worker |
| Changed review | Hold the artifact and check source evidence | Matching model, version, support and both digests |
| Timeout after scheduling | Preserve uncertain rows and inspect the remote queue | A unique receipt reconciles the intended slot |
| YouTube 429 or interrupted transfer | Preserve the resumable session and query the offset | Backoff elapsed and server state is known |
| Playlist mismatch | Stop writes. Check channel, ownership, privacy and existing members | Only missing public items remain |

## Security review

Gitleaks scans Git history and the working export. The recovery also reviewed hard-coded IDs, OAuth filenames, user paths, email patterns and embedded data. Historical commits contain an earlier workstation label, a public YouTube channel identifier and the author’s GitHub noreply address. Current adapters read destination identifiers from private configuration. The history was preserved. Public licensing contacts in upstream notices are intentional.

The n8n exports are inactive. Preview overrides and read-only state reduce accidental writes. Legacy production utilities can publish if configured, including on import. Do not run these against live accounts from a checkout. Keep GitHub Actions secrets empty. Treat a scanner pass as bounded evidence. The release manifest tests validate metadata and original source hashes. Original videos remain outside Git.

Future work includes locked renderer images, complete licensed fixtures and end-to-end testing against disposable accounts. Public visibility requires a separate owner decision.

## Verify private masters locally

The [optional verifier](../../tests/verify_media.py) reads a single project from the CSV and compares file sizes and SHA-256 sequentially. Run it outside peak rendering windows. CI never needs these files.

~~~powershell
python tests/verify_media.py Motion-Studio-v4 "$env:LOCALAPPDATA\AI-Agents-365\Motion-Studio-v4"
~~~

The first recovery scan rejected Pillow 12.2.0 in the new test image. The test dependency was updated to 13.0.0. No production runtime was changed.
