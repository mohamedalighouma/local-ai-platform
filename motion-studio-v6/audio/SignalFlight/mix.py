"""Linked stereo processing and sample-additive, dithered 24-bit stems."""

import json
import re
import subprocess
import wave

import numpy as np
from band import ease, echo, filt, room, score
from choir import choir_track
from scipy import ndimage
from score import AUTHOR, CUES, LINES, SR, TEXT, TITLE, B, N, T, midi


def run(*a, **kwargs):
    return subprocess.run([str(x) for x in a], check=True, **kwargs)


def meter(x):
    r = run(
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-loglevel",
        "info",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-f",
        "f32le",
        "-ar",
        SR,
        "-ac",
        2,
        "-i",
        "pipe:0",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
        input=x.astype("<f4").tobytes(),
        stderr=subprocess.PIPE,
    )
    log = r.stderr.decode("utf-8", "replace").split("Summary:")[-1]
    return (
        float(re.search(r"I:\s+(-?[\d.]+) LUFS", log)[1]),
        float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", log)[1]),
    )


def write24(path, ints):
    assert np.abs(ints).max() < 2**23
    data = ints.astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(3)
        f.setframerate(SR)
        f.writeframes(data)


def master(parts):
    x = sum(parts)
    t = np.arange(N) / SR
    fade = ease(t, 0, 0.002) * ease(t, T - 0.019, T - 0.34) ** 1.45
    rms = np.sqrt(
        np.maximum(0, ndimage.uniform_filter1d(np.mean(x * x, axis=1), int(0.15 * SR)))
    )
    # Gentle 1.5:1 glue followed by a stereo lookahead gain envelope.
    gain = (0.23 / np.maximum(0.23, rms)) ** 0.33
    gain = ndimage.uniform_filter1d(gain, int(0.060 * SR)) * fade
    loud, _ = meter(x * gain[:, None])
    gain *= 10 ** ((-14.0 - loud) / 20)
    peak = ndimage.maximum_filter1d(np.max(abs(x), axis=1) * gain, int(0.026 * SR))
    gain *= ndimage.uniform_filter1d(0.795 / np.maximum(0.795, peak), int(0.016 * SR))
    loud, tp = meter(x * gain[:, None])
    gain *= 10 ** (min(-14 - loud, -1.7 - tp) / 20)
    assert np.max([np.max(abs(s) * gain[:, None]) for s in parts]) < 0.997
    return [s * gain[:, None] for s in parts]


def render_audio(dest, cache=None):
    if cache is not None and (cache / "live.npz").exists():
        with np.load(cache / "live.npz") as data:
            bed, lead, vox = [data[k] for k in ("bed", "lead", "vox")]
    else:
        print("Rendering instruments", flush=True)
        bed, lead = score()
        print("Rendering voices", flush=True)
        vox = choir_track()
        if cache is not None:
            np.savez(cache / "live.npz", bed=bed, lead=lead, vox=vox)
    # Keep the low end centered. Bell and transient detail stay clear above the voice.
    bed = filt(bed, 32, "high")
    bed += 0.16 * filt(bed, 5100, "high")
    vox = filt(vox, 116, "high")
    vox += 0.31 * filt(vox, [2300, 6400], "band")
    vox = np.tanh(vox * 2.35) * 0.91
    vox = echo(vox + 0.22 * room(vox, 1.12), beats=0.75, amt=0.104)
    tt = np.arange(N) / SR
    # Keep the first call intimate. Lift into the two group responses and the final chord.
    vox *= np.interp(
        tt / B,
        [0, 7, 8, 15.5, 16, 19, 30, 31, 37, 43, 44, 49, 52],
        [0.88, 0.92, 1, 1, 1.07, 1, 1, 1.025, 1.05, 1, 1.065, 1.08, 1.03],
    )[:, None]
    print("Balancing masters", flush=True)
    backing, voices = master([bed + 0.145 * lead, vox])
    (instrument,) = master([bed + lead])
    rng = np.random.default_rng(1282)

    def quant(x):
        return np.rint(x * 2**23 + rng.random(x.shape) - rng.random(x.shape)).astype(
            "int32"
        )

    inst, voxq, back = map(quant, (instrument, voices, backing))
    for label, q in [
        ("Theme", voxq + back),
        ("Instrumental", inst),
        ("Vocals", voxq),
        ("Backing", back),
    ]:
        fn = dest / ("Signal-Flight-" + label + ".wav")
        write24(fn, q)
        if label != "Backing":
            run(
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-n",
                "-i",
                fn,
                "-c:a",
                "libmp3lame",
                "-b:a",
                "320k",
                "-threads",
                "1",
                "-id3v2_version",
                "3",
                "-metadata",
                "title=Signal Flight (" + label + ")",
                "-metadata",
                "album=" + TITLE,
                "-metadata",
                "artist=" + AUTHOR,
                fn.with_suffix(".mp3"),
            )
    midi(dest / "Signal-Flight.mid")

    def stamp(t):
        ms = round(t * 1000)
        return f"00:00:{ms // 1000:02d},{ms % 1000:03d}"

    cues = []
    for i, (_, beats, *_) in enumerate(LINES):
        a, b = beats[0] * B - 0.087, beats[-1] * B + 0.036
        if i + 1 < len(LINES):
            b = min(b, LINES[i + 1][1][0] * B - 0.126)
        cues.append(f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{TEXT[i]}\n")
    (dest / "Signal-Flight.en.srt").write_text(
        "\n".join(cues), encoding="utf-8", newline="\n"
    )
    (dest / "cues.json").write_text(
        json.dumps(
            [
                {
                    "cue": label,
                    "beat": b,
                    "seconds": round(b * B, 3),
                    "sample": round(b * B * SR),
                    "first_frame_at_or_after": int(np.ceil(b * B * 24)),
                }
                for b, label in CUES
            ],
            indent=2,
        ),
        encoding="utf-8",
    )


def mux(dest, video):
    run(
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-i",
        video,
        "-i",
        dest / "Signal-Flight-Theme.wav",
        "-i",
        dest / "Signal-Flight.en.srt",
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-map",
        "2:s:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        48000,
        "-c:s",
        "mov_text",
        "-metadata:s:s:0",
        "language=eng",
        "-metadata:s:a:0",
        "language=eng",
        "-disposition:s:0",
        "0",
        "-metadata",
        "title=" + TITLE,
        "-metadata",
        "artist=" + AUTHOR,
        "-movflags",
        "+faststart",
        dest / "Signal-Flight-Opening.mp4",
    )
