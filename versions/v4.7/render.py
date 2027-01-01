"""V2 · Motion graphics. Restartable, chapter-level checkpoints."""
from adaptive import FrameWriter
from motifs import MotionScene as Scene
from animate import sha,read,Path,W,H,FPS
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
    files=[Path('render.py'),Path('animate.py'),Path('motifs.py'),Path('adaptive.py'),Path('premium.py'),Path('intro46.py'),Path('quiz46.py'),Path('gateway46.py'),Path('stage46.py'),Path('terminal47.py'),Path('cluster47.py'),dst/'sound.json',*sorted(Path('art').glob('*.webp')),*sorted(Path('fonts').glob('*.ttf'))]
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
        args=['ffmpeg','-loglevel','error','-nostdin','-f','rawvideo','-s','1920x1080','-pix_fmt','rgb24','-r',str(FPS),'-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','3','-preset','veryfast','-crf','19','-tune','animation','-g',str(6*FPS),'-video_track_timescale','12000',tmp]
        print('DRAW',h,a+1,b,n,flush=True)
        with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
            for j in range(a,b):
                started=time.monotonic()
                scene=Scene(j,c,s,times)
                writer=FrameWriter(scene)
                for i in range(round(scene.d*FPS)):
                    for block in writer.segments(i/FPS):proc.stdin.write(block)
                counts.append(dict(id=j+1,cached=writer.hits,kind=s[j]['kind'],name=s[j]['title'],seconds=scene.d,frames=round(scene.d*FPS),render_s=round(time.monotonic()-started,3)))
                if (j+1)%2==0 or j==a:print('scene',j+1,'elapsed',round(time.time()-t0,1),flush=True)
            proc.stdin.close()
            assert proc.wait()==0
        st=probe(tmp)['streams'][0]
        assert int(st['nb_frames'])==n and abs(float(st['duration'])-n/FPS)<.001
        record={'version':key,'frames':n,'sha256':sha(tmp)}
        aux=p.with_suffix('.metrics')
        if aux.exists():aux.rename(work/(aux.name+'.interrupted-'+str(time.time_ns())))
        aux.write_text(json.dumps(counts[start_index:]))
        tmp.rename(p)
        seal=p.with_suffix('.staging')
        seal.write_text(json.dumps(record))
        seal.rename(p.with_suffix('.json'))
        print('SEALED',h,n,flush=True)
        if os.environ.get('STOP_AFTER_SEAL')==str(h):raise SystemExit(75)
    if len(counts)==len(s):
        (out/'scenes.json').write_text(json.dumps(counts,indent=2))
    print('VIDEO OK',c['duration'],time.time()-t0)
if __name__=='__main__':render(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]))
