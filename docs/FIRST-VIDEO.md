# Produce, inspect and keep your first MP4

**Full production:** [Build a 30-minute episode with original audio and subtitles](../production/README.md) · [Windows results](../production/WINDOWS.md). The earlier workshop below covers a different scope.


Finish [installation](INSTALLATION.md). Run from the repository root. Start with the readiness case in V5. The same procedure works with any [version ID](VERSIONS.md).

## 1. Choose a story

Open [the release fixture](../versions/v5.0/lab/replay.json) and [the lesson](../versions/v5.0/lesson.json). The first question asks whether you would ship. Compare Running with the first endpoint's readiness. Decide which observation should block the release.

## 2. Render and save

PowerShell can capture the last line and keep the result in your Videos folder. Choose a fresh name on each run.

~~~powershell
$result = node workshop/first-video.cjs v5.0
if ($LASTEXITCODE) { throw 'Render failed' }
$clip = $result[-1]
$dest = Join-Path ([Environment]::GetFolderPath('MyVideos')) ("release-" + [guid]::NewGuid() + ".mp4")
[IO.File]::Copy($clip, $dest)
Start-Process $dest
~~~

In Bash use the path printed by the launcher in place of PATH_FROM_LAST_LINE.

~~~sh
node workshop/first-video.cjs v5.0
cp -n "PATH_FROM_LAST_LINE" ./release.mp4
ffprobe -v error -show_streams ./release.mp4
~~~

![Release question](previews/v5.0.jpg)

## 3. Check independently in PowerShell

~~~powershell
ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,nb_read_frames,duration -of json "$dest"
~~~

Expect h264, 1280 × 720, 180 decoded frames and 15 seconds. The helper checks these values before printing the final path. Check for a readable title and visible movement yourself. This silent cut uses timing fixtures and omits the original speech, episode opening and quizzes.

## 4. Add a short English voice-over on Windows

Use Windows PowerShell 5.1 and an installed English desktop voice. This exercise uses the local operating system synthesizer. It is independent of the historical Piper voices.

~~~powershell
Add-Type -AssemblyName System.Speech
$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
$wav = [IO.Path]::ChangeExtension($dest, 'wav')
$spoken = [IO.Path]::ChangeExtension($dest, 'spoken.mp4')
try {
  $english = $voice.GetInstalledVoices() | Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name -like 'en-*' } | Select-Object -First 1
  if (!$english) { throw 'Install an English desktop voice first' }
  $voice.SelectVoice($english.VoiceInfo.Name)
  $voice.SetOutputToWaveFile($wav)
  $voice.Speak('Would you ship this release? The Pod is running. Check endpoint readiness before sending traffic.')
} finally { $voice.Dispose() }
ffmpeg -v error -n -i "$dest" -i "$wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -af apad -shortest "$spoken"
ffprobe -v error -show_entries stream=codec_name,duration "$spoken"
Start-Process $spoken
~~~

Look for H.264 and AAC. Listen through the last word. Keep the line shorter than the cut because the video sets the end time. On Linux supply your own short recorded WAV and use the same FFmpeg arguments with your file paths.

## 5. Extend the exercise

Change the spoken line and save a new output. For a different picture, select another [workshop](VERSIONS.md). Editing a reviewed historical lesson invalidates its evidence. See [the user guide](USER-GUIDE.md) before creating a new project.
