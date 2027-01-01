"""V3 · One bilingual master and optional local publishing components. Fully offline."""
import json,re,sys,subprocess,shutil,time,tempfile,os
from pathlib import Path
from render import read,sha,load,probe,checkpoint,FPS
if not shutil.which('ffprobe'):
    from atoms import probe
def check(ok,why):
    if not ok: raise ValueError(why)
def run(*a):
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-n',*list(map(str,a))],check=True)
def esc(t):
    return re.sub(r'([\\;=#])',r'\\\1',t.replace('\n',' '))
def ms(stamp):
    h,m,s,frac=map(int,re.split('[:,]',stamp));return ((h*60+m)*60+s)*1000+frac
def captions(p,duration):
    body=p.read_text(encoding='utf8').strip().split('\n\n')
    end=0
    for i,cue in enumerate(body,1):
        seq,clock,*lines=cue.splitlines()
        a,b=[ms(t) for t in clock.split(' --> ')]
        check(int(seq)==i and end<=a<b<=duration*1000 and 1<=len(lines)<=2 and all(0<len(x)<=42 for x in lines),'subtitle %s %d'%(p,i))
        end=b
    return len(body)
def verify(movie,seconds,starts):
    specs=probe(movie)
    streams=specs['streams'];v=[s for s in streams if s['codec_type']=='video']
    check(len(v)==1 and (v[0]['width'],v[0]['height'],v[0]['codec_name'])==(1920,1080,'h264'),'picture')
    check(int(v[0]['nb_frames'])==seconds*FPS and abs(float(v[0]['duration'])-seconds)<.0001,'frame clock')
    for kind in ['audio','subtitle']:
        items=[s for s in streams if s['codec_type']==kind]
        check([s['tags']['language'] for s in items]==['eng','fra'],kind)
        if kind=='audio':
            check(all(abs(float(s['duration'])-seconds)<.03 and abs(float(s['start_time']))<.03 and int(s['sample_rate'])==48000 for s in items),'audio sync')
            check([s['disposition']['default'] for s in items]==[1,0],'default track')
    check(abs(float(specs['format']['duration'])-seconds)<.03,'container duration')
    ch=specs['chapters']
    check(len(ch)==len(starts) and all(abs(float(z['start_time'])-t)<.001 for z,t in zip(ch,starts)),'chapter clock')
    print('DECODE begin',movie.name,flush=True)
    run('-threads','2','-i',movie,'-map','0:v:0','-map','0:a','-threads','2','-f','null','-')
    print('DECODE OK',seconds,'seconds,',seconds*FPS,'frames,',len(starts),'chapters, EN + FR',flush=True)
    return {'seconds':seconds,'frames':seconds*FPS,'chapters':len(ch),'audio':['eng','fra'],'subtitles':['eng','fra'],'width':1920,'height':1080,'full_decode':'pass','sha256':sha(movie)}
def finish(cfg,dst,out,slug):
    check(re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{1,63}',slug),'use a short filename')
    c,story,times,ranges,key=load(cfg,dst);seconds=c['duration'];meta=read(dst/'sound.json')
    movie=out/(slug+'-EN-FR.mp4')
    receipt=movie.with_suffix('.json')
    starts=[times[a]['begin'] for a,b in ranges]
    files=['ffconcat version 1.0'];chapters=[';FFMETADATA1']
    langs=['en','fr'];src=[];counts={}
    for lang in langs:
        p=dst/(lang+'.wav')
        if not p.exists():p=dst/(lang+'.opus')
        check(sha(p)==meta[p.name],p.name)
        src.append(p);counts[lang]=captions(dst/(lang+'.srt'),seconds)
    for h,(a,b) in enumerate(ranges,1):
        p=out/'chapters'/('%02d.mp4'%h)
        end=times[b-1]['end'];start=times[a]['begin']
        check(checkpoint(p,key,round((end-start)*FPS)),'missing chapter %d'%h)
        files+=['file chapters/'+p.name,'duration %.6f'%(end-start)]
        chapters+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(start*1000)),'END='+str(round(end*1000)),'title='+esc(c['chapters'][h-1][1])]
    if receipt.exists():
        rec=read(receipt)
        check(rec['sha256']==sha(movie) and rec['key']==key,'output identity changed')
        check(all((out/k).is_file() and sha(out/k)==v for k,v in rec.get('components',{}).items()),'component changed')
        print('VERIFIED existing',movie)
        return
    check(not movie.exists(),'Unregistered output exists. Preserve it and select a fresh folder.')
    token=str(time.time_ns())
    alist=out/(token+'.ffconcat');marks=out/(token+'.ffmeta')
    alist.write_text('\n'.join(files)+'\n');marks.write_text('\n'.join(chapters)+'\n',encoding='utf8')
    tmp=out/(slug+'-'+token+'.part.mp4')
    run('-f','concat','-safe','1','-i',alist,'-i',src[0],'-i',src[1],'-i',dst/'en.srt','-i',dst/'fr.srt','-f','ffmetadata','-i',marks,
        '-map','0:v:0','-map','1:a:0','-map','2:a:0','-map','3:s:0','-map','4:s:0','-map_chapters','5',
        '-metadata','title='+c['name']+' | '+c['subtitle'],'-metadata','artist='+c['creator'],
        '-metadata:s:a:0','language=eng','-metadata:s:a:1','language=fra','-metadata:s:a:0','handler_name=English','-metadata:s:a:1','handler_name=Français',
        '-metadata:s:s:0','language=eng','-metadata:s:s:1','language=fra','-metadata:s:s:0','handler_name=English','-metadata:s:s:1','handler_name=Français',
        '-disposition:a:0','default','-disposition:a:1','0','-disposition:s:0','0','-disposition:s:1','0',
        '-c:v','copy','-video_track_timescale','12000','-c:a','aac','-b:a','112k','-ac','1','-ar','48000','-threads','2','-c:s','mov_text','-movflags','+faststart',tmp)
    rec=verify(tmp,seconds,starts)
    for idx,lang in enumerate(langs):
        got=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',tmp,'-map','0:s:'+str(idx),'-c:s','srt','-f','srt','-'],text=True,encoding='utf8')
        check(got.strip()==(dst/(lang+'.srt')).read_text(encoding='utf8').strip(),'caption round trip '+lang)
    rec.update(key=key,inputs=[p.name for p in src],captions=counts,scenes=len(story),quiz_count=len(c.get('quiz',{})),chapter_starts=starts)
    if src[1].suffix=='.wav':
        # The original French WAV stays in the mix folder. No second upload.
        components=out/('upload-'+slug)
        check(not components.exists(),'component folder already exists')
        draft=out/('private-'+token);draft.mkdir()
        en=draft/(slug+'-EN.mp4')
        run('-i',tmp,'-map','0:v:0','-map','0:a:0','-c','copy','-map_chapters','-1','-movflags','+faststart',en)
        info=probe(en)
        check(len(info['streams'])==2 and abs(float(info['format']['duration'])-seconds)<.03,'English-only export')
        for p in [src[1],dst/'en.srt',dst/'fr.srt',dst/'chapters-fr.txt',dst/'chapters-en.txt']:
            shutil.copyfile(p,draft/p.name)
            check(sha(draft/p.name)==meta[p.name],p.name)
        draft.rename(components)
        rec['components']={str(p.relative_to(out)):sha(p) for p in components.iterdir()}
    tmp.rename(movie)
    with receipt.open('x') as f:json.dump(rec,f,indent=2)
    print('VERIFIED',movie,rec['sha256'],counts,flush=True)
if __name__=='__main__':finish(sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4])
