"""V4.2 durable sequential work and V4.3 benchmark. No account or publisher access."""
from project import *
from datetime import datetime,timezone
import shutil,statistics,contextlib
from pathlib import Path
from check import need
from voice import M,idx
from complete import verify,FPS
def now():return datetime.now(timezone.utc).isoformat()
def stage(cmd,*args):
    subprocess.run([sys.executable,'-u','-B',str(R/cmd),*map(str,args)],check=True)
def fresh(root,stem):
    d=root/(stem+'-'+str(time.time_ns()));need(not d.exists(),'existing temporary');return d
def bound(id,key,s):
    if not (Path(os.environ.get('MOTION_ROOT','/'))/'exports').is_dir():return
    f=fingerprints(s)
    for d in (Path(os.environ.get('MOTION_ROOT','/'))/'exports').iterdir():
        if not re.fullmatch('0[1-9]|10',d.name) or d.name==id:continue
        seal=read(d/'seal.json')
        need(sha(d/'lesson.json')==seal['files']['lesson.json'],'earlier script changed')
        before=fingerprints(read(d/'lesson.json'))
        for l in f:need(not set(f[l]).intersection(before[l]),'duplicate '+l+' with '+d.name)
def sealed(root,key):
    info=read(root/'seal.json')
    need(key==info['version'],'Output belongs to a different build')
    verify_tree(root,info['files'])
    m=read(root/'media.json')
    need(m['full_decode']=='pass' and m['seconds']==1800 and m['chapters']==10 and m['audio']==m['subtitles']==['eng','fra'],'verification missing')
    need(sha(root/(root.name+'-EN-FR.mp4'))==m['sha256'],'movie hash mismatch')
    return m
def collect(root):
    return {f.name:sha(f) for f in root.iterdir() if f.is_file()}
