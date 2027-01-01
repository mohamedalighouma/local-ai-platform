"""Independent offline check of the collection player's two in-memory playback views.
Use Python 3.11+, FFmpeg and ffprobe beside Production.json. Only reads source media.
"""
import json, hashlib, subprocess, sys, tempfile, shutil
from pathlib import Path
root = Path(__file__).resolve().parent
def must(value, message):
    if not value:
        raise ValueError(message)
def read_tracks(p):
    data = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
    result = []
    for row in data['streams']:
        if row['codec_type'] == 'audio':
            must(row['codec_name']=='aac' and int(row['sample_rate'])==48000 and float(row['duration'])==1800, 'Unexpected audio format or duration')
            result.append(row['tags']['language'])
    return result
def stream_hash(p,n):
    digest = subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',p,'-map',f'0:a:{n}','-c:a','copy','-f','hash','-hash','sha256','-'],text=True).strip()
    must(digest.startswith('SHA256=') and len(digest)==71,'Missing audio hash')
    return digest[7:]
def inspect(entry, folder):
    id = entry['id']
    must(id in [str(i).zfill(2) for i in range(1,11)] and entry['file']==id+'-EN-FR.mp4','Unknown film')
    p = folder/'exports'/id/entry['file']
    with p.open('rb') as f:
        must(hashlib.file_digest(f,'sha256').hexdigest()==entry['sha256'],'Source changed')
    must(read_tracks(p)==['eng','fra'],'Wrong language map')
    original = [stream_hash(p,i) for i in range(2)]
    must(original[0]!=original[1],'Duplicate encoded tracks')
    offsets = entry['tracks']
    must(len(offsets)==2 and 0<offsets[0]<offsets[1]<5000000, 'Invalid offsets')
    # Reconstruct the header changes used by loadFilm(). Never write to the source file.
    with tempfile.TemporaryDirectory() as tmp:
        for index,lang in enumerate(('eng','fra')):
            test = Path(tmp)/('view-'+lang+'.mp4')
            with p.open('rb') as f, test.open('xb') as g:
                header=bytearray(f.read(offsets[1]+24))
                for n in offsets:
                    must(header[n:n+4]==b'trak' and header[n+8:n+12]==b'tkhd','Track atom mismatch')
                drop=offsets[1-index]
                header[drop:drop+4]=b'free'
                header[offsets[index]+15]|=1
                g.write(header)
                shutil.copyfileobj(f,g,1024*1024)
            must(read_tracks(test)==[lang] and stream_hash(test,0)==original[index], 'Selected track differs from master')
    return dict(id=id,sha256=entry['sha256'],audio_packets=dict(zip(('eng','fra'),original)),both_views='match')
def main():
    report=json.loads((root/'Production.json').read_text())
    for row in report['entries']:
        print(json.dumps(inspect(row,root)),flush=True)
if __name__=='__main__':
    main()

