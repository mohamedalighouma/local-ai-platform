"""Private AI and workshop video intake. Files only. No account, upload, or publication capability."""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

SLOTS = {f'byte-{n:02}' for n in range(1, 8)} | {f'ai-week-{n:02}' for n in range(5, 53)}
SLOTS |= {'class-'+(dt.date(2027,1,1)+dt.timedelta(days=n)).isoformat() for n in range(365)}
CHANNEL = os.environ["YOUTUBE_CHANNEL_ID"]
REQUIRED = ('script.txt', 'demo-input.txt', 'demo-evidence.txt', 'en.mp4')
CONFIRM = ('facts_checked', 'original_demo_checked', 'languages_and_sync_checked', 'approved')


class Hold(ValueError):
    pass


def need(ok, reason):
    if not ok:
        raise Hold(reason)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def checksum(path):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size, f'Missing or empty {path.name}, or link')
    h = hashlib.sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda: src.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def unique(pairs):
    out = {}
    for key, val in pairs:
        need(key not in out, 'Repeated JSON key')
        out[key] = val
    return out


def read(path):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size <= 1048576, f'Check {path.name}')
    return json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=unique)


def data(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode('ascii')


def valid_hash(value):
    return bool(isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value))


def norm(raw):
    return ' '.join(unicodedata.normalize('NFKC', raw).casefold().split())


def bundle(slot, folder):
    need(slot in SLOTS and folder.is_dir() and not folder.is_symlink(), 'Check allowed slot and case folder')
    m = read(folder/'episode.json')
    need(set(m) == {'slot', 'title', 'en_original', 'fr_original'}, 'Wrong episode fields')
    need(m['slot'] == m['en_original'] == slot, 'English original slot mismatch')
    title = m['title']
    need(isinstance(title, str) and 1 <= len(title) <= 100 and title == title.strip() and
         title.isprintable() and any(c.isalnum() for c in title) and not set('<>') & set(title), 'Invalid title')
    fr = folder/'fr.wav'
    need(not fr.is_symlink() and m['fr_original'] == (slot if fr.exists() else None), 'French track must match the original slot')
    names = REQUIRED + (('fr.wav',) if fr.exists() else ())
    hashes = {name: checksum(folder/name) for name in names}
    need(len(set(hashes.values())) == len(hashes), 'Repeated file in case')
    for name in REQUIRED[:3]:
        f = folder/name
        need(f.stat().st_size <= 16777216, 'Supply a concise UTF-8 demo or script')
        value = norm(f.read_text(encoding='utf-8-sig'))
        need(len(value) >= 8, f'Insufficient material in {name}')
        hashes['normalized:' + name] = digest(value.encode())
    need(len({hashes['normalized:' + s] for s in REQUIRED[:3]}) == 3, 'Script, demonstration input and evidence must differ')
    return {'version': 1, **m, 'sha256': hashes}


def approved(folder, b):
    p = folder/'review.json'
    before = checksum(p)
    review = read(p)
    need(review.get('reserved_key') == reserved_key({'bound': b}, True), 'Mismatched publishing key')
    need(data(review.get('bound')) == data(b), 'Review is absent, stale or for another bundle')
    need(all(review.get(k) is True for k in CONFIRM), 'Incomplete human review')
    for k, size in [('reviewer', 2), ('note', 15)]:
        v = review.get(k)
        need(isinstance(v, str) and len(v.strip()) >= size, f'Missing human review {k}')
    need(before == checksum(p), 'Review changed')
    return before


def media_tool(name, args):
    cmd = shutil.which(name)
    need(cmd, f'{name} missing. Fingerprinting only until both media tools are installed')
    result = subprocess.run([cmd, '-v', 'error', *args], stdin=subprocess.DEVNULL,
                            capture_output=True, timeout=14400, check=False)
    need(result.returncode == 0 and not result.stderr.strip(), f'{name} reported a media error')
    return result.stdout


def probe(f, typ):
    args = ['-protocol_whitelist', 'file', '-f', typ, '-i', str(f)]
    meta = json.loads(media_tool('ffprobe', ['-show_streams', '-of', 'json', *args]))
    streams = meta['streams']
    expected = ['audio', 'video'] if typ == 'mov' else ['audio']
    need(sorted(s['codec_type'] for s in streams) == expected, f'Unexpected streams in {f.name}')
    durations = [float(s['duration']) for s in streams]
    need(all(math.isfinite(x) and x > 0 for x in durations) and max(durations)-min(durations) <= .080,
         'Invalid duration or audio and video disagree')
    need(all(abs(float(s.get('start_time', 0))) <= .080 for s in streams), 'Unexpected stream offset')
    a = next(s for s in streams if s['codec_type'] == 'audio')
    if typ == 'mov':
        v = next(s for s in streams if s['codec_type'] == 'video')
        need(v['codec_name'] == 'h264' and v['pix_fmt'] == 'yuv420p' and v['width'] >= 1280
             and v['height'] >= 720 and v['width']*9 == v['height']*16, 'Require landscape 16:9 H.264, 720p or better')
        need(v.get('sample_aspect_ratio', '1:1') in ('1:1', 'N/A') and
             not any(x.get('rotation', 0) for x in v.get('side_data_list', [])), 'Check orientation or pixel aspect')
        need(a['codec_name'] == 'aac' and a['channels'] in (1, 2) and int(a['sample_rate']) in (44100, 48000)
             and a.get('tags', {}).get('language', 'und') in ('eng', 'und'), 'Check English AAC audio')
        seconds = float(v['duration'])
    else:
        need(a['codec_name'] in ('pcm_s16le', 'pcm_s24le') and a['channels'] == 2 and int(a['sample_rate']) == 48000,
             'French audio must be stereo 48 kHz PCM16 or PCM24 WAV')
        seconds = durations[0]
    # One source at a time. Full decode including audio. Require actual non-silent blocks.
    output = media_tool('ffmpeg', ['-nostdin', '-xerror', '-threads', '1', '-filter_threads', '1',
        '-err_detect', 'explode', *args, '-map', '0:a:0', '-af',
        'astats=metadata=1:reset=0:measure_perchannel=none:measure_overall=Peak_level,ametadata=mode=print:key=lavfi.astats.Overall.Peak_level:file=-',
        *(['-map', '0:v:0'] if typ == 'mov' else []), '-f', 'null', '-'])
    peaks = re.findall(rb'lavfi.astats.Overall.Peak_level=([^\r\n]+)', output)
    need(peaks and -45.0 < float(peaks[-1]) < 3.0, f'Silent or abnormal audio in {f.name}')
    return round(seconds, 6)


