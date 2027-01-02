# Full episode validation on Windows

On 2 January 2027 the Windows workstation used clean public clones with the Git credential helper disabled, empty project caches, Node.js 24.24.0, FFmpeg and FFprobe on PATH. The test did not mount existing production directories into the build. The host already had Git, Docker Desktop, Node and FFmpeg. This was a clean checkout test on a configured workstation, not an operating system reinstall.

## Download the verified builds

Each file runs 1,800 seconds at 1920 × 1080. The links below are the final MP4s. The separate input releases contain tracks intended for the launcher.

| Edition | Language | Indexed frames | Bytes | SHA-256 prefix |
|---|---|---:|---:|---|
| [v3-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v3-30min.mp4) | EN + FR | 21600 | 117604367 | 5b1dddc5e145 |
| [v4-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4-30min.mp4) | EN + FR | 21600 | 137600101 | 34925f505513 |
| [v4.3-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.3-30min.mp4) | EN + FR | 21600 | 120945432 | e5fbc9912912 |
| [v4.5.1-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.5.1-30min.mp4) | EN + FR | 43200 | 127381561 | a85d1a4183f5 |
| [v4.6-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.6-30min.mp4) | EN + FR | 43200 | 128181159 | 1e15f953be2c |
| [v4.7-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v4.7-30min.mp4) | EN + FR | 43200 | 129994698 | 64a7745bd452 |
| [v5.0-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v5.0-30min.mp4) | EN + FR | 43200 | 149380685 | 2089bfec7947 |
| [v6.0-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v6.0-30min.mp4) | EN | 21900 | 503093051 | 6ed31c4cb8d7 |
| [v6.0-ar-30min.mp4](https://github.com/mohamedalighouma/local-ai-platform/releases/download/full-episodes-1/v6.0-ar-30min.mp4) | AR | 21900 | 498124163 | f5a3af58f5e1 |

[Full file digests](SHA256SUMS.txt) identify these particular muxes. Another FFmpeg build may write different container metadata. The acceptance check compares compressed streams as well as the media layout.

## Checks performed

- Public release download and SHA-256 verification against the checkout manifests.
- Assembly of each file from separate picture and soundtrack containers. The launcher verified the encoded picture and audio packets.
- Independent [validation](validate.cjs) of each output. FFmpeg decoded all audio tracks and sought to 0, 900 and 1,799 seconds. Audio and subtitle packet hashes matched their source tracks. Each bilingual film had two audio and two subtitle streams. Each V6 language edition had one of each.
- The V4 picture was newly rendered from all 80 scenes with the V4 engine at 12 fps in an isolated Linux container on Windows. The production picture cache for the other engines came from the archived masters. Each original master was checked against the [historical media inventory](../docs/multilingual-production/media.csv) before track extraction.

The assembly checks do not imply manual review of every frame, synthesis of new dialogue or a complete native-rate source rerender for every edition. This test did not exercise live publishing or account credentials.

## Reproduce the acceptance check

Run the following PowerShell block from the root of a clean clone. It creates nine separate outputs sequentially. Allow several GB of free space for the cache and results.

~~~powershell
foreach ($version in 'v3','v4','v4.3','v4.5.1','v4.6','v4.7','v5.0','v6.0','v6.0-ar') {
  $result = node production/episode.cjs $version
  if ($LASTEXITCODE) { throw "Build failed for $version" }
  node production/validate.cjs $version $result[-1]
  if ($LASTEXITCODE) { throw "Validation failed for $version" }
}
~~~

[Return to installation](README.md)