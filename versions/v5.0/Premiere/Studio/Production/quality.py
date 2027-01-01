"""Deterministic speech, subtitle and rendered picture checks."""
import json,re,subprocess
from pathlib import Path
import numpy as np
from complete import ms,verify
from voice import js
def need(test,msg):
    if not test:raise AssertionError(msg)
def validate(s):
    assert len(s)==75 and len(set(v['title'] for v in s))==75
    assert all(len(set(v[lang] for v in s))==75 for lang in ('fr','en'))
    assert all(len(v['items'])==3 and all(v[k] for k in ('title','take','en','fr','case')) for v in s)
def inspect_cues(raw,lang,rows,tm):
    groups=raw.strip().split('\n\n')
    scores=[]
    previous=0
    by_scene=[[] for _ in rows]
    for i,cue in enumerate(groups,1):
        seq,clock,*text=cue.splitlines()
        a,b=[ms(t)/1000 for t in clock.split(' --> ')]
        need(int(seq)==i and previous<=a<b and b-a>=.35,'caption clock')
        need(1<=len(text)<=2 and all(0<len(x)<=42 for x in text),'caption fit')
        slots=[idx for idx,t in enumerate(tm) if t['begin']<=a and b<=t['end']]
        need(len(slots)==1,'caption crosses a cut')
        by_scene[slots[0]]+=text
        scores.append(len(' '.join(text))/(b-a));previous=b
    for i,(texts,row) in enumerate(zip(by_scene,rows)):
        need(' '.join(' '.join(texts).split())==' '.join(row[lang].split()),f'caption differs from script {lang} {i+1}')
    return dict(cues=len(groups),peak_characters_per_second=round(max(scores),1),over_20_cps=sum(x>20 for x in scores))

def audio_stats(movie,tm):
    report={}
    for i,lang in enumerate(('en','fr')):
        pcm=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',movie,'-map',f'0:a:{i}','-ar','24000','-ac','1','-f','f32le','-'])
        vals=np.frombuffer(pcm,'<f4')
        need(abs(len(vals)/24000-tm[-1]['end'])<.04,'audio length')
        levels=[]
        for t in tm:
            for a,b in t[lang]:
                v=vals[round((t['begin']+a)*24000):round((t['begin']+b)*24000)]
                need(len(v)>300 and np.isfinite(v).all() and np.mean(v**2)>1e-6,'silent or missing narration')
                levels.append(round(10*np.log10(float(np.mean(v**2))),2))
        report[lang]=dict(sentences=len(levels),min_rms_dbfs=min(levels),sample_peak=round(float(np.max(abs(vals))),4))
        need(report[lang]['sample_peak']<.96,'decoded audio needs peak headroom')
        del vals,pcm
    return report

def media_test(movie,root):
    c,s,e=js('course.json'),js('lesson.json'),js('evidence.json')
    need(s==js(root/'lesson.json') and c==js(root/'course.json') and e==js(root/'evidence.json'),'evidence drift')
    tm=js(root/'timing.json');validate(s)
    need(len(tm)==len(s) and tm[0]['begin']==0 and tm[-1]['end']==c['duration'],'timeline')
    for i,z in enumerate(tm):
        need(z['type']==s[i]['kind'] and z['end']>z['begin'] and (not i or tm[i-1]['end']==z['begin']),'scene clock')
    for key,q in c['quiz'].items():
        t=tm[int(key)-1]
        for j,lang in enumerate(('en','fr')):
            before,after=t[lang][q[j+1]-1:q[j+1]+1]
            need(after[0]-before[1]>=1.6 and before[1]<t['answer_'+lang]<after[0]+.15,'quiz pause')
    timing={}
    for idx,lang in enumerate(('en','fr')):
        original=(root/(lang+'.srt')).read_text(encoding='utf8')
        extracted=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',movie,'-map',f'0:s:{idx}','-c:s','srt','-f','srt','-'],text=True,encoding='utf8')
        need(extracted.strip()==original.strip(),'muxed text')
        timing[lang]=inspect_cues(original,lang,s,tm)
    # Samples at two times per cut. Exact frames and full decode checked separately in complete.py.
    frames=[]
    for j,t in enumerate(tm):
        dif=[]
        for f in (.27,.86):
            at=t['begin']+(t['end']-t['begin'])*f
            raw=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-ss',str(at),'-i',movie,'-map','0:v:0','-frames:v','1','-vf','scale=192:108','-threads','1','-pix_fmt','gray','-f','rawvideo','-'])
            need(len(raw)==192*108,'missing picture')
            frame=np.frombuffer(raw,'u1').astype('f')
            need(float(frame.std())>13,'blank picture')
            dif.append(frame)
        need(float(np.mean(abs(dif[0]-dif[1])))>.10,'frozen sample')
        frames.append(round(float(np.mean(abs(dif[0]-dif[1]))),2))
    report=dict(captions=timing,audio=audio_stats(movie,tm),motion_sample_delta=frames,scope='Technical checks. Listen for pronunciation and review the editorial cut before publication.')
    print('QA',json.dumps(report,ensure_ascii=True))
    return report
