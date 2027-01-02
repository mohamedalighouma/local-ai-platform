"""Repaint all scenes against the measured bilingual production clock."""
from pathlib import Path
import json
import subprocess
import sys
import time

version = sys.argv[1]
fps = int(sys.argv[2])
root = Path('/app')
course = 'v4.3' if version == 'v4' else version
engine = root / 'versions' / version
sys.path.insert(0, str(engine))


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


if version.startswith('v4'):
    # V4's short demo is preserved. Its 30-minute edition uses the reviewed
    # project inputs from 4.3 but imports the original V4 drawing classes.
    if version == 'v4':
        base = root / 'versions' / course / 'projects' / '01'
        config, story = read(base/'course.json'), read(base/'lesson.json')
        config.update(creator='Mohamed Ali Ghouma', duration=1800)
    else:
        from project import prepare
        config, story, _ = prepare('01')
    from motifs import MotionScene as Scene
else:
    config = read('course.json')
    story = read(config['story'])
    if version == 'v3':
        from animate import Scene
    else:
        import picture
        import evidence
        observed = evidence.collect()

times = read(root/'production'/'cues'/course/'timing.json')
if len(times) != len(story) or times[0]['begin'] != 0 or times[-1]['end'] != 1800:
    raise ValueError('Mismatched clock and story')
for j, row in enumerate(times):
    if row['type'] != story[j]['kind'] or (j and row['begin'] != times[j-1]['end']):
        raise ValueError(f'Check scene {j+1} against the original clock')

start = time.monotonic()
args = ['ffmpeg', '-v', 'error', '-nostdin', '-n', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', '1920x1080', '-framerate', str(fps), '-i', 'pipe:0', '-an',
        '-filter_threads', '1', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-threads', '3',
        '-preset', 'veryfast', '-crf', '18', '-tune', 'animation', '-g', str(5*fps),
        '/result/picture.mp4']
with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
    try:
        for j, row in enumerate(times):
            scene = (picture.Shot(j+1, story[j], row, config, observed)
                     if version == 'v5.0' else Scene(j, config, story, times))
            for n in range(round(row['begin']*fps), round(row['end']*fps)):
                t = max(0, n/fps-row['begin'])
                frame = scene.frame(t)
                if frame.mode != 'RGB':
                    frame = frame.convert('RGB')
                encoder.stdin.write(frame.tobytes())
            print(f"{version} scene {j+1}/{len(times)} • {row['end']} s • elapsed {time.monotonic()-start:.1f} s", flush=True)
    finally:
        encoder.stdin.close()
if encoder.returncode:
    raise SystemExit(encoder.returncode)
