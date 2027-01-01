"""Recreate single-video upload components on demand from the verified bilingual master."""
from pathlib import Path
import tempfile,subprocess,sys,wave,shutil,time
from runner import load,require,sha,existing,FILM,NAME,codecheck
from evidence import jsonfile
def media_hash(f,sel,seconds=None):
    mode=['-c:a','pcm_s16le','-ar','48000','-ac','1','-af','atrim=end_sample='+str(seconds*48000)] if seconds else ['-c','copy']
    return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',f,'-map',sel,*mode,'-hash','sha256','-f','hash','-'],text=True).strip()
def export(root,dst):
    codecheck();existing(root)
    src=root/FILM
    require(not dst.exists(),'output folder already exists')
    seconds=load(root/'media.json')['seconds']
    stage=dst.parent/('.tracks-'+str(time.time_ns()));stage.mkdir()
    original=stage/(NAME+'-EN.mp4');dub=stage/'fr.wav'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-n','-i',src]
    subprocess.run(cmd+['-map','0:v:0','-map','0:a:0','-map_chapters','-1','-c','copy','-movflags','+faststart',original,
               '-map','0:a:1','-map_chapters','-1','-c:a','pcm_s16le','-ar','48000','-ac','1','-af','atrim=end_sample='+str(seconds*48000),dub],check=True)
    for stream in ('0:v:0','0:a:0'):
        require(media_hash(src,stream)==media_hash(original,stream),'original packets differ')
    with wave.open(str(dub)) as w:require(w.getframerate()==48000 and w.getnframes()==48000*seconds and w.getnchannels()==1,'wrong WAV clock')
    require(media_hash(src,'0:a:1',seconds)==media_hash(dub,'0:a:0',seconds),'French samples differ')
    for f in ('en.srt','fr.srt','chapters-fr.txt','chapters-en.txt'):shutil.copyfile(root/f,stage/f)
    meta=dict(source_sha256=sha(src),seconds=seconds,public=False,files={f.name:sha(f) for f in stage.iterdir()})
    jsonfile(stage/'components.json',meta)
    stage.rename(dst)
    print('Local export verified. One original and one French dub. No upload.')
if __name__=='__main__':export(Path(sys.argv[1]),Path(sys.argv[2]))
