"""V3. Match measured sentence recordings to one shared scene clock. No repeated samples."""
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
        lengths.append(max(z[2] for z in part.values())+(.6 if r['kind']=='code' else 0)+(2.4 if quiz else 0)+1.4)
        plan.append(part)
    cuts=[0]+[round(sum(lengths[:j])/sum(lengths)*c['duration']*4)/4 for j in range(1,n+1)]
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
                sec=max(.45,dur-(2.3 if quiz else 0)-.7-.58*(parts-1))
                speed=max(.827,natural/sec)
                if speed>1.17:raise ValueError(('too dense',i+1,lang,speed))
                rates.append(speed)
                p=Path('cache')/(key+'.wav')
                with wave.open(str(p)) as f:raw=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2');assert len(raw)==sum(x[1] for x in lines)
                sections=[];o=0
                for text,k in lines:
                    sections.append(raw[o:o+k]);o+=k
                # One media process per scene. Filter each utterance in isolation to keep cue boundaries.
                cmd=ff(['-f','s16le','-ar',meta['rate'],'-ac','1','-i','-'])
                padded=np.concatenate([np.pad(t,(0,round(meta['rate']*.05))) for t in sections])
                tmp=dst/'utterance'
                o=0;graph=[];paths=[]
                for j,u in enumerate(sections):
                    z=o+len(u)+round(meta['rate']*.05)
                    graph.append(f'[0:a]atrim=start_sample={o}:end_sample={z},asetpts=PTS-STARTPTS,atempo={speed:.6f},aresample={F}[r{j}]');o=z
                    paths.append(tmp.with_suffix('.'+str(j)))
                cmd+=['-filter_complex_threads','1','-filter_complex',';'.join(graph)]
                for j,path in enumerate(paths):cmd+=['-map',f'[r{j}]','-f','s16le',str(path)]
                subprocess.run(cmd,input=padded.tobytes(),check=True)
                chunks=[]
                for p in paths:
                    x=np.frombuffer(p.read_bytes(),dtype='<i2');p.unlink()
                    assert len(x)>F*.2 and max(np.abs(x.astype('i4')))>900
                    chunks.append(x)
                count=round(dur*F);spoke=sum(map(len,chunks));tot+=spoke
                gap=(count-spoke)/F
                if gap<.22 or gap>dur*.51:raise ValueError(('pause budget',i+1,lang,dur,gap))
                start=.19;final=.29;extra=min(2.4,gap*.78) if quiz else 0.
                slack=max(0,gap-start-final-extra)
                between=slack/(max(0,parts-1)+.57)
                cursor=round((start+.10*between)*F)
                scene=np.zeros(count,dtype='<i2')
                tm=times[i];tm[lang]=[]
                for j,(line,k) in enumerate(lines):
                    buf=chunks[j];good=np.flatnonzero(abs(buf.astype('i4'))>140)
                    assert len(good)>100 and cursor+len(buf)<=count
                    scene[cursor:cursor+len(buf)]=buf
                    left=cursor/F;right=(cursor+len(buf))/F
                    tm[lang].append([round(left,3),round(right,3)])
                    blocks=split(line);den=sum(map(len,blocks));y=0
                    extra_sub=.18 if j==parts-1 else min(.23,between*.5)
                    stop=min(dur-.03,right+extra_sub)
                    for block in blocks:
                        a=left+(stop-left)*y/den;y+=len(block);b=left+(stop-left)*y/den
                        cues.append(f'{len(cues)+1}\n{stamp(begin+a,True)} --> {stamp(begin+b,True)}\n{block}\n')
                    cursor+=len(buf)+round(between*F)
                    if pause_at==j+1:
                        tm['answer_'+lang]=round(min(dur-.95,right+extra+.04),3)
                        cursor+=round(extra*F)
                out.write(scene.tobytes());offset+=count
                if (i+1)%10==0:print(lang,i+1,'of',n,flush=True)
        assert offset==F*c['duration']
        (dst/(lang+'.srt')).write_text('\n'.join(cues)+'\n',encoding='utf8')
        wav=dst/(lang+'.wav')
        # Stable voice mix, true-peak limiter and exact 48 kHz duration.
        subprocess.run(ff(['-f','s16le','-ar',F,'-ac',1,'-i',pcm,'-af','highpass=f=58,loudnorm=I=-16:LRA=9:TP=-2,aresample=48000,apad,atrim=end_sample='+str(c['duration']*48000),'-c:a','pcm_s16le','-ar',48000,wav]),check=True)
        with wave.open(str(wav)) as f:assert f.getnframes()==c['duration']*48000
        pcm.unlink()
        transport=dst/(lang+'.opus')
        subprocess.run(ff(['-i',wav,'-c:a','libopus','-b:a','56k','-application','voip',transport]),check=True)
        print(lang,'tempo',min(rates),max(rates),'recorded',round(tot/F,2),'cues',len(cues),flush=True)
    (dst/'timing.json').write_text(json.dumps(times,separators=(',',':')))
    for lang in [1,2]:
        (dst/('chapters-'+['','en','fr'][lang]+'.txt')).write_text('\n'.join(stamp(math.floor(cuts[j[0]-1]))+' '+j[lang] for j in c['chapters'])+'\n',encoding='utf8')
    manifest={f.name:sha(f.read_bytes()) for f in dst.iterdir() if f.is_file()}
    manifest['story']=sha(Path(c['story']).read_bytes());manifest['config']=sha(Path(config).read_bytes())
    (dst/'sound.json').write_text(json.dumps(manifest,indent=2))
    print('ALIGNED',n,c['duration'],flush=True)
if __name__=='__main__':make(sys.argv[1],Path(sys.argv[2]))
