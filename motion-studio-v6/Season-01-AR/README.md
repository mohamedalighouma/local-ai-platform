# The Kubernetes Adventures — Journey into the AI Cluster
## النسخة العربية · الموسم الأول

من إبداع Mohamed Ali Ghouma. حوار بالفصحى المعاصرة ومصطلحات تقنية بالإنجليزية. يؤدي الشخصيات أربعة أصوات اصطناعية. شارة البداية بالإنجليزية مع نص عربي.

افتح **Watch.html**. تظهر روابط الحلقة بعد نجاح الفحص. اختر **شاهد وأجب** لتجربة الأسئلة الثمانية والتدريب الإضافي. زر CC يعرض النص، ويمكنك تعطيل التوقف عند الأسئلة. يحتوي ملف MP4 على فترات قصيرة للتفكير وعلى مسار نص عربي قابل للاختيار.

## Windows production notes

The files in this folder are the language edition for the owner's existing Motion Studio V6.0 installation. An idle controller watches the English queue locally. It checks all 14 English delivery records and file hashes after completion, plus the previously verified interactive English Module 03 under Learning-Specials. Arabic production runs once in order from 01 through 15. It halts at a failed check. No French job is scheduled.

The first run downloads about 400 MB of pinned [Supertonic 3](https://huggingface.co/Supertone/supertonic-3/tree/3cadd1ee6394adea1bd021217a0e650ede09a323) weights, speaker styles, metadata and its [OpenRAIL-M license](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE) from Hugging Face after the English gate passes. The original, unchanged model stays in this local folder. Each file has a pinned SHA-256 digest. The four stock voices are F3 for Pip, F2 for Rin, M1 for Sol and M4 for Luma. No cloning. Arabic audio uses the dialogue with English terminology and pronunciation hints for acronyms. The engines reuse the owner's English musical opening, score, sound effects, animation rigs, design and scene blocking, with new speech timing. The public-facing video and player identify the AI-generated voices. Retain the disclosure if sharing.

The worker uses the existing Docker speech environment with network disabled and a three-CPU limit, the existing Canvas dependency, FFmpeg and a temporary isolated browser profile. During active production a temporary AC-only activity notice allows the display to sleep while computation continues. It makes no permanent changes to power settings. There is no startup or scheduled task.

After a restart, open Docker Desktop and resume the existing English queue if needed. Run **Resume-Arabic.cmd** in this folder to restore the Arabic controller. A second launch checks for an active controller. To pause, create an empty file named STOP-AFTER-STAGE here. To resume after an intentional pause, remove the marker and use the same launcher. If a check fails, see queue.json and the named stage log before retrying. Never relabel provisional media as verified. Keep the two season folders and Learning-Specials in their original sibling locations.

An Arabic release requires a full 30-minute decode, 21,900 frames, 1920 × 1080 resolution, matched Arabic audio and subtitle tags, verified script data, embedded cue text and timing checks, eight scored questions and three practice decisions. The player runs offline. QA confirms technical output and intended voice inputs. It cannot certify every pronunciation or replace a human editorial review. The case studies are fictional. Nothing accesses a Kubernetes environment or publishes material.