def run(id,mode):
    need(__debug__ and mode in ('preflight','build','verify','recover','finish'),'action')
    started=time.perf_counter();stamp=now()
    kit=lock_engine()
    c,s,e=prepare(id)
    key=digest([kit,e])
    need(int(os.environ['FREE_BYTES'])>=16_000_000_000,'disk reserve')
    final=(Path(os.environ.get('MOTION_ROOT','/'))/'exports')/id;job=(Path(os.environ.get('MOTION_ROOT','/'))/'jobs')/id;movie=id+'-EN-FR.mp4'
    bound(id,key,s)
    if final.exists():
        m=sealed(final,key)
        if mode=='verify':
            with contextlib.chdir(final):
                from quality import media_test
                need(verify(final/movie,1800,m['chapter_starts'])['sha256']==m['sha256'],'verify movie')
                need(media_test(final/movie,final)==read(final/'qa.json'),'quality drift')
        print('VERIFIED existing release',id,m['sha256'],flush=True)
        return
    need(mode!='verify','release not found')
    print('PREFLIGHT OK',id,stamp,c['name'],e['words'],key,flush=True)
    job.mkdir(exist_ok=True);os.chdir(job)
    exactly(job/'inputs.json',encode({'version':key,'kit':kit,'slot':c['slot']}))
    for f,v in [('course',c),('lesson',s),('evidence',e)]:exactly(job/(f+'.json'),encode(v))
    for f,h in read(R/'engine.json').items():
        if f.startswith(('art/','fonts/')) or f.endswith('.py'):
            x=job/f;x.parent.mkdir(exist_ok=True,parents=True);exactly(x,(R/f).read_bytes())
    # Check layout binding before synthesis. A scene must admit real text on all its layers.
    from motifs import MotionScene
    tm=[dict(begin=22.5*i,end=22.5*(i+1),en=[[.2,6],[7,11],[15,21]]) for i in range(len(s))]
    for j in range(len(s)):
        sc=MotionScene(j,c,s,tm);need(sc.frame(11).size==(1920,1080),'invalid drawing')
    if mode=='preflight':return
    state=Path('timings.json')
    timings=read(state) if state.exists() else dict(started=stamp,attempts=[])
    runlog=dict(utc=stamp,mode=mode,stages={},status='running')
    timings['attempts'].append(runlog)
    def report(status):
        runlog.update(wall_s=round(time.perf_counter()-started,3),status=status,updated=now())
        save(state,timings)
    def timed(name,fn,*args):
        report(name);t0=time.perf_counter();print('START',id,name,now(),flush=True)
        try:return fn(*args)
        finally:
            runlog['stages'][name]=round(time.perf_counter()-t0,3);report(name)
            print('DONE',id,name,runlog['stages'][name],now(),flush=True)
    runlog['stages']['preflight']=round(time.perf_counter()-started,3)
    mix=Path('mix')
    if not mix.exists():
        timed('speech',stage,'voice.py','lesson.json')
        temp=fresh(job,'mix')
        timed('align',stage,'align.py','course.json',temp)
        from quality import inspect_cues
        tt=read(temp/'timing.json')
        for l in ['en','fr']:print('Caption validation',l,inspect_cues((temp/(l+'.srt')).read_text(),l,s,tt))
        temp.rename(mix)
    from render import load,checkpoint
    cc,ss,tt,ranges,version=load('course.json',mix)
    for l in ['en','fr']:need(sha(mix/(l+'.wav'))==read(mix/'sound.json')[l+'.wav'],'mix integrity')
    output=Path('out');chapters=output/'chapters';chapters.mkdir(exist_ok=True,parents=True)
    before={}
    for h,(a,b) in enumerate(ranges,1):
        p=chapters/('%02d.mp4'%h)
        if p.exists() and not p.with_suffix('.json').exists():
            p.rename(fresh(job,'uncommitted-chapter'))
        if checkpoint(p,version,round(FPS*(tt[b-1]['end']-tt[a]['begin']))):
            before[h]=sha(p)
    runlog['chapters_reused']=sorted(before)
    if mode=='recover' and not before:
        try:
            os.environ['STOP_AFTER_SEAL']='1'
            timed('recovery_trial',stage,'motion.py','course.json',mix,output)
            raise ValueError('recovery checkpoint not reached')
        except subprocess.CalledProcessError as err:
            if err.returncode!=75:raise
            p=chapters/'01.mp4';before[1]=sha(p)
            need(checkpoint(p,version,round(FPS*tt[7]['end'])),'missing trial')
            runlog['chapters_reused']=[1]
        finally:os.environ.pop('STOP_AFTER_SEAL',None)
    timed('render',stage,'motion.py','course.json',mix,output)
    for h,hsh in before.items():need(sha(chapters/('%02d.mp4'%h))==hsh,'chapter changed during recovery')
    if before:print('RECOVERY VERIFIED',before,flush=True)
    if (output/movie).exists() and not (output/movie).with_suffix('.json').exists():
        (output/movie).rename(fresh(job,'uncommitted-film'))
    timed('master',stage,'complete.py','course.json',mix,output,id)
    m=read((output/movie).with_suffix('.json'))
    need(m['sha256']==sha(output/movie) and m['full_decode']=='pass' and m['seconds']==1800,'movie mismatch')
    from quality import media_test
    dest=fresh(final.parent,'.pending-'+id);dest.mkdir()
    for f in ['course.json','evidence.json','lesson.json','mix/timing.json','mix/en.srt','mix/fr.srt','mix/chapters-en.txt','mix/chapters-fr.txt','out/scenes.json','out/'+movie]:
        z=dest/Path(f).name;shutil.copyfile(f,z);need(sha(z)==sha(f),'copy differs')
    for f in ['demo.py','lab.py','sources.json','expected.json','review.json']:
        shutil.copyfile(R/'projects'/id/f,dest/f)
    qa=timed('verification',media_test,dest/movie,dest)
    save(dest/'qa.json',qa);save(dest/'media.json',m)
    scenes=read(dest/'scenes.json')
    need(len(scenes)==80 and sum(x['frames'] for x in scenes)==1800*FPS,'incorrect scenes')
    need(prepare(id)[2]==e and lock_engine()==kit,'input drift')
    report('verified')
    total=round(sum(z.get('wall_s',0) for z in timings['attempts']),3)
    bench=dict(schema='studio4.benchmark.v1',platform=('Isolated Linux workspace, CPU' if os.environ.get('MOTION_ROOT') else 'Windows Docker, 3 CPUs, 1800 MiB'),name=c['name'],duration_s=1800,fps=FPS,
        bytes=dict(master=(dest/movie).stat().st_size,free=int(os.environ['FREE_BYTES']),workspace=sum(p.stat().st_size for p in job.rglob('*') if p.is_file()),reserve=10000000000),
        stages_s={k:round(sum(a['stages'].get(k,0) for a in timings['attempts']),3) for k in ('preflight','speech','align','recovery_trial','render','master','verification')},
        scenes=scenes,checks=dict(decode=True,captions=True,evidence=True,signal=True,motion_samples=True,hashes=True),
        metadata=dict(test='Offline episode '+id,bytes_workspace='Work tree at export',scene_cost='Chapter encoder flush excluded'),
        attempts=timings['attempts'],active_s=total,started=timings['started'],finished=now(),slot=c['slot'])
    save(dest/'benchmark.json',bench)
    save(dest/'seal.json',dict(version=key,files=collect(dest)))
    verify_tree(dest,read(dest/'seal.json')['files'])
    need(not final.exists(),'existing destination');dest.rename(final)
    sealed(final,key)
    print('RELEASE OK',id,now(),total,m['sha256'],flush=True)
if __name__=='__main__':run(*sys.argv[1:])

