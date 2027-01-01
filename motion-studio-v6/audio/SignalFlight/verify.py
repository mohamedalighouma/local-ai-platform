"""Decode the actual masters and verify file properties, score, stem sum and A/V alignment."""

import hashlib
import json
import subprocess
from pathlib import Path

import mido
import numpy as np
from mix import meter, run
from scipy.io import wavfile
from score import BPM, CUES, SR, TEXT, B, N, T, melody


def demand(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def metadata(file):
    return json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            file,
            stdout=subprocess.PIPE,
        ).stdout
    )


def decode(f):
    packet = run(
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "1",
        "-i",
        f,
        "-map",
        "0:a:0",
        "-ar",
        SR,
        "-ac",
        2,
        "-f",
        "f32le",
        "-",
        stdout=subprocess.PIPE,
    )
    return np.frombuffer(packet.stdout, dtype="<f4").reshape(-1, 2).astype(float)


def match(test, reference):
    y = reference.reshape(-1)[::2].astype(float)
    x = test[:N, 0].astype(float)
    return round(float(np.dot(x, y) / np.sqrt(np.dot(y, y) * np.dot(x, x))), 6)


def check(folder, with_video=True):
    print("Decoding exports and checking synchronization", flush=True)
    stats = {
        "duration_s": T,
        "sample_rate": SR,
        "bpm": BPM,
        "codec_metrics": {},
        "checks": {},
    }
    audio = stats["codec_metrics"]
    tests = stats["checks"]
    files = {}
    for suffix in ("Theme", "Instrumental", "Vocals", "Backing"):
        f = folder / ("Signal-Flight-" + suffix + ".wav")
        rate, pcm = wavfile.read(f)
        demand(
            pcm.shape == (N, 2) and rate == SR and pcm.dtype == np.int32,
            "Unexpected PCM " + str(f),
        )
        demand(metadata(f)["streams"][0]["bits_per_sample"] == 24, "WAV bit depth")
        files[suffix] = pcm.astype(np.int64) >> 8
        wave = pcm / 2147483648
        l, tp = meter(wave)
        demand(-33 < l < -10 and tp < -0.45, "WAV levels " + str((f, l, tp)))
        if suffix in ["Theme", "Instrumental"]:
            demand(abs(l + 14) < 0.85, "Master loudness off target")
        demand(np.max(abs(wave[-200:])) < 0.001, "Tail cut")
        audio[f.name] = {
            "LUFS_I": l,
            "dBTP": tp,
            "samples_per_channel": N,
            "channels": 2,
            "bits": 24,
        }
        if suffix == "Backing":
            continue
        mp = f.with_suffix(".mp3")
        st = metadata(mp)["streams"][0]
        demand(
            st["codec_name"] == "mp3"
            and st["channels"] == 2
            and int(st["sample_rate"]) == SR
            and int(st["bit_rate"]) >= 319000,
            "MP3 settings",
        )
        x = decode(mp)
        demand(x.shape == (N, 2), f"MP3 decoded length {len(x)}")
        corr = match(x, wave)
        l, tp = meter(x)
        demand(corr > 0.975 and tp < 0, "MP3 master mismatch or clipping")
        audio[mp.name] = {
            "LUFS_I": l,
            "dBTP": tp,
            "correlation_to_wav": corr,
            "decoded_samples_per_channel": len(x),
            "bit_rate": int(st["bit_rate"]),
        }
    residual = files["Theme"] - (files["Backing"] + files["Vocals"])
    tests["stem_sum_max_error_24bit"] = int(np.max(np.abs(residual)))
    demand(tests["stem_sum_max_error_24bit"] == 0, "Non-additive stems")
    mf = mido.MidiFile(str(folder / "Signal-Flight.mid"))
    demand(abs(mf.length - T) < 0.002, "MIDI duration")
    lead = [e.note for e in mf.tracks[1] if e.type == "note_on"]
    demand(lead == [e[5] for e in melody()], "Lead MIDI notes")
    tests["midi_lead_notes"] = len(lead)
    elapsed = 0
    markers = []
    for msg in mf:
        elapsed += msg.time
        if msg.type == "marker":
            markers.append((round(elapsed, 4), msg.text))
    demand(markers == [(round(b * B, 4), n) for b, n in CUES], "MIDI markers")
    tests["midi_cues"] = markers
    lyrics = (
        (folder / "Signal-Flight.en.srt")
        .read_text(encoding="utf-8")
        .strip()
        .split("\n\n")
    )
    demand(
        len(lyrics) == len(TEXT) and [line.splitlines()[-1] for line in lyrics] == TEXT,
        "SRT lyric boundaries",
    )
    if with_video:
        video = folder / "Signal-Flight-Opening.mp4"
        info = metadata(video)
        streams = {s["codec_type"]: s for s in info["streams"]}
        v = streams["video"]
        a = streams["audio"]
        s = streams["subtitle"]
        demand(
            (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"])
            == ("h264", 1920, 1080, "24/1", "yuv420p"),
            "Video format",
        )
        demand(
            a["codec_name"] == "aac"
            and int(a["sample_rate"]) == SR
            and a["channels"] == 2,
            "AAC settings",
        )
        demand(
            all(
                abs(float(st["duration"]) - T) < 0.002
                and abs(float(st["start_time"])) < 0.002
                for st in (a, v)
            ),
            "A/V timing",
        )
        demand(
            s["codec_name"] == "mov_text" and s["tags"]["language"] == "eng",
            "Missing subtitles",
        )
        subs = run(
            "ffmpeg",
            "-v",
            "error",
            "-i",
            video,
            "-map",
            "0:s:0",
            "-f",
            "srt",
            "-",
            stdout=subprocess.PIPE,
        ).stdout.decode("utf-8")
        demand(all(t in subs for t in TEXT), "Lyric captions")
        data = run(
            "ffmpeg",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "2",
            "-filter_threads",
            "1",
            "-i",
            video,
            "-map",
            "0:v:0",
            "-vf",
            "scale=96:54",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
            stdout=subprocess.PIPE,
        ).stdout
        frames = np.frombuffer(data, dtype=np.uint8).reshape((-1, 54, 96))
        demand(len(frames) == 600 and int(v["nb_frames"]) == 600, "Video length")
        unique = [
            len({row.tobytes() for row in frames[i : i + 24]})
            for i in range(0, 600, 24)
        ]
        demand(min(unique) > 10, "Possible frozen second")
        tests["min_distinct_frames_in_a_second"] = min(unique)
        x = decode(video)
        corr = match(x, files["Theme"])
        al, ap = meter(x)
        demand(N <= len(x) < N + 1024 and corr > 0.975 and ap < 0, "AAC sync or peak")
        stats["video"] = {
            "codec": "H.264 / AAC",
            "resolution": "1920x1080",
            "framerate": 24,
            "frames": len(frames),
            "subtitle_lines": len(TEXT),
            "audio_start": float(a["start_time"]),
            "video_start": float(v["start_time"]),
            "correlation_at_zero_lag": corr,
            "LUFS_I": al,
            "dBTP": ap,
        }
    stats["sha256"] = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in sorted(folder.iterdir())
        if f.is_file() and f.suffix in (".wav", ".mp3", ".mp4", ".mid", ".srt")
    }
    stats["status"] = "PASS"
    return stats


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1])
    print(
        json.dumps(
            check(root, (root / "Signal-Flight-Opening.mp4").is_file()), indent=2
        )
    )
