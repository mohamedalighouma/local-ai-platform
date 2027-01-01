"""V4 single-job runner. Designed for a capped, network-disabled container."""
from pathlib import Path
import json,time,os,sys,subprocess,shutil,tempfile,hashlib
ROOT=Path(__file__).resolve().parent
NAME='One-Wrong-Port'
FILM=NAME+'-EN-FR.mp4'
def load(p):return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(value,msg):
    if not value:raise ValueError(msg)
def verify_files(root,lock):
    require(lock and all(Path(f).name==f and (root/f).is_file() and sha(root/f)==key for f,key in lock.items()),'hash mismatch or missing file')
def codecheck():
    data=load(ROOT/'engine.lock.json')
    for f,h in data.items():
        require(not Path(f).is_absolute() and '..' not in Path(f).parts and sha(ROOT/f)==h,'changed code or input '+f)
    return data
def preflight(free):
    require(free>=12_000_000_000,'host disk reserve')
    require(__debug__,'Optimized Python cannot run this suite')
def measure_tree(p):
    return sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
def existing(dst):
    lock=load(dst/'verified.json')
    require(lock['kit']==sha(ROOT/'engine.lock.json'),'different build, keep previous folder')
    require({'benchmark.json',FILM,'media.json','qa.json','evidence.json','lesson.json','en.srt','fr.srt'}<=lock['files'].keys(),'incomplete release')
    verify_files(dst,lock['files'])
    require(load(dst/'media.json')['sha256']==sha(dst/FILM),'movie binding')
    print('EXISTING ALL HASHES VERIFIED, no re-render',flush=True)
def internal_release(folder,stages,free,qa):
    from evidence import jsonfile
    c=load('course.json')
    m=load('out/'+NAME+'-EN-FR.json')
    require(m['full_decode']=='pass' and m['seconds']==c['duration'] and m['audio']==m['subtitles']==['eng','fra'],'incomplete')
    for f in ('course.json','lesson.json','evidence.json','mix/en.srt','mix/fr.srt','mix/chapters-en.txt','mix/chapters-fr.txt','mix/timing.json','out/'+FILM):
        shutil.copyfile(f,folder/Path(f).name)
        require(sha(f)==sha(folder/Path(f).name),'export error')
    jsonfile(folder/'qa.json',qa);jsonfile(folder/'media.json',m)
    scenes=load('out/scenes.json')
    require(len(scenes)==10 and sum(s['frames'] for s in scenes)==m['frames'],'scene counts')
    storage=dict(master=(folder/FILM).stat().st_size,free=free,reserve=10_000_000_000,workspace=measure_tree(Path.cwd()))
    result=dict(schema='studio4.benchmark.v1',platform='Windows + Docker, 3 CPUs, 1800 MiB',name=c['name'],duration_s=c['duration'],fps=12,
        bytes=storage,stages_s=stages,scenes=scenes,
        checks=dict(decode=True,captions=True,evidence=True,signal=True,motion_samples=True,hashes=True),
        metadata=dict(test='One bilingual cut, ten layouts. No upload or campaign credit.',bytes_workspace='Work tree at export including transient intermediates. Host free is measured at start.',scene_cost='Frame production and pipe time. Encoder flush is in render.'))
    jsonfile(folder/'benchmark.json',result)
    report=ROOT/'Insights.html'
    if report.is_file():
        html=report.read_text(encoding='utf8')
        require(html.count('const bundledReport = null;')==1,'dashboard insertion point')
        (folder/'Insights.html').write_text(html.replace('const bundledReport = null;','const bundledReport = '+json.dumps(result).replace('<','\\u003c')+';'),encoding='utf8')
    seal=dict(kit=sha(ROOT/'engine.lock.json'),files={f.name:sha(f) for f in folder.iterdir() if f.is_file()})
    jsonfile(folder/'verified.json',seal)
    existing(folder)
    print('CHECKS PASSED',FILM,m['sha256'],stages,storage,flush=True)
def main(action,dst,free):
    preflight(free)
    items=codecheck()
    if action=='verify' or (action=='build' and dst.exists()):
        existing(dst)
        if action=='verify':
            from complete import verify
            from quality import media_test
            meta=load(dst/'media.json')
            require(verify(dst/FILM,meta['seconds'],meta['chapter_starts'])['sha256']==meta['sha256'],'movie changed')
            media_test(dst/FILM,dst)
        return
    require(action in ('build','tests'),'choose build, tests or verify')
    require(not Path('course.json').exists(),'use an empty scratch working directory')
    for f in items:
        if f.startswith(('fonts/','art/')) or f=='case.json' or f.endswith('.py'):
            Path(f).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(ROOT/f,f)
    for f in ('/en/en_US-norman-medium.onnx','/fr/fr_FR-tom-medium.onnx'):
        require(Path(f).is_file() and Path(f+'.json').is_file(),'local Piper model missing')
    stages={}
    def timed(stage,func,*args):
        t=time.monotonic();print('START',stage,flush=True)
        ans=func(*args);stages[stage]=round(time.monotonic()-t,3)
        print('DONE',stage,stages[stage],flush=True);return ans
    def step(script,*args):
        subprocess.run([sys.executable,'-u','-B',ROOT/script,*args],check=True)
    def checks():
        step('test_all.py')
        step('evidence.py')
    timed('preflight',checks)
    if action=='tests':return
    timed('speech',step,'voice.py','lesson.json')
    timed('align',step,'align.py','course.json','mix')
    timed('render',step,'motion.py','course.json','mix','out')
    timed('finish',step,'complete.py','course.json','mix','out',NAME)
    from quality import media_test
    for f in ('timing.json','en.srt','fr.srt'):shutil.copyfile(Path('mix')/f,f)
    qa=timed('verification',media_test,Path('out')/FILM,Path('.'))
    folder=dst.with_name('.pending-'+str(time.time_ns()))
    folder.mkdir()
    internal_release(folder,stages,free,qa)
    require(not dst.exists(),'output appeared during export')
    folder.rename(dst)
    print('PROMOTED',dst,flush=True)

if __name__=='__main__':
    run=sys.argv[1]
    result=Path('/exports')/NAME
    main(run,result,int(os.environ['HOST_FREE_BYTES']))
