"""Offline Motion Studio 013 renderer. Input clocks are shared between the two editions."""
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import time
import wave

from iso_probe import probe

JOB = Path(__file__).resolve().parent
MIX = Path("mix")
OUT = Path("/out/013")
STUDIO = Path("/studio")
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror"]
LABELS = {"en": ("eng", "English"), "fr": ("fra", "Français")}
WIDTH, HEIGHT, FPS, HZ = 1920, 1080, 24, 12


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def receipt(path, data):
    tmp = path.with_suffix(".part.json")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def preflight(story, course, timing):
    require(len(story) == len(timing) == 75 and course["duration"] == 1800, "Lesson length")
    require([c[0] for c in course["chapters"]] == list(range(1, 76, 5)), "Chapter plan")
    require(timing == read(MIX / "timing.json"), "Timing changed")
    for i, t in enumerate(timing):
        a, b = t["begin"], t["end"]
        require(a == (timing[i-1]["end"] if i else 0) and b > a, f"Gap at scene {i+1}")
        require(t["scene"] == i + 1 and t["type"] == story[i]["kind"], "Scene ordering")
        require(round(b * HZ) == b * HZ, f"Off frame grid at scene {i+1}")
        if (i + 1) % 5 == 0:
            require(b == 24 * (i + 1), f"Chapter end at scene {i+1}")
    sound = read(MIX / "sound.json")
    require(sha(JOB / "lesson.json") == sound["story"], "Script changed after mixing")
    require(sha(JOB / "course.json") == sound["config"], "Course changed after mixing")
    for name in ("timing.json", "en.wav", "fr.wav", "en.srt", "fr.srt"):
        require(sha(MIX / name) == sound[name], "Mix checksum mismatch for " + name)
    for lang in LABELS:
        with wave.open(str(MIX / (lang + ".wav")), "rb") as f:
            require(f.getframerate() == 48000 and f.getnframes() == 48000 * 1800, "Audio clock")
    inputs = [JOB / name for name in ("encode.py", "produce.py", "verify.py", "iso_probe.py",
                                      "lesson.json", "course.json")] + [MIX / "sound.json"]
    for folder in (STUDIO, JOB):
        inputs += sorted((folder / "fonts").glob("*.ttf")) + sorted((folder / "art").glob("*.webp"))
    digest = hashlib.sha256(sp.check_output(["ffmpeg", "-version"]))
    for p in inputs:
        digest.update((p.name + "=" + sha(p)).encode())
    return digest.hexdigest()


