"""V5.0 single-episode worker. Only local, isolated replay data."""
import json,sys,os,shutil,subprocess,time
from pathlib import Path
import render,quality,complete,evidence,picture,watch
from evidence import sha
dst=Path(os.environ.get('STUDIO_RELEASE','/release'))
src=Path(__file__).resolve().parent
mix=Path('mix')
def output(p,d):
    data=json.dumps(d,ensure_ascii=False,indent=2).encode()
    if p.exists():assert p.read_bytes()==data,p
    else:p.write_bytes(data)
def cp(p,t):
    p=Path(p)
    if t.exists():assert sha(t)==sha(p),p
    else:shutil.copyfile(p,t)
def prepare():
    c,s,t,r,key=render.load('course.json',mix)
    quality.validate(s)
    assert len(c['chapters'])==15 and t[-1]['end']==1800
    assert len(c['quiz'])==8
    for lang in ('en','fr'):
        info=quality.inspect_cues((mix/(lang+'.srt')).read_text(),lang,s,t)
        print(lang,'subtitle check',info,flush=True)
        assert info['over_20_cps']==0
    for k,i in c['quiz'].items():
        z=t[int(k)-1]
        for j,lang in enumerate(('en','fr')):
            pre,after=z[lang][i[j+1]-1:i[j+1]+1]
            assert after[0]-pre[1]>=1.6 and pre[1]<z['answer_'+lang]<after[0]+.15
    return c,s,t
def draw(task):
    captures=evidence.collect()
    output(Path('evidence.json'),captures)
    c,s,t=prepare()
    print('Lab, controls, captions and decisions OK',flush=True)
    for i,r in enumerate(s):
        shot=picture.Shot(i+1,r,t[i],c,captures)
        for f in (0,.285,.622,.94): assert shot.frame(shot.length*f).size==(1920,1080)
    print('300 image layout tests passed',flush=True)
    if task=='draw':
        render.render('course.json',mix,Path('picture'))
def finish():
    c,s,t=prepare()
    assert render.read('evidence.json')==evidence.collect()
    tmp=Path('picture')
    complete.finish('course.json',mix,tmp,'11')
    movie=tmp/'11-EN-FR.mp4'
    rec=render.read(tmp/'11-EN-FR.json')
    assert sha(movie)==rec['sha256']
    for f in ['lesson.json','course.json','evidence.json']:cp(f,tmp/f)
    for f in ['timing.json','en.srt','fr.srt','chapters-en.txt','chapters-fr.txt']:cp(mix/f,tmp/f)
    qa=quality.media_test(movie,tmp)
    assert all(v['over_20_cps']==0 for v in qa['captions'].values())
    output(tmp/'qa.json',qa)
    for i,l in enumerate(('en','fr')):
        a=tmp/(l+'.m4a')
        if not a.exists():complete.run('-i',movie,'-map',f'0:a:{i}','-map_chapters','-1','-c:a','copy','-movflags','+faststart',a)
        def audio_hash(p,j):
            return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',p,'-map',f'0:a:{j}','-c:a','copy','-f','hash','-hash','sha256','-'])
        assert audio_hash(a,0)==audio_hash(movie,i)
    if not (tmp/'Watch.html').exists():watch.generate(tmp)
    dst.mkdir(exist_ok=True,parents=True)
    for f in ['lesson.json','course.json','evidence.json','qa.json','scenes.json','timing.json','en.m4a','fr.m4a','en.srt','fr.srt','chapters-en.txt','chapters-fr.txt','Watch.html']:cp(tmp/f,dst/f)
    (dst/'lab').mkdir(exist_ok=True)
    for file in (src/'lab').iterdir():
        if file.is_file():cp(file,dst/'lab'/file.name)
    cp(movie,dst/movie.name)
    output(dst/'media.json',rec)
    output(dst/'seal.json',dict(version='5.0',files={str(f.relative_to(dst)):sha(f) for f in sorted(dst.rglob('*')) if f.is_file() and f.name!='seal.json'}))
    print('MASTER VERIFIED',sha(dst/movie.name),(dst/movie.name).stat().st_size,flush=True)
if __name__=='__main__':
    task=sys.argv[1]
    if task in ('draw','test'):draw(task)
    elif task=='finish':finish()
    else:raise ValueError(task)
