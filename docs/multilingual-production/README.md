# Multilingual production audit

[Selected files and SHA-256](media.csv) · [All MP4 groups](scope.csv) · [SRT timing index](captions.csv)

## How to count the work

The audit read MP4 container metadata through PyAV on Windows. The ten named projects and related production folders yielded 2,876 MP4 files, including campaign backups, previews, interrupted work and chapter fragments. The selected-file table hashes 859 of those files and ten additional Downloads candidates. Its 869 rows contain 864 distinct byte sequences. The same_bytes_as field links exact duplicates. A different digest can mean different metadata alone.

The prior_hash column compares 800 batch receipts, 13 V4 series seals and 29 V6 QA manifests. All 842 matched. “new” denotes files outside those three automated comparisons. The French 011 digest also matches verified-fr.json and the English 03 digest matches the [special report](../../motion-studio-v6/Learning-Specials/QA.md). No fresh full decode, editorial assessment or voice identification was performed.

~~~mermaid
flowchart LR
  A[Reviewed script] --> B[English Piper]
  A --> C[French Piper]
  B --> D[Measure and align]
  C --> D
  D --> E[Common picture and two selectable tracks]
  E --> F[French picture and French default]
  A --> G[Arabic dialogue and Supertonic]
  G --> H[Arabic season master and Arabic captions]
~~~

## Edition decisions

| Family | What qualifies | What is excluded |
|---|---|---|
| Blue Checkout | V3 output with English and French AAC plus two mov_text tracks | English upload derivative and different download with matching title |
| One Wrong Port | V4 master, 210 seconds, two audio and two subtitle tracks | Preview pages and temporary work |
| Ten field tests | V4.3 exports 01–10, five hours | jobs copies, fragments and the identical downloaded 10 |
| Checkout revisions | V4.5.1, 4.6 and 4.7 each have an 1,800-second bilingual export | Revisions do not increase the count of distinct lessons. Downloaded V4.5 has separate bytes |
| On-Call Lab 011 | EN-first and FR-first editions, 30 minutes each | Premiere copies match their release and French output. Working picture matches EN-first |
| On-Call Lab 013 | Original, credited and packaged files have different hashes. Group by episode and language | Six files do not establish six lessons |
| Channel Programme | 0001–0050 Output plus 0051–0200 Credited Output | 469 older outputs, 57 previous-layout files and six previews |
| Adventures | 14 English season files plus the English 03 special and 15 Arabic files | Silent film fragments, pilot, revised pilot and openings |

## French production

The bilingual lesson data and language-specific speech functions provide the text, pronunciation and timing. There is no verified automated machine translation stage. V3–4.7 combine two spoken versions with switchable subtitles. V5 [French production](../../versions/v5.0/Edition-FR/edition.py) renders translated screen content from screen-fr.json and remaps the existing audio and subtitle streams to fra then eng. Its archived player test covers switching, guided pauses, chapters, transcript and lab. The comparison reel ran 92.96 seconds.

The two canonical mini batches contain 200 topics × 2 languages × 2 layouts. Each file is 300 seconds. That is **800 exports**, including **400 with French audio**. The language editions total 33 h 20 min before counting layout copies. The 400 sidecar SRTs cover one English and one French track per topic. Every parsed cue fell within the five-minute interval. These MP4s have no embedded subtitle stream. The original reports distinguish audio decoding from full video decoding.

## V6 season

Fifteen English and fifteen Arabic releases each run 1,800 seconds with matching audio and embedded caption language tags. English module 03 was located separately in Downloads. The 29 other QA manifests report pass and fullDecode. The Arabic adaptation uses authored dialogue, retained English technical vocabulary and an English opening with Arabic captions. No French V6 season was established.

In the CSV, v, a, s and d identify video, audio, subtitle and data streams. und means unspecified. An English chapter data stream cannot establish English narration. Always evaluate the audio stream separately.
