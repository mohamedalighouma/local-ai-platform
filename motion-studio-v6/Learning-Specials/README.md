# The Queue Beneath the Waves

**The Kubernetes Adventures — Journey into the AI Cluster**  
Created by Mohamed Ali Ghouma · English · 30 minutes  
Module 03 of 15, adapted from the Agentic DevOps Visual Handbook, pages 7–8.

## Watch with the crew

Extract the entire folder and open **player.html** in a recent Chrome or Edge browser. The four playback files are player.html, episode.js, mix.m4a and opening.mp4. Keep them together. No model, server, login or software installation is needed for playback.

- Click Play. The 25-second Signal Flight opening is inside the 30-minute edit. Press C for English captions, Space to pause and F for full screen.
- Turn on **Pause for questions** for a scored adventure. Each decision stops playback until you answer or skip it. The MP4 uses short built-in thinking breaks and plays straight through.
- Jump to 11:35 and predict the average. Then scroll down to **Practice lab**. Replace the first time with a much larger value. What moved more, the mean or the median?
- At 15:15 give a chair to the next letter as soon as one is free. At 18:55 try to pick the winner twice, once for a single customer and once for the whole queue.
- At 22:35 find the break-even point with the slider. Would that price change your decision if the letters had to stay private?

The story uses invented test results and prices. It illustrates how to compare services under the same conditions. No production cluster, tool, real letter or live routing action is involved. The six-page PDF includes the season plan, an exercise sheet and worked answers. Transcript.md and Module-03.en.srt are timed to this edit. The remaining 14 half-hour stories are plans.

## Compare the adventure with the real PC

Open Ollama-Windows-Lab.pdf after watching. A genuine local Ollama trial hit the 16-token limit ten times. A second trial restricted the output to two allowed JSON strings and passed ten times. Look at lab/results.csv. Would a machine that always guessed the same label also pass? Test results for one repeated prompt cannot settle the question. No live vLLM trial was performed.

## Practice without running a model

Open the player’s Practice lab, or run the commands below from this folder with Python 3.9 or later.

~~~text
cd lab
python benchmark.py
python -B -m unittest -v
~~~

The default replay never opens a network connection. See lab/README.md for the optional, separately selected localhost trials. The example uses a single prompt ten times. That measures repeatability on one input. It cannot establish quality on unfamiliar inputs. For a useful extension, write a fictional label whose deadline has already passed and explain why it needs human review.

## Rebuild the edit

Playback needs none of these authoring steps. Work in a fresh extracted copy. Use Node.js 20+ with npm, Python 3.9+, FFmpeg and ffprobe on PATH, with H.264, AAC, mov_text and the FFmpeg analysis filters available. Keep a few GB free. The first npm install needs access to a package registry or a local cache.

~~~text
npm ci
node film.cjs sample
node film.cjs full
python finish.py
~~~

The first render is a ten-second silent preview. The full render produces one silent 1,775-second body in frames/film.mp4. The Python step joins the intro, body, supplied audio, chapter markers and English subtitles. It checks duration, stream properties and subtitle round-trip, then decodes the result and writes frames/verify.log. Review video and sound before publishing. The full render refuses to overwrite an existing body and the final pass refuses to overwrite an existing export.

- m1.txt and m2.txt hold the episode script. compile.py checks the cast, 24 lines and one decision per chapter. The art direction and diagrams in action.cjs are specific to these lines.
- cast.cjs, props.cjs, sets.cjs and ocean.cjs draw the reusable characters, vessel, underwater city and sorting hall. The same director draws the player and the MP4.
- speech contains the supplied performances and speech boundaries. The included frames/1.json through frames/8.json already contain timing and mouth movement. To regenerate from the supplied speech, work in a new copy with an empty frames directory. Run node timeline.cjs, node text.cjs, node bundle.cjs and node mix.cjs in that order. This replaces generated files within that copy.
- Voice changes require fresh synthesis. The optional speak.cjs and speech.py are specific to the creator’s Windows setup with pre-existing pinned Docker and Piper models. Model binaries are excluded. Sol uses Norman, Rin uses Kristin, Luma uses John, and Pip uses LJSpeech. The audio design combines the project's Signal Flight opening, the Cluster City score and effects, and two original underwater cues made with OpenAI Sound. Playback and rerendering use the included assets.

## Review notes

This is limited 2D character animation. The 24 fps opening leads into a 12 fps story. The interactive canvas can redraw at the display rate. Speech energy and frequency balance drive mouth poses. They approximate articulation. Precise consonant timing would require aligned phonemes and more mouth shapes. The four voices are synthetic. Some conversations reuse staging, and the camera returns to the same sorting hall during the investigation. A future performance pass could add more hand animation, alternate physical reactions, and actor-recorded voice takes.

The main viewer has eight chapters and two calculators. The standard MP4 has nine chapter markers including the opening. The subtitles include character names. An audio description track is not included. The optional lab and the animation never need a Kubernetes connection.
