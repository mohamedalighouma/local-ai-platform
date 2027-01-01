# The sound of Cluster City

The pilot uses two original AI-generated recordings made for this production with OpenAI Sound. Both were commissioned with text directions, without reference recordings or musical quotations. One is an instrumental suite. The other contains isolated sound effects. Neither requires an online service to play or edit. Keep the two compressed production assets in `audio/` alongside the engine. Regenerating them is unnecessary.

## Source cue sheet

These are edit points in the source files, in seconds from decoded sample zero. They are independent of episode time. Trim before placing a sound. Levels are measured from decoded stereo samples over the listed intervals and rounded to 0.1 dBFS. RMS is a signal-level measurement, not integrated loudness.

| Source | In | Out | Cue | Peak | RMS |
| --- | ---: | ---: | --- | ---: | ---: |
| score.mp3 | 0 | 21 | Lost signal • a high mallet call over shifting strings | −15.8 | −33.1 |
| score.mp3 | 24 | 48 | Skiff flight • bouncing strings and woodwind runs | −8.2 | −26.9 |
| score.mp3 | 48 | 72 | The puzzling clue • clockwork pulse and low reeds | −11.7 | −30.7 |
| score.mp3 | 72 | 95 | Lights on • the call returns, answered by rising strings | −11.8 | −31.8 |
| fx.mp3 | 0 | 1.35 | Distress • three pings, half a second apart | −22.7 | −32.3 |
| fx.mp3 | 3.2 | 5.9 | Skiff flyby | −23.7 | −41.8 |
| fx.mp3 | 8.7 | 9.95 | Latch and metal thud | −10.3 | −30.8 |
| fx.mp3 | 11 | 11.9 | Small electrical sputter, very quiet | −44.7 | −66.3 |
| fx.mp3 | 13.95 | 14.3 | Confirmation chirp | −24.6 | −38.8 |
| fx.mp3 | 14.35 | 16 | Sparkle tail | −35.8 | −52.8 |

A fourth ping starts at 1.49 seconds. The trim protects the three-pulse story signal. For a stronger recall late in the story, leave a gap in the underscore before the first ping. Reserve the full string swell near source second 89 for the emotional payoff. Give the tiny sputter an independent gain setting. It will disappear under a loud cue at its original level.

## Verification

The source WAVs were auditioned in overlapping windows from start to finish. Both production MP3s decode in FFmpeg to two channels at 32 kHz, respectively 96.000 and 18.000 seconds, at 80 kb/s. Some players include encoder padding in duration displays. The instrumental suite leaves about three seconds of space before the flight and resolves into quiet at the end. Use fades at editorial cuts. Preserve the final decay where the scene allows.