def draw_chapter(Shot, lang, timing, chapter, directory, key):
    start = chapter * 5
    frames = round(FPS * (timing[start+4]["end"] - timing[start]["begin"]))
    clip = directory / f"{chapter+1:02d}.mp4"
    record = clip.with_suffix(".json")
    if clip.is_file() and record.is_file():
        saved = read(record)
        if saved == dict(build=key, lang=lang, chapter=chapter+1, frames=frames, sha256=sha(clip)):
            print("REUSE", lang, chapter+1, flush=True)
            return clip
    part = clip.with_suffix(".part.mp4")
    cmd = FF + [
        "-y", "-f", "rawvideo", "-s", f"{WIDTH}x{HEIGHT}", "-pix_fmt", "rgb24",
        "-r", str(HZ), "-i", "pipe:0", "-an", "-filter_threads", "1",
        "-vf", "scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p,fps=24",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-threads", "3", "-preset", "superfast", "-crf", "18",
        "-tune", "animation", "-bf", "0", "-refs", "1", "-g", "144",
        "-x264-params", "scenecut=0:weightp=0:rc-lookahead=0:mbtree=0",
        "-video_track_timescale", "12000", part,
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as process:
        try:
            for i in range(start, start + 5):
                shot = Shot(i, lang)
                count = round(HZ * (timing[i]["end"] - timing[i]["begin"]))
                for k in range(count):
                    image = shot.frame(k / HZ)
                    require(image.mode == "RGB" and image.size == (WIDTH, HEIGHT), f"Bad scene {i+1}")
                    process.stdin.write(image.tobytes())
                del shot
        finally:
            process.stdin.close()
        require(process.wait() == 0, "Chapter encode failed")
    stream = probe(part)["streams"][0]
    require(stream["nb_frames"] == frames and abs(stream["duration"] - frames/FPS) < .001,
            "Chapter frame count or duration")
    info = dict(build=key, lang=lang, chapter=chapter+1, frames=frames, sha256=sha(part))
    part.replace(clip)
    receipt(record, info)
    return clip


def verify_master(path, order, titles, starts, seconds):
    info = probe(path)
    tracks = info["streams"]
    require([s["codec_type"] for s in tracks] == ["video", "audio", "audio", "subtitle", "subtitle"],
            "Track inventory")
    video = tracks[0]
    require((video["width"], video["height"], video["nb_frames"]) == (WIDTH, HEIGHT, seconds*FPS),
            "Picture format")
    require(abs(info["format"]["duration"] - seconds) < .03, "Container duration")
    require(video["tags"]["language"] == LABELS[order[0]][0], "Picture language")
    languages = [LABELS[k][0] for k in order]
    for group in (tracks[1:3], tracks[3:5]):
        require([s["tags"]["language"] for s in group] == languages, "Track language order")
        require(group[0]["disposition"]["default"] == 1 and group[1]["disposition"]["default"] == 0,
                "Default track")
    for s in tracks[:3]:
        require(abs(s["duration"] - seconds) < .03 and abs(s["start_time"]) < .03, "Track clock")
    chapters = info["chapters"]
    require([c["tags"]["title"] for c in chapters] == titles, "Chapter titles")
    require([c["start_time"] for c in chapters] == starts, "Chapter times")
    captions = {}
    for i, lang in enumerate(order):
        expected = (MIX / f"{lang}.srt").read_text(encoding="utf-8").strip()
        extracted = sp.check_output(FF + ["-i", path, "-map", f"0:s:{i}", "-c:s", "srt",
                                         "-f", "srt", "-"], encoding="utf-8")
        require(expected and extracted.strip() == expected, f"Subtitle round trip {lang}")
        captions[lang] = expected.count(" --> ")
    print("DECODE", path, seconds*FPS, "frames + both audio tracks", flush=True)
    sp.run(FF + ["-threads", "3", "-i", path, "-map", "0:v:0", "-map", "0:a", "-threads", "2",
                 "-f", "null", "-"], check=True)
    return dict(seconds=seconds, frames=seconds * FPS, width=WIDTH, height=HEIGHT, fps=FPS,
                animation_hz=HZ, audio=languages, subtitles=languages, captions=captions,
                chapters=len(chapters), chapter_starts=starts, full_decode="pass")


def master(lang, course, timing, clips, directory, final, key):
    order = [lang, "fr" if lang == "en" else "en"]
    starts = [timing[c[0]-1]["begin"] for c in course["chapters"]]
    seconds = course["duration"]
    titles = [c[1 if lang == "en" else 2] for c in course["chapters"]]
    listing = directory / "cuts.ffconcat"
    marks = directory / "chapters.ffmeta"
    files = ["ffconcat version 1.0"]
    metadata = [";FFMETADATA1"]
    for clip, title, start, end in zip(clips, titles, starts, starts[1:] + [seconds]):
        files.extend(["file " + clip.name, f"duration {end-start:.6f}"])
        escaped = re.sub(r"([\\;=#])", r"\\\1", title.replace("\n", " "))
        metadata.extend(["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(start*1000)}",
                         f"END={round(end*1000)}", "title=" + escaped])
    listing.write_text("\n".join(files) + "\n", encoding="utf-8")
    marks.write_text("\n".join(metadata) + "\n", encoding="utf-8")
    part = final.with_suffix(".part.mp4")
    title = course["name"] if lang == "en" else "Du JSON valide, mais la mauvaise version"
    args = FF + ["-y", "-f", "concat", "-safe", "1", "-i", listing]
    for suffix in (".wav", ".srt"):
        for l in order:
            args += ["-i", MIX / (l + suffix)]
    args += ["-f", "ffmetadata", "-i", marks, "-map", "0:v:0", "-map", "1:a:0",
             "-map", "2:a:0", "-map", "3:s:0", "-map", "4:s:0", "-map_chapters", "5",
             "-metadata", "title=" + title + " | On-Call Lab 013",
             "-metadata", "artist=" + course["creator"], "-metadata:s:v:0", "language=" + LABELS[lang][0]]
    for kind in ("a", "s"):
        for i, l in enumerate(order):
            code, name = LABELS[l]
            tag = f"{kind}:{i}"
            args += ["-metadata:s:" + tag, "language=" + code, "-metadata:s:" + tag,
                     "handler_name=" + name, "-disposition:" + tag, "default" if i == 0 else "0"]
    args += ["-c:v", "copy", "-video_track_timescale", "12000", "-c:a", "aac",
             "-b:a", "160k", "-ac", "1", "-ar", "48000", "-threads", "2", "-c:s", "mov_text",
             "-movflags", "+faststart", part]
    print("MUX", lang, flush=True)
    sp.run(args, check=True)
    data = verify_master(part, order, titles, starts, seconds)
    data.update(file=final.name, build=key, sha256=sha(part), language=lang,
                scenes=len(timing), quiz_count=len(course["quiz"]))
    if final.exists():
        require(sha(final) == data["sha256"], "Preserving different existing master " + final.name)
        part.unlink()
    else:
        part.rename(final)
    receipt(final.with_suffix(".json"), data)
    return data


def run(Shot, story, course, timing):
    key = preflight(story, course, timing)
    OUT.mkdir(parents=True, exist_ok=True)
    reports = {}
    started = time.monotonic()
    for lang in ("en", "fr"):
        final = OUT / f"13-Master-{lang.upper()}.mp4"
        record = final.with_suffix(".json")
        if final.exists() and record.exists():
            prior = read(record)
            require(prior["build"] == key and prior["sha256"] == sha(final)
                    and prior["full_decode"] == "pass", "Existing master differs " + final.name)
            reports[lang] = prior
            print("REUSE VERIFIED", final.name, flush=True)
            continue
        directory = Path("render-013") / key[:20] / lang
        directory.mkdir(parents=True, exist_ok=True)
        clips = []
        for j in range(len(course["chapters"])):
            clips.append(draw_chapter(Shot, lang, timing, j, directory, key))
            print("CHAPTER OK", lang, j+1, "/ 15", round(time.monotonic()-started, 1), "s", flush=True)
        reports[lang] = master(lang, course, timing, clips, directory, final, key)
        print("VERIFIED", final.name, reports[lang]["sha256"], flush=True)
    receipt(OUT / "13-master-report.json", reports)
    return reports
