# V5.0 audit and V6.0 decisions

## What was inspected

On the original workstation, V5.0 lives in the AI-Agents-365 folder. Inspection sampled START-HERE.md, studio.cjs, voice.py and render.py and indexed functions in align.py, motion.py, quality.py, picture.py and complete.py. This was a targeted source audit. No V5 export or unrelated job was edited. V5 was not rerun.

| V5 observation | V6 decision |
| --- | --- |
| The documented episode has a shared instructional picture, English and French audio and a lesson player. | Keep one English story with visual action, no lesson pauses or quiz. |
| studio.cjs divides production into speech, mix, draw, finish and test. It checks memory, free storage, known render jobs and pinned dependencies. | Keep serial stages, resource checks and a directory-level lock. Use a unique container name for the optional speech worker. |
| voice.py pins model digests, changes pronunciation only for speech and limits ONNX execution. | Reuse the installed runtime and local English models, extend to four roles and match dialogue to individual time windows. |
| align.py contains cue timing, audio shaping and foley helpers. | Replace lecture spacing with a scene-timed mix and per-frame mouth estimates. |
| picture.py and motion.py center on diagrams, a mascot and packet motion. | New jointed rigs, five layered settings, original vehicles and an independent camera. |
| render.py checks assets and chapter checkpoints at 24 fps. complete.py and quality.py inspect streams, captions and timing. | Retain 24 fps and independent final checks. Stream one five-minute pass. V6 has no chapter-level render resume yet. |

## Hardware and isolation

At inspection, the i5-12500H reported 16 logical processors, about 31.7 GiB of visible RAM with about 5.6 GiB free, and about 152 GiB free on the system drive. Windows listed Intel Iris Xe and an NVIDIA GTX 1650. Available memory fluctuates. The Windows Python command resolved to the WindowsApps alias. Node 24.24.0, FFmpeg, ffprobe and the existing Docker image were available. The local canvas package was installed only in the new V6 tree.

The chosen pipeline uses a single drawing process and two x264 threads. No GPU runtime, driver change, system-wide package install or Kubernetes context is needed. The V5-compatible runtime is used solely for speech. No mount gives it access to a kubeconfig or Docker socket. Existing LinkedIn containers, the lab, the publication process and the Ollama service were left alone. There is no recurring service required to replay or rerender the supplied assets.

Blender did not appear on the Windows PATH. Neither a Blender render nor a GPU benchmark was performed there. The low free memory at inspection and the tested 2D path favored a local canvas renderer. Ollama was left available to its existing workload. Script compilation and the executable fixture use standard Python. The hosted score and sound effects were generated once and are cached. New sounds would require a separate recording or generation process.

## Incident evidence

This is a fictional example. No live logs were retrieved. The alert represents an increase over five minutes in the application container’s restart counter, e.g. kube_pod_container_status_restarts_total provided by kube-state-metrics, scoped to the harbor workload. The exact counter depends on the selected series. The projected trace is illustrative. A BackOff event and CrashLoopBackOff waiting reason describe behavior. The previous terminated instance of the same container in the same Pod supplies the useful log, when retained. In this application the parser rejects the literal string 808O and exits 1. The accepted value is the string 8080. Changing a Deployment environment entry in the Pod template triggers a rollout.

The investigator can see selected redacted events and container logs for the case. A separate service can supply reviewed revision history. The story assumes a human-reviewed merge and an authorized auto-sync controller. Neither human approval nor a GitOps tool is imposed by Kubernetes itself. A replacement Pod starting at zero restarts is insufficient evidence of recovery. The crew also observes successful service responses and a stable interval. The local Python fixture exercises the parser, simulated health response and decision rules. It does not run a real container, HTTP server or cluster.

## Primary references

- [Kubernetes Pod lifecycle and restart backoff](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/)
- [Previous instance logs](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/)
- [Deployment rollout trigger](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)
- [Pod metric names](https://github.com/kubernetes/kube-state-metrics/blob/main/docs/metrics/workload/pod-metrics.md)
- [Argo CD automated sync](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/)

## Asset provenance

The characters, sets, vehicle and prop geometry are original project drawings. The instrumental suite and sound effects were generated for the pilot with OpenAI Sound. See MUSIC.md for cue boundaries. The production uses locally synthesized Piper voices. The respective model cards describe their training datasets as public domain. The files below document the inputs. No model weights, runtime binaries or third-party fonts are distributed in the source archive.

- [Norman](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/norman/medium/MODEL_CARD)
- [John](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/john/medium/MODEL_CARD)
- [Kristin](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/kristin/medium/MODEL_CARD)
- [LJSpeech](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD)

The PDF embeds font subsets for typography. The project does not redistribute FFmpeg, Docker, Piper or Node. Keep applicable upstream notices with any future distribution of those dependencies.
