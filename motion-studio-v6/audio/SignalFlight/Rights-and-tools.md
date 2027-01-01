# Signal Flight

**Opening theme for The Kubernetes Adventures — Journey into the AI Cluster**  
Series created by **Mohamed Ali Ghouma** · Motion Studio V6.0 · English · 25 seconds · 125 BPM

## Release notes

**Check the title before commercial release.** Kubernetes® is a [registered trademark of The Linux Foundation](https://www.linuxfoundation.org/legal/trademarks). The proposed series title appears in both the artwork and the sung finale. The Foundation's [usage policy](https://www.linuxfoundation.org/legal/trademark-usage) allows factual references and cautions against using its marks in product names and logos. No trademark clearance was obtained. Ask [the Foundation](mailto:trademarks@linuxfoundation.org) about this specific title and artwork, or use an independent series name and describe the educational subject separately. If renaming, update the title frame, lyrics, vocal sources, MIDI lyric events and release metadata together.

Suggested description credit for an independent release

> Created by Mohamed Ali Ghouma. Music and animation produced with AI assistance. Vocals synthesized using CMU Flite and WORLD. Kubernetes® is a registered trademark of The Linux Foundation. This independent series has no affiliation with or endorsement from The Linux Foundation or CNCF.

**Keep the creative record.** Save the supplied lyrics, editable score, dated edits, rendering code and approved masters. [French law, Article L112-2](https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000006278875) identifies musical compositions and audiovisual works as copyright categories. For AI-assisted work, protection can depend on the original creative choices a human contributed. The [European Parliament research briefing](https://research.europarl.europa.eu/EPRS_BRI%282026%29796995?locale=EN) explains this distinction. This production record gives no guarantee of exclusivity, registration, commercial clearance or an absence of automated copyright claims. No external similarity search was performed.

## Source register

| Asset | Origin and reuse considerations |
|---|---|
| Series title and words | Supplied by the creator for this project. The performance adapts syllable durations and phonetic spelling. Retain the creator's credit and confirm rights in any replacement text. |
| Score, instrumentation and sound effects | New AI-assisted melody, harmony, rhythm and arrangement in code. The instruments, percussion and effects use procedural synthesis. No existing theme, sampled music, loop library or commercial instrument pack was imported. MIDI playback timbre depends on the player's instruments. |
| Lead and ensemble | The `rms` and `awb` voices in CMU Flite 2.2 generated English phrases. The package includes synthesized phrases and timing data. WORLD reshapes pitch, timing and vocal resonance, then layers multiple parts to form a robot chorus. No singer was asked to perform or selected for imitation. No voice model, source corpus or Flite binary is bundled. |
| Voice permissions | [Flite's license](https://github.com/festvox/flite/blob/master/COPYING) permits commercial use subject to its conditions. See [the installed distribution's notices](Flite-NOTICES.txt) and [CMU's description of the ARCTIC speech resources](https://www.cs.cmu.edu/~awb/papers/ssw5/arctic.pdf). The scripts process Flite's output without modifying its engine. Keep these records with the source. Never imply endorsement by the speakers or developers. |
| Animation and typography | The characters, vehicle and settings are drawn with original AI-assisted animation code. Montserrat Bold is credited to The Montserrat.Git Project Authors. Keep the supplied `OFL.txt` with copies of the font under the [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/). |

## Local production choices

The selected workflow runs locally after setup, with no paid API or recurring subscription. Alternatives below were evaluated for fit and were not used to produce this release.

| Stage | Selected approach | Alternative and trade-off |
|---|---|---|
| Composition and instrument generation | [NumPy](https://numpy.org/) and [SciPy](https://scipy.org/) synthesize sounds from the project score with repeatable timing. | [FluidSynth](https://www.fluidsynth.org/) can play MIDI with sampled instruments. Check the SoundFont's own terms before using one. |
| MIDI | [Mido](https://mido.readthedocs.io/en/stable/) writes the melody, harmony, syllables and markers directly from the beat grid. | [MuseScore Studio](https://musescore.org/en/handbook/4/file-export) supports manual notation and MIDI export. Keep the Python score synchronized with manual edits. |
| Singing | [Flite](https://github.com/festvox/flite) with [WORLD](https://github.com/mmorise/World) via [pyworld-prebuilt](https://pypi.org/project/pyworld-prebuilt/) gives precise timing and a deliberately synthetic voice. Cached phrases allow offline rerendering of this lyric. | [OpenUtau](https://openutau.com/Install/) offers dedicated singing controls. A separate English voicebank would need review for commercial audio, credit, character use and redistribution. |
| Mixing and mastering | Scripted signal processing and [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) keep export timing repeatable. | [Audacity](https://manual.audacityteam.org/man/loudness_normalization.html) is useful for manual edits and loudness adjustments. Retain leading silence when exchanging stems. |
| Picture, delivery and inspection | [Skia for Python](https://github.com/skia-python/skia-python) renders animation. FFmpeg handles [MP3, H.264 and AAC encoding](https://ffmpeg.org/ffmpeg-codecs.html), and [ffprobe](https://ffmpeg.org/ffprobe.html) inspects streams. | [Shotcut](https://www.shotcut.org/) provides a timeline for recutting an episode. Verify the music hits after changing frame rate or duration. |

Software dependencies are installed separately. Before distributing an installer, review the exact components and licenses in that build. In particular, [FFmpeg licensing](https://ffmpeg.org/legal.html) depends on enabled libraries, including libx264. This package confers no additional license to third-party names, voicebanks or software.

## Supplied lyric

Signals are calling, lights aglow,  
Into the cluster, off we go!  
Pods may wobble, systems sway,  
We find the answer, save the day!

Code, clouds, agents on the ride,  
Come explore the future from inside!

**Kubernetes Adventures!**
