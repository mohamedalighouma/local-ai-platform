# User guide

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


## Render a sample

From the repository root run `node workshop/first-video.cjs VERSION SECONDS`. The [version list](VERSIONS.md) is exact and case sensitive. V3 and 15 seconds are the defaults. The allowed range is 1–15 whole seconds. Run one job at a time. Each job prints a workspace followed by the verified file path. On failure check the first error above the Node exception.

| Task | Command | Result |
|---|---|---|
| Smoke test | `node workshop/first-video.cjs v3 1` | 12 frames |
| Inspect the gateway | `node workshop/first-video.cjs v4.7 10` | Scene 75, 120 frames |
| Compare characters | `node workshop/first-video.cjs v6.0` | First 15 seconds of the visual pilot |

[Save an MP4 and narrate it](FIRST-VIDEO.md). After saving your output, remove only the temporary job folder printed by that run. Successful jobs discard JPEG frames. Failed jobs retain them for inspection.

## Rebuild the tour in PowerShell

Prepare both dependencies in [Installation](INSTALLATION.md). FFmpeg must include drawtext. This loop waits for each video before starting the next.

~~~powershell
$paths = foreach ($v in 'v3','v4','v4.3','v4.5.1','v4.6','v4.7','v5.0','v6.0') {
  $result = node workshop/first-video.cjs $v
  if ($LASTEXITCODE) { throw "Failed on $v" }
  $result[-1]
}
node workshop/tour.cjs @paths
~~~

Open Motion-Studio-Tour.mp4 in the printed tour directory. Expect 1,440 frames and 120 seconds. Each screenshot comes from second four of the labelled clip. The tour includes English annotations, without audio.

## Explore a new lesson

1. Write a question and a falsifiable observation. For example, identify which endpoint is ready before deciding to route traffic.
2. Keep the fixture and expected result in a new project outside sealed directories. Verify the observation in an isolated lab.
3. Sketch the decision, diagram and answer. Map each shot to one cue. For V6 read the [pilot shot list](../motion-studio-v6/shots.txt) and compare it with [the director](../motion-studio-v6/director.cjs).
4. Record or synthesize licensed speech and align every language. Replace the temporary clock with measured cues in your own adapter. The sample CLI accepts the supplied scenes only.
5. Check every answer against the fixture, inspect captions and test playback. [The runbook](runbooks/README.md) describes the full production dependencies and limits.

## Calendar and publishing

Use [Deployment](DEPLOYMENT.md) to create a calendar. Keep plans separate from rendered media. Inspect [automation](../automation/README.md) and [publishing](../publishing/README.md) before considering any external delivery.
