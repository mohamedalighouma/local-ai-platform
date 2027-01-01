from pathlib import Path
FPS=24
import picture, evidence
from evidence import sha
ROOT=Path(__file__).resolve().parent
def read(f):return json.loads(Path(f).read_bytes())
import sys,subprocess,hashlib,time,os,json
def probe(f):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_chapters','-show_streams','-of','json',f]))
def load(cfg,dst):
    c=read(cfg);s=read(c['story']);tm=read(dst/'timing.json')
    manifest=read(dst/'sound.json')
    assert sha(cfg)==manifest['config'] and sha(c['story'])==manifest['story']
    for k in ('timing.json','en.wav','fr.wav','fr.srt','en.srt','chapters-en.txt','chapters-fr.txt'):
        assert sha(dst/k)==manifest[k],k
    assert len(s)==len(tm) and tm[0]['begin']==0 and tm[-1]['end']==c['duration']
    assert all(t['end']>t['begin'] and (t['end']*FPS)%1==0 and (i==0 or t['begin']==tm[i-1]['end']) for i,t in enumerate(tm))
    start=[x[0]-1 for x in c['chapters']]+[len(s)]
    assert start[0]==0 and all(i<j for i,j in zip(start,start[1:]))
    files=[ROOT/f for f in ('render.py','picture.py','evidence.py','snippets.py','topology.py','align.py','voice.py')]
    files+=[dst/'sound.json',Path('evidence.json'),*sorted((ROOT/'art').glob('*.webp')),*sorted((ROOT/'fonts').glob('*.ttf'))]
    key=hashlib.sha256(''.join(sha(f) for f in files).encode()).hexdigest()
    return c,s,tm,list(zip(start,start[1:])),key
def checkpoint(p,key,n):
    if p.exists() or p.with_suffix('.json').exists():
        info=read(p.with_suffix('.json'))
        assert info=={'version':key,'frames':n,'sha256':sha(p)},'Checkpoint changed. Use a new output directory.'
        return True
    return False
def render(cfg,dst,out):
    c,s,times,ranges,key=load(cfg,dst)
    work=out/'chapters';work.mkdir(exist_ok=True,parents=True)
    t0=time.time();counts=[]
    for h,(a,b) in enumerate(ranges,1):
        p=work/('%02d.mp4'%h)
        n=round(FPS*(times[b-1]['end']-times[a]['begin']))
        if checkpoint(p,key,n):
            prior=read(p.with_suffix('.metrics'))
            assert [v['id'] for v in prior]==list(range(a+1,b+1))
            counts.extend(prior)
            print('REUSE',p,flush=True);continue
        start_index=len(counts)
        tmp=work/('%02d-%d.part.mp4'%(h,time.time_ns()))

        frequency=12
        args=['ffmpeg','-loglevel','error','-nostdin','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r',str(frequency),'-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p,fps=24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','3','-preset','superfast','-crf','18','-tune','animation','-bf','0','-refs','1','-g','192','-x264-params','scenecut=0:weightp=0:rc-lookahead=0:mbtree=0','-video_track_timescale','12000',tmp]
        print('DRAW',h,a+1,b,n,flush=True)
        ev=read('evidence.json')
        with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
            try:
                for j in range(a,b):
                    row=times[j];scene=picture.Shot(j+1,s[j],row,c,ev)
                    count=round(frequency*(row['end']-row['begin']))
                    then=time.perf_counter()
                    for i in range(count):
                        proc.stdin.write(scene.frame(i/frequency).tobytes())
                    counts.append(dict(id=j+1,source_frames=count,output_frames=count*2,seconds=round(time.perf_counter()-then,2)))
                    print('SHOT',counts[-1],flush=True)
            finally:proc.stdin.close()
            assert proc.wait()==0
        from motion import packets
        assert packets(tmp)['streams'][0]['nb_frames']==n
        record=dict(version=key,frames=n,sha256=sha(tmp))
        p.with_suffix('.metrics').write_text(json.dumps(counts[-(b-a):]))
        tmp.rename(p);p.with_suffix('.json').write_text(json.dumps(record))
        print('CHAPTER OK',h,round(time.time()-t0,1),p.stat().st_size,flush=True)
    (out/'scenes.json').write_text(json.dumps(counts,indent=2))
