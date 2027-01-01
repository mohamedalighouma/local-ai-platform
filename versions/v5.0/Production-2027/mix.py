"""V5. Match measured sentence recordings to one shared scene clock. No repeated samples."""
import sys,math,json,subprocess,wave,base64,os,hashlib
import numpy as np
from pathlib import Path
from voice import js,idx,sha,M
F=24000
def stamp(n,sub=False):
    n=int(round(n*1000));s=n//1000
    return '%02d:%02d:%02d'%(s//3600,s//60%60,s%60)+(',%03d'%(n%1000) if sub else '')
def split(txt):
    w=txt.split()
    if len(txt)<=42:return [txt]
    opts=[]
    for i in range(1,len(w)):
        a,b=' '.join(w[:i]),' '.join(w[i:])
        opts.append((abs(len(a)-len(b))-(9 if a[-1] in ',;.!?' else 0),a,b))
    fit=[v for v in opts if max(map(len,v[1:]))<=42]
    if fit:
        _,a,b=min(fit);return [a+'\n'+b]
    if not opts:raise ValueError('Long token')
    _,a,b=min(opts);return split(a)+split(b)
def ff(a):return ['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']+list(map(str,a))
def soften(x,lang):
    # 20 ms sqrt-Hann overlap-add, no pitch change or timing drift.
    # A quiet vowel must not trigger the sibilance detector.
    w=480;h=w//2
    raw=x.astype(np.float64)/32768
    y=np.pad(raw,(w,w));ix=np.lib.stride_tricks.sliding_window_view(y,w)[::h]
    wind=np.sqrt(np.hanning(w+1)[:-1])
    z=np.fft.rfft(ix*wind,axis=1)
    f=np.fft.rfftfreq(w,1/F)
    e=abs(z)**2/(w*w/4)
    band=e[:,(f>=4100)&(f<=9200)].sum(axis=1)
    ratio=band/(1e-10+e.sum(axis=1))
    trigger=np.clip((ratio-.26)/.42,0,1)*np.clip((10*np.log10(1e-12+band)+38)/16,0,1)
    env=np.convolve(trigger,[.09,.24,.4,.19,.08],mode='same')
    weight=np.clip((f-3350)/1200,0,1)*np.clip((10800-f)/1600,0,1)
    att=(3.9 if lang=='fr' else 1.65)*env[:,None]*weight
    blocks=np.fft.irfft(z*10**(-att/20),axis=1)*wind
    out=np.zeros_like(y)
    for k,b in enumerate(blocks):out[k*h:k*h+w]+=b
    return np.rint(np.clip(out[w:-w]*32768,-32767,32767)).astype('<i2')

def breaths(lines,between,pause_at):
    # Different punctuation and sentence roles get different acoustic spacing.
    weights=[]
    for j,(t,k) in enumerate(lines[:-1]):
        nxt=lines[j+1][0]
        if j+1==pause_at:v=1.
        elif t.endswith('?'):v=1.48
        elif nxt.endswith('?'):v=1.27
        elif nxt.startswith(('It ','And ','But ','That ','This ','Elle ','Il ','Mais ','Ce ','Cette ')):v=.65
        elif len(t.split())<6:v=.72
        elif len(t.split())>=14:v=1.24
        else:v=.94
        weights.append(v)
    if not weights:return []
    w=np.array(weights)
    # Keep total voice time unchanged and bound every new pause.
    lo,hi=0,3
    for _ in range(25):
        a=(lo+hi)/2
        if np.clip(w*a,.58,1.52).mean()<1:lo=a
        else:hi=a
    return list(np.clip(w*a,.58,1.52)*between)
def foley(scene,tm,lang):
    """Quiet, aperiodic paper, key and felt sounds. Never mix over speech."""
    num=tm['scene']
    spans=tm[lang]
    if not spans:return False
    if tm['type']=='quiz' and 'answer_'+lang in tm:
        kind='felt'
        at=tm['answer_'+lang]-.055
        length=.084
        peak=385
    elif tm['type']=='terminal':
        kind='keys'
        at=.017
        length=.139
        peak=496
    elif tm['type']=='receipt':
        kind='paper'
        at=.008
        length=.150
        peak=440
    else:return False
    a=round(at*F);n=round(length*F);b=a+n
    # Keep a generous guard from both voice envelopes, including sub-ms rounding.
    guard=round(.042*F)
    if a<0 or b>len(scene):return False
    if any(a<round(end*F)+guard and b>round(start*F)-guard for start,end in spans):return False
    if scene[max(0,a-guard):b+guard].any():return False
    rng=np.random.default_rng(4700+num)
    noise=rng.normal(size=n)
    def smooth(w):
        kernel=np.hanning(w)
        return np.convolve(noise,kernel/kernel.sum(),mode='same')
    t=np.arange(n)/F
    if kind=='keys':
        def tap(dt):
            u=np.clip((t-dt)/.047,0.,1.)
            return np.sin(np.pi*u)**2*np.exp(-7*u)
        shell=smooth(15)-smooth(92)
        fx=shell*(tap(.003)+.68*tap(.084))+.21*(smooth(9)-smooth(33))*tap(.013)
    elif kind=='paper':
        fx=(smooth(24)-smooth(146))*np.sin(np.pi*t/length)**2
    else:
        fx=(smooth(38)-smooth(166))*np.sin(np.pi*t/length)**2*np.exp(-5*t/length)
    cue=np.rint(fx*(peak/max(1e-10,np.max(abs(fx))))).astype('<i2')
    assert abs(cue.astype('i4')).max()<.031*32768
    scene[a:b]=cue
    return True

def make(config,dst):
    c=js(config);story=js(c['story'])
    n=len(story); assert n and 8*n<c['duration']<38*n and not dst.exists()
    assert c['chapters'][0][0]==1 and all(0<a[0]<=n for a in c['chapters'])
    plan=[];lengths=[]
    for i,r in enumerate(story):
        part={}
        for lang in ['en','fr']:
            key=idx(lang,r[lang]);p=Path('cache')/key
            meta=js(p.with_suffix('.json'))
            assert meta['text']==r[lang] and meta['language']==lang and meta['model']==M[lang][1] and sha(p.with_suffix('.wav').read_bytes())==meta['sha256']
            part[lang]=(key,meta,sum(x[1] for x in meta['lines'])/meta['rate'])
        quiz=c.get('quiz',{}).get(str(i+1));assert bool(quiz)==(r['kind']=='quiz')
        if quiz:assert 0<=quiz[0]<len(r['items'])
        # Allocate time by spoken content and measured phonetic cost, in both languages.
        budgets=[]
        for language in ('en','fr'):
            _,m,native=part[language]
            nlines=len(m['lines'])
            words=sum(len(t.split()) for t,k in m['lines'])
            budgets.append(.44*native*(1.00 if language=='en' else 1.01)+.56*words*60/(152 if language=='en' else 142)+.44*(nlines-1)+.72)
        lengths.append(sum(budgets)/2+(2.2 if quiz else 0)+(.30 if r['kind']=='code' else 0))
        plan.append(part)
    # Five measured scenes share two minutes. Preserve both languages' clocks.
    cuts=[0.]
    assert n==75 and c['duration']==1800
    for start in range(0,n,5):
        bucket=lengths[start:start+5]
        for j in range(1,6):
            cuts.append(24*start+round(480*sum(bucket[:j])/sum(bucket))/4)
    times=[dict(scene=i+1,begin=cuts[i],end=cuts[i+1],type=r['kind']) for i,r in enumerate(story)]
    dst.mkdir()
    for li,lang in enumerate(('en','fr')):
        cues=[];rates=[];tot=0;offset=0
        pcm=dst/(lang+'.pcm')
        with pcm.open('xb') as out:
            for i,r in enumerate(story):
                key,meta,natural=plan[i][lang]
                begin,end=cuts[i:i+2];dur=end-begin
                quiz=c.get('quiz',{}).get(str(i+1))
                lines=meta['lines'];parts=len(lines)
                pause_at=min(parts,quiz[li+1]) if quiz else 0
                # Regularize syllable-heavy lines less than ordinary prose.
                native=np.array([k/meta['rate'] for _,k in lines])
                goal=np.array([max(1.0,(sum(any(c.isalnum() for c in w) for w in t.split())+.22*t.count(',')+.28*t.endswith('?'))*60/(152 if lang=='en' else 142)) for t,_ in lines])
                preferred=native*.40+goal*.60
                available=dur-(2.15 if quiz else 0)-.69
                sec=np.clip(preferred.sum(),available-.51*(parts-1),available-.28*(parts-1))
                if natural/sec>1.24:raise ValueError(('too dense',i+1,lang,natural/sec))
                maxrate=np.minimum(1.24,native/(goal*.886))
                maxrate=np.maximum(maxrate,.80)
                if sum(native/maxrate)>sec:
                    sec=min(available-.20*(parts-1),sum(native/maxrate))
                    maxrate=np.minimum(1.24,maxrate*max(1,sum(native/maxrate)/sec))
                lo,hi=.2,3.
                for _ in range(36):
                    scale=(lo+hi)/2
                    speeds=np.clip(native/(preferred*scale),.80,maxrate)
                    if sum(native/speeds)<sec:lo=scale
                    else:hi=scale
                rates.extend(speeds)
                times[i]['speeds_'+lang]=[round(float(u),4) for u in speeds]
                p=Path('cache')/(key+'.wav')
                with wave.open(str(p)) as f:raw=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2');assert len(raw)==sum(x[1] for x in lines)
                sections=[];o=0
                for text,k in lines:
                    sections.append(raw[o:o+k]);o+=k
                # One media process per scene. Filter each utterance in isolation to keep cue boundaries.
                cmd=ff(['-f','s16le','-ar',meta['rate'],'-ac','1','-i','-'])
                padded=np.concatenate([np.pad(t,(0,round(meta['rate']*.05))) for t in sections])
                tmp=Path(os.environ.get('TMPDIR','/tmp'))/('utterance-'+str(os.getpid()))
                o=0;graph=[];paths=[]
                for j,u in enumerate(sections):
                    z=o+len(u)+round(meta['rate']*.05)
                    # Preserve the voice's pitch contour. Ease sentence-to-sentence level jumps.
                    v=u.astype(float)/32768
                    active=v[np.abs(v)>.012]
                    db=20*math.log10(np.sqrt(np.mean(active**2)))
                    gain=min(2.4,max(-2.4,(-18-db)*.68))
                    speed=speeds[j]
                    graph.append(f'[0:a]atrim=start_sample={o}:end_sample={z},asetpts=PTS-STARTPTS,volume=-3dB,atempo={speed:.6f},aresample={F},equalizer=f=310:t=q:w=1:g={-2.0 if lang=="en" else -.4},highshelf=f=4100:g={-2.4 if lang=="fr" else 0},volume={gain:.3f}dB[r{j}]');o=z
                    paths.append(tmp.with_suffix('.'+str(j)))
                cmd+=['-filter_complex_threads','1','-filter_complex',';'.join(graph)]
                for j,path in enumerate(paths):cmd+=['-map',f'[r{j}]','-f','s16le',str(path)]
                subprocess.run(cmd,input=padded.tobytes(),check=True)
                chunks=[]
                for p in paths:
                    x=np.frombuffer(p.read_bytes(),dtype='<i2');p.unlink()
                    assert len(x)>F*.2 and max(np.abs(x.astype('i4')))>900
                    chunks.append(soften(x,lang))
                count=round(dur*F);spoke=sum(map(len,chunks));tot+=spoke
                gap=(count-spoke)/F
                if gap<.22 or gap>dur*.51:raise ValueError(('pause budget',i+1,lang,dur,gap))
                start=.19;final=.29;extra=min(2.15,gap*.72) if quiz else 0.
                slack=max(0,gap-start-final-extra)
                between=slack/(max(0,parts-1)+.57)
                gaps=breaths(lines,between,pause_at)+[0.]
                cursor=round((start+.10*between)*F)
                scene=np.zeros(count,dtype='<i2')
                tm=times[i];tm[lang]=[]
                draft=[]
                for j,(line,k) in enumerate(lines):
                    buf=chunks[j];good=np.flatnonzero(abs(buf.astype('i4'))>140)
                    assert len(good)>100 and cursor+len(buf)<=count
                    scene[cursor:cursor+len(buf)]=buf
                    left=cursor/F;right=(cursor+len(buf))/F
                    tm[lang].append([round(left,3),round(right,3)])
                    blocks=split(line);den=sum(map(len,blocks));y=0
                    extra_sub=.19 if j==parts-1 else min(.35,gaps[j]*.74)
                    stop=min(dur-.03,right+extra_sub)
                    for block in blocks:
                        a=left+(stop-left)*y/den;y+=len(block);b=left+(stop-left)*y/den
                        draft.append([a,b,block])
                    cursor+=len(buf)+round(gaps[j]*F)
                    if pause_at==j+1:
                        tm['answer_'+lang]=round(min(dur-.95,right+extra+gaps[j]*.15),3)
                        cursor+=round(extra*F)
                # Caption readability without crossing a cut. Let longer cues borrow unused space.
                mins=[max(.50,len(x[2])/19.35) for x in draft]
                bound=dur-.02
                top=[0]*len(mins)
                for j in reversed(range(len(mins))):
                    top[j]=bound-mins[j]
                    bound=top[j]
                assert top[0]>=0
                prev=0
                for j,(a,b,block) in enumerate(draft):
                    u=max(prev,min(a,top[j]))
                    edge=top[j+1] if j+1<len(top) else dur-.02
                    v=min(edge,max(b,u+mins[j]))
                    prev=v
                    assert abs(a-u)<1.07 and abs(v-b)<1.07,(i,lang,a,b,u,v,block)
                    cues.append(f'{len(cues)+1}\n{stamp(begin+u,True)} --> {stamp(begin+v,True)}\n{block}\n')
                if c['slot']=='class-2027-01-13':
                    tm['cue_'+lang]=bool(foley(scene,tm,lang))
                out.write(scene.tobytes());offset+=count
                if (i+1)%10==0:print(lang,i+1,'of',n,flush=True)
        assert offset==F*c['duration']
        (dst/(lang+'.srt')).write_text('\n'.join(cues)+'\n',encoding='utf8')
        wav=dst/(lang+'.wav')
        # Stable voice mix, true-peak limiter and exact 48 kHz duration.
        subprocess.run(ff(['-f','s16le','-ar',F,'-ac',1,'-i',pcm,'-af','highpass=f=65,loudnorm=I=-17.5:LRA=7:TP=-3.0,aresample=48000,alimiter=limit=0.64:attack=6:release=92:level=0:latency=1,apad,atrim=end_sample='+str(c['duration']*48000),'-c:a','pcm_s16le','-ar',48000,wav]),check=True)
        with wave.open(str(wav)) as f:assert f.getnframes()==c['duration']*48000
        pcm.unlink()
        transport=dst/(lang+'.opus')

        print(lang,'tempo',min(rates),max(rates),'recorded',round(tot/F,2),'cues',len(cues),flush=True)
    (dst/'timing.json').write_text(json.dumps(times,separators=(',',':')))
    for lang in [1,2]:
        (dst/('chapters-'+['','en','fr'][lang]+'.txt')).write_text('\n'.join(stamp(math.floor(cuts[j[0]-1]))+' '+j[lang] for j in c['chapters'])+'\n',encoding='utf8')
    manifest={f.name:sha(f.read_bytes()) for f in dst.iterdir() if f.is_file()}
    manifest['story']=sha(Path(c['story']).read_bytes());manifest['config']=sha(Path(config).read_bytes())
    (dst/'sound.json').write_text(json.dumps(manifest,indent=2))
    print('ALIGNED',n,c['duration'],flush=True)

if __name__=='__main__':
    import time
    for name in ['lesson.json','course.json']:
        data=Path('/job',name).read_bytes()
        dest=Path(name)
        if dest.exists():assert dest.read_bytes()==data
        else:dest.write_bytes(data)
    dst=Path('mix')
    if dst.exists():
        manifest=js(dst/'sound.json')
        assert manifest['story']==sha(Path('lesson.json').read_bytes())
        assert all(sha((dst/f).read_bytes())==expected for f,expected in manifest.items() if f not in ('story','config'))
        print('Reusing verified sound')
    else:
        stage=Path('draft-'+str(time.time_ns()))
        make('course.json',stage)
        stage.rename(dst)
