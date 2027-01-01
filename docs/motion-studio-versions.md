# Motion Studio architecture by version

[Platform overview](../README.md) · [Production diagram](architecture.svg)

The Windows production tree contains eight named builds. This repository includes the V6 source snapshot. Earlier filenames below identify modules inspected on the workstation. The diagrams explain responsibilities and artifact flow. They do not imply that every module is a running service.

## V3 · The Blue Checkout / Le bouton bleu

One 30-minute English and French film combines a checkout incident with a local workshop. The engineering problem is keeping narration, screen movement and playback synchronized over a long timeline.

**Architecture.** Voice preparation and alignment (voice.py, align.py) establish timing for the visual layer (atoms.py, motion.py, animate.py). Rendering and sound preparation produce the film. The viewer and companion material give the learner a separate way to revisit the incident. When a sentence changes length, check the alignment and the corresponding scene before rebuilding the master.

## V4 · One Wrong Port

A 3 minute 30 second bilingual pilot tests a shorter feedback loop. Viewers can switch narration while the English diagram stays at the same point in the incident.

**Architecture.** planner.py and evidence.py separate the lesson plan and diagnostic evidence from drawing. motifs.py supplies reusable visual elements. export_tracks.py and make_player.py cover delivery. The browser verifies the selected bilingual file and uses temporary playback copies in memory. A language switch must preserve the playhead. Test the switch mid-sentence and compare the caption with the visible port.

## V4.3 · Ten field tests

Episodes 01 through 10 turn the pilot into a repeatable production workflow for bilingual 30-minute lessons. The unit of work is now an episode project.

~~~mermaid
flowchart TD
  A[Episode project] --> B[Batch job]
  B --> C[Timed scenes and narration]
  C --> D[Bilingual master]
  D --> E[Track audit]
  E --> F[Player with chapters and quizzes]
  B --> G[Per-job logs]
~~~

**Architecture.** project.py represents the project, batch.py coordinates jobs and audit_tracks.py checks delivery tracks. Separate project, job, log and export directories let an operator trace one faulty film. Playback position belongs to the current film. Switching languages preserves position, while selecting another film resets the quiz score.

## V4.5.1 · Episode 01 visual redesign

This edition changes how the viewer reads the evidence. A route shows where a request travels. A prediction screen asks the viewer to anticipate the result. Replay and receipt views let them check the prediction.

**Architecture.** premium.py adds a presentation layer with route, board, predict, replay and receipt drawing functions. The project, batch, render and track-audit modules remain present. Compare the same incident frame across editions to isolate layout changes from changes in narration or content.

## V4.6 · Gateway and interactive checkpoints

This revision of Episode 01 follows an individual packet through a gateway. The viewer can connect an arrow on screen to a particular destination port.

**Architecture.** intro46.py handles the opening, stage46.py the scene, gateway46.py the packet, node and port graphics, and quiz46.py the checkpoints. The player is a separate delivery surface. Verify that a checkpoint appears after the relevant route becomes visible and before the answer is revealed.

## V4.7 · Cluster and terminal views

This Episode 01 revision connects a spatial view of the cluster with evidence from a terminal. The learner can compare where a packet appears to go with what the command output actually says.

**Architecture.** cluster47.py draws racks, computers, Pods, links and flow. Its focus functions direct attention to the relevant object. terminal47.py supplies the terminal view. Both representations must agree on the object name and port. The cluster is an illustration of the incident.

## V5.0 · On-Call Lab

Episode 011, *Stop a Release Before the First Failed Request*, has English and French material, including a dedicated French edition. The production tree also contains Episode 013 and Studio Interviews. The separate channel programme groups mini lessons into M0001–M0050 and M0051–M0200. Count language and aspect-ratio variants separately from unique lessons.

**Architecture.** run.py divides work into prepare, draw and finish. topology.py represents system relationships, evidence.py and snippets.py provide diagnostic material, and picture.py and motion.py turn that material into frames. voice.py handles narration. Review each final export independently. Episode 013 illustrates why a filename alone cannot establish spoken language or duration.

**Acceptance test.** Measure runtime, inspect stream metadata and listen to speech near the beginning, middle and end. Compare captions with the audio. Record discrepancies per edition. A French track in a bilingual master and a standalone French export are distinct deliverables.

## V6.0 · The Kubernetes Adventures and season production

In *The CrashLoopBackOff Mystery*, the application cannot parse a port. The investigation separates the application error from the restart delay observed by the operator. Season material also includes local-model lessons. English and Arabic season directories were observed. A French V6 season remains unverified.

~~~mermaid
flowchart TD
  A[Incident and screenplay] --> B[Dialogue]
  B --> C[Pronunciation and voice]
  B --> D[Scene preparation]
  C --> E[Timed episode assembly]
  D --> E
  E --> F[Episode review and report]
  F --> G[Release files]
  G --> H[Separate publishing workflow]
~~~

**Architecture.** [storyroom.py](../motion-studio-v6/storyroom.py) exposes screenplay and ledger functions. [incident.py](../motion-studio-v6/incident.py) contains incident logic. [voice.py](../motion-studio-v6/voice.py) reads the story and prepares pronunciation. Audio and dialogue are separate working assets. Sequential production limits contention on one Windows machine. A publishing retry should reuse the reviewed release file.

## Where local AI fits

The adjacent Kubernetes Motion 2027 pipeline has records of local Ollama review with Qwen3 8B. That evidence establishes a review step for technical posts. It does not establish that Ollama generated every Motion Studio script, voice or video. The offline Compose planner, Windows renderer and network publisher have different operating requirements. Running the planner alone cannot validate a film.

## Documentation contract for future releases

For every new version, add a section here and link it from the release notes. State the problem, change from the prior build, input files, module responsibilities, execution order, persistent state, outputs, recovery procedure and one concrete acceptance test. Identify the source location. List verified speech, caption and interface languages separately. Mark untested claims explicitly.
