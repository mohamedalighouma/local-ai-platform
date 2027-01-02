# Troubleshooting the workshop

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


Read the first error above the Node stack trace. Preserve the printed workspace until you know which stage failed.

| Symptom | Check | Recovery |
|---|---|---|
| Python opens Microsoft Store | Windows execution alias | Build lap-history-tests. Only Docker needs Python for the previews. |
| npm.ps1 cannot be loaded | PowerShell policy | Run npm.cmd ci --prefix motion-studio-v6. Use node for the launcher. |
| Docker cannot connect | docker info | Start the Linux engine and wait for readiness. |
| Image missing or Pillow import fails | docker image inspect lap-history-tests | Rebuild with the exact command in [Installation](INSTALLATION.md). |
| Mount denied or missing fonts | Repository path and Docker file sharing | Use a shared local checkout. Check versions/v3/fonts and preserve relative paths. |
| Input digest mismatch | git status --short and git diff | Use a clean clone with repository line endings. Preserve your edits separately. Never replace expected hashes to force a pass. |
| Cannot find @napi-rs/canvas | Node version and install directory | Install the locked dependencies in motion-studio-v6 on the current OS. |
| Missing audio/cues.json or work/lips.json | Direct pilot invocation | Use the workshop command. Only the staged visual preview supplies empty arrays. |
| Queue says halted instead of complete | Current directory | Change to motion-studio-v6/Season-01-AR and run node test-queue.cjs there. |
| FFmpeg or FFprobe not found | PATH in a fresh terminal | Add the bin directory and reopen the terminal. |
| Unknown encoder libx264 or missing drawtext | FFmpeg build | Install a build with H.264 and text drawing for the tour. |
| Output is silent | Check the selected task | Follow the [voice-over exercise](FIRST-VIDEO.md) to add a spoken explanation. |
| Calendar vanishes | Root Compose uses temporary state | Follow the [persistent CSV procedure](DEPLOYMENT.md). |
| A job failed midway | Inspect the temporary frames and available disk space | Retry with one second and a fresh workspace. Remove only your own failed job directory after diagnosis. |

For a useful bug report include version, exact command, runtime versions and the first error. Redact personal paths, API keys, OAuth files and account identifiers.