def reserved_key(item, existing=False):
    if existing:
        b = item['bound']
        d = b['sha256']
        return dict(slot=b['slot'], master=d['en.mp4'], script=d['normalized:script.txt'],
                    demo=d['normalized:demo-input.txt'])
    need(set(item) == {'slot', 'master', 'script', 'demo'} and item['slot'] in SLOTS and
         all(valid_hash(item[k]) for k in ('master', 'script', 'demo')), 'Invalid reserved key')
    return item


def scan(reg, entry):
    # All reserved entries, including uncertain or scheduled ones, prevent a new receipt.
    snap = read(reg/'reserved.json')
    need(snap.get('channel') == CHANNEL and snap.get('reviewed') is True and isinstance(snap.get('rows'), list),
         'Review reserved.json against the authorized channel and local publishing records')
    wanted = reserved_key(entry, True)
    candidate = wanted['slot']
    occupied = {}
    identical = False

    def add(key):
        for name, value in key.items():
            previous = occupied.setdefault((name, value), key)
            need(previous == key, f'Conflict on {name} with ' + previous['slot'])

    for f in reg.iterdir():
        if f.name in ('reserved.json', '.intake-lock'):
            continue
        need(f.is_file() and not f.is_symlink() and f.name.endswith('.receipt.json'), 'Unexpected registry item')
        doc = read(f)
        old = doc['entry']
        key = reserved_key(reserved_key(old, True))
        need(f.name == key['slot'] + '.receipt.json' and doc['integrity'] == digest(data(old)) and
             valid_hash(old['review_sha256']) and old['local_check'] == 'decoded-v1', f'Invalid receipt {f.name}')
        add(key)
        if key['slot'] == candidate:
            need(data(old) == data(entry), 'Existing validated receipt cannot be replaced')
            identical = True
    seen = set()
    for row in snap['rows']:
        key = reserved_key(row)
        need(key['slot'] not in seen, 'Duplicate reserved slot')
        seen.add(key['slot'])
        need(key['slot'] != candidate or identical, 'Slot already reserved, uploaded or uncertain')
        add(key)
    add(wanted)
    return identical


def perform(mode, slot, folder, reg=None):
    need(mode in ('fingerprint', 'check', 'record'), 'Unknown mode')
    b = bundle(slot, folder)
    if mode == 'fingerprint':
        return {'bound': b, 'reserved_key': reserved_key({'bound': b}, True), 'reviewer': '',
                'note': '', **{k: False for k in CONFIRM}}
    need(reg and reg.is_dir() and not reg.is_symlink(), 'Provide a dedicated registry directory')
    rev = approved(folder, b)
    duration = probe(folder / 'en.mp4', 'mov')
    if b['fr_original']:
        need(abs(probe(folder/'fr.wav', 'wav') - duration) <= .080, 'French duration mismatch')
    entry = {'bound': b, 'review_sha256': rev, 'seconds': duration, 'local_check': 'decoded-v1'}
    lock = reg/'.intake-lock'
    acquired = False
    try:
        if mode == 'record':
            lock.mkdir()
            acquired = True
        else:
            need(not lock.exists(), 'A recording operation is in progress')
        same = scan(reg, entry)
        need(data(bundle(slot, folder)) == data(b) and approved(folder, b) == rev, 'Inputs changed during verification')
        status = 'existing receipt verified' if same else 'local checks passed, no receipt written'
        if mode == 'record' and not same:
            receipt = {'entry': entry, 'integrity': digest(data(entry)),
                       'recorded_utc': dt.datetime.now(dt.timezone.utc).isoformat()}
            # Exclusive create. An incomplete receipt after a crash will block future registration.
            with (reg/(slot+'.receipt.json')).open('xb') as f:
                f.write(data(receipt))
                f.flush()
                os.fsync(f.fileno())
            status = 'local receipt created'
        return {'slot': slot, 'seconds': duration, 'status': status, 'published_by_this_tool': False}
    finally:
        if acquired:
            lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['fingerprint', 'check', 'record'])
    parser.add_argument('slot')
    parser.add_argument('folder', type=Path)
    parser.add_argument('--registry', type=Path)
    args = parser.parse_args()
    try:
        result = perform(args.mode, args.slot, args.folder, args.registry)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, subprocess.SubprocessError) as err:
        print('HOLD:', str(err), file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
