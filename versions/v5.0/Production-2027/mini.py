"""Cut two captioned lessons from the completed episode 11 masters, offline."""
from pathlib import Path
import re
import subprocess as sp
import tempfile

CUTS = ((720000, 768750), (886250, 1055750))
MARKS = (0, 48750, 98250, 218250)
EDITIONS = {
    'EN': ('EN-FR', 'eng', 'Why HTTP 200 can hide a bad release',
           ['The free cart', 'Check the response', 'Which version answered?']),
    'FR': ('FR', 'fra', 'Pourquoi HTTP 200 peut masquer une mauvaise version',
           ['Le panier gratuit', 'Vérifier la réponse', 'Quelle version a répondu ?']),
}


def _milliseconds(t):
    h, m, s, ms = map(int, re.split('[:,]', t))
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def _clock(t):
    s, ms = divmod(t, 1000)
    m, s = divmod(s, 60)
    return f'00:{m:02d}:{s:02d},{ms:03d}'


def _subs(source, target):
    entries = []
    for block in source.read_text(encoding='utf-8-sig').strip().split('\n\n'):
        _, timing, *lines = block.splitlines()
        a, b = map(_milliseconds, timing.split(' --> '))
        for i, (start, end) in enumerate(CUTS):
            x, y = max(a, start), min(b, end)
            if x < y:
                base = MARKS[i] - start
                entries.append(f'{len(entries)+1}\n{_clock(x+base)} --> {_clock(y+base)}\n' + '\n'.join(lines))
    if not entries:
        raise ValueError(f'No captions in {source}')
    target.write_text('\n\n'.join(entries) + '\n', encoding='utf-8')
    return len(entries)


def _ffmpeg(*args):
    return sp.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-n', *map(str, args)])


def make(source, out):
    source, out = Path(source).resolve(), Path(out).resolve()
    out.mkdir(exist_ok=True, parents=True)
    results = {}
    for lang, (suffix, tag, title, labels) in EDITIONS.items():
        movie = source / f'Episode-11-V5.0-{suffix}.mp4'
        final = out / f'11-Mini-{lang}.mp4'
        if final.exists():
            raise FileExistsError(final)
        print('Mini', lang, 'rendering', flush=True)
        with tempfile.TemporaryDirectory(prefix='mini-', dir=out) as folder:
            root = Path(folder)
            pending, sub, meta = root/'cut.mp4', root/'captions.srt', root/'titles.txt'
            cues = _subs(source / (lang.lower()+'.srt'), sub)
            meta.write_text(';FFMETADATA1\n' + ''.join(
                f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={a}\nEND={b}\ntitle={label}\n'
                for a, b, label in zip(MARKS, MARKS[1:], labels)), encoding='utf-8')
            inputs, graph = [], []
            for i, (a, b) in enumerate(CUTS):
                inputs += ['-threads', '2', '-ss', a/1000, '-t', (b-a)/1000, '-i', movie]
                graph += [f'[{i}:v:0]trim=end_frame={(b-a)*24//1000},setpts=PTS-STARTPTS[v{i}]',
                          f'[{i}:a:0]atrim=end_sample={(b-a)*48},asetpts=PTS-STARTPTS[a{i}]']
            graph.append('[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]')
            _ffmpeg(*inputs, '-i', sub, '-f', 'ffmetadata', '-i', meta,
                    '-filter_complex_threads', '1', '-filter_complex', ';'.join(graph),
                    '-map', '[v]', '-map', '[a]', '-map', '2:s:0',
                    '-map_chapters', '3', '-metadata', 'title='+title, '-metadata', 'artist=Mohamed Ali Ghouma',
                    '-metadata:s:v:0', 'language='+tag, '-metadata:s:a:0', 'language='+tag,
                    '-metadata:s:s:0', 'language='+tag, '-disposition:s:0', 'default',
                    '-threads:v', '3', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17',
                    '-pix_fmt', 'yuv420p', '-r', '24', '-force_key_frames', '0,48.75,98.25',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-c:s', 'mov_text',
                    '-movflags', '+faststart', '-t', '218.25', pending)
            progress = _ffmpeg('-threads', '3', '-i', pending, '-map', '0:v:0', '-map', '0:a:0',
                                '-progress', 'pipe:1', '-f', 'null', '-').decode()
            frames = int(re.findall(r'^frame=\s*(\d+)', progress, re.M)[-1])
            actual = _ffmpeg('-i', pending, '-map', '0:s:0', '-f', 'srt', '-').decode('utf-8')
            stamps = _ffmpeg('-i', pending, '-map_chapters', '0', '-f', 'ffmetadata', '-').decode('utf-8')
            if frames != 5238 or ' '.join(actual.split()) != ' '.join(sub.read_text(encoding='utf-8').split()) or not all('title='+v in stamps for v in labels):
                raise ValueError(f'Mini verification failed ({lang}, {frames} frames, {cues} cues)')
            if final.exists():
                raise FileExistsError(final)
            pending.rename(final)
            results[lang] = dict(file=final.name, seconds=218.25, frames=frames, cues=cues, chapters=3, decode='pass')
            print('Mini', lang, results[lang], flush=True)
    return results


if __name__ == '__main__':
    import sys
    make(*map(Path, sys.argv[1:]))
