import csv,json,sys,time,sqlite3,re,urllib.parse,hashlib,datetime,os
from pathlib import Path
sys.path.insert(0,'/work/youtube')
import yt_direct as y
A=Path('/ai'); Q=A/'Channel-Programme-2027'; W=Path('/night'); S=Path('/ytstate')
J=W/'receipt.json'; state=json.loads(J.read_text()) if J.exists() else {'done':{},'blocked':{},'updates':{},'sessions':{}}
def save():
    p=J.with_suffix('.tmp');p.write_text(json.dumps(state,indent=2,ensure_ascii=False));p.replace(J)
def log(*a):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),*a,flush=True)
def get_live(t):
    ids=[]; p=None
    while True:
        params={'part':'contentDetails','playlistId':"UU"+y.CHANNEL[2:],'maxResults':50}
        if p:params['pageToken']=p
        r=y.api(t,'playlistItems',params);ids.extend(x['contentDetails']['videoId'] for x in r.get('items',[]));p=r.get('nextPageToken')
        if not p:break
    z=[]
    for i in range(0,len(ids),50):z+=y.api(t,'videos',{'part':'snippet,status,contentDetails','id':','.join(ids[i:i+50])}).get('items',[])
    return z
def norm(s):return re.sub(r'[^a-z0-9]','',s.casefold())
def limit(e):return getattr(e,'reason','') in ('uploadLimitExceeded','quotaExceeded','dailyLimitExceeded','dailyLimitExceededUnreg')
def insert(t,title,description,lang,file):
    body={'snippet':{'title':title[:100],'description':description[:4900],'categoryId':'27','defaultLanguage':lang,'defaultAudioLanguage':lang,'tags':['DevOps','Kubernetes','On-Call Lab','Mohamed Ali Ghouma']},'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False,'containsSyntheticMedia':True,'license':'youtube','embeddable':True}}
    url='https://youtube.googleapis.com/upload/youtube/v3/videos?'+urllib.parse.urlencode({'uploadType':'resumable','part':'snippet,status','notifySubscribers':'false'})
    _,h,_=y.safe_request(url,json.dumps(body).encode(),{'Authorization':'Bearer '+t,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(file.stat().st_size),'X-Upload-Content-Type':'video/mp4'})
    loc=next(v for k,v in h.items() if k.lower()=='location')
    if urllib.parse.urlsplit(loc).hostname not in ('youtube.googleapis.com','www.googleapis.com','upload.youtube.com'):raise RuntimeError('Unexpected session host')
    return loc
t=y.access();y.verify(t);live=get_live(t)
(W/'channel-at-restart.json').write_text(json.dumps([{'id':v['id'],'title':v['snippet']['title'],'privacy':v['status']['privacyStatus'],'publishAt':v['status'].get('publishAt')} for v in live],indent=2,ensure_ascii=False))
log('VERIFIED CHANNEL',len(live),'videos; public',sum(v['status']['privacyStatus']=='public' for v in live))
c=sqlite3.connect(S/'youtube.sqlite3',timeout=30)
known={x[0] for x in c.execute("select remote from jobs where kind='tutorial' and remote!=''")}
# Only existing project uploads: recorded calendar tutorials and specifically named series.
eligible=[v for v in live if v['id'] in known or re.search(r'The Kubernetes Adventures|Kubernetes Adventure|On.Call Lab|Agentic DevOps.*Module',v['snippet']['title'],re.I)]
for v in eligible:
    if v['status']['privacyStatus']=='public' or v['id'] in state['updates']:continue
    status={k:v['status'][k] for k in ('license','embeddable','publicStatsViewable','selfDeclaredMadeForKids','containsSyntheticMedia') if k in v['status']}
    status['privacyStatus']='public'
    try:
        _,_,b=y.safe_request(y.API+'videos?part=status',json.dumps({'id':v['id'],'status':status}).encode(),{'Authorization':'Bearer '+y.access(),'Content-Type':'application/json'},'PUT')
        result=json.loads(b);new=result.get('status',{}).get('privacyStatus');state['updates'][v['id']]=new;save();log('EXISTING',v['id'],new,v['snippet']['title'])
    except y.YouTubeHTTPError as e:
        log('EXISTING UPDATE BLOCKED',e)
        break
# Queue: completed, QA checked, horizontal releases; originals/alternate layouts omitted.
tasks=[]
meta={}
with (Q/'Script-Desk-2027-5min/Minis/Mini-1000.csv').open(encoding='utf-8-sig',errors='replace') as f:
    meta={r['id']:r for r in csv.DictReader(f)}
for batch in ('Motion-Studio-V5-M0001-M0050','Motion-Studio-V5-M0051-M0200-Credited'):
    root=Q/batch
    qa=json.loads((root/'QA/complete.json').read_text(encoding='utf-8-sig'))
    if qa.get('errors')!=0 or not qa.get('fullSet'):raise RuntimeError('Batch QA not complete')
    for f in sorted((root/'Output/YouTube').glob('M*.mp4')):
        m=re.fullmatch(r'(M\d+)-(EN|FR)',f.stem)
        if not m or f.stat().st_size<1000000:continue
        code,lg=m.groups();r=meta[code];lang=lg.lower();key=code+'-'+lg
        title=r['title_'+lg]
        headline=title+' | On-Call Lab '+code+' '+lg
        d=(title+'\n\n'+('Five-minute technical lesson by Mohamed Ali Ghouma. Practical DevOps and AI engineering scenarios; examples use simulated lab data.' if lg=='EN' else 'Leçon technique de cinq minutes par Mohamed Ali Ghouma. Scénarios pratiques DevOps et IA ; exemples de laboratoire simulés.')+'\n\n[On-Call-Lab:'+key+']')
        tasks.append((key,headline,d,lang,f,None,title))
# Prioritize new final episode if acquired locally.
for f in sorted((W/'incoming').glob('*.mp4')):
    if f.name=='The-Missing-Third-Pod.mp4':
        tasks.insert(0,('missing-third-pod','The Missing Third Pod | Kubernetes Readiness & Service Traffic','A technical investigation of Kubernetes readiness, Services, Deployments and failure domains. Mohamed Ali Ghouma.\n\n[On-Call-Lab:missing-third-pod]','en',f,None,'The Missing Third Pod'))
# Additional final episode releases; skip comparison, preview, raw chapters, older versions.
release=A/'Motion-Studio-v5.0'
extras=[
('E011-EN','Stop a Release Before the First Failed Request | On-Call Lab 011 EN','en',release/'Premiere/Episode-11-V5.0-EN-FR.mp4'),
('E011-FR','Bloquer une mise en production avant la première requête en échec | On-Call Lab 011 FR','fr',release/'Premiere/Episode-11-V5.0-FR.mp4'),
('E013-EN','Valid JSON, Wrong Release | On-Call Lab 013 EN','en',release/'Production-2027/exports/013/Credited/30-Minutes/EN-English-On-Call-Lab-013-30min.mp4'),
('E013-FR','Du JSON valide, mais la mauvaise version | On-Call Lab 013 FR','fr',release/'Production-2027/exports/013/Credited/30-Minutes/FR-Francais-On-Call-Lab-013-30min.mp4'),
('V6-E01-EN','The CrashLoopBackOff Mystery | Signal Flight | On-Call Lab','en',A/'Motion-Studio-v6.0/release/E01-The-CrashLoopBackOff-Mystery-Signal-Flight/E01-The-CrashLoopBackOff-Mystery-Signal-Flight.mp4')]
for key,title,lang,f in extras:
    if f.is_file() and f.stat().st_size>1000000:
        tasks.append((key,title,title+'\n\nTechnical lab episode by Mohamed Ali Ghouma.\n\n[On-Call-Lab:'+key+']',lang,f,None,title))
# Completed V4.x long-form cases: newest master of case 01, then unique cases 02-10.
for no in range(1,11):
    case=f'{no:02d}';v='Motion-Studio-v4.7' if no==1 else 'Motion-Studio-v4.3'
    root=A/v/'exports'/case;f=root/(case+'-EN-FR.mp4')
    if f.is_file() and (root/'qa.json').is_file() and (root/'course.json').is_file():
        course=json.loads((root/'course.json').read_text(encoding='utf-8-sig'))
        title=course['name']+' | On-Call Lab Case '+case+' (30 min)'
        desc=course.get('subtitle','')+'\n\nFull-length technical case study by Mohamed Ali Ghouma.\n\n[On-Call-Lab:V4-CASE-'+case+']'
        tasks.append(('V4-CASE-'+case,title,desc,'en',f,None,title))
root=A/'Motion-Studio-v4/exports/One-Wrong-Port';f=root/'One-Wrong-Port-EN-FR.mp4'
if f.is_file() and (root/'verified.json').is_file():
    tasks.append(('V4-WRONG-PORT','One Wrong Port | Kubernetes Service Troubleshooting','Why a healthy app refuses your request. Technical lesson by Mohamed Ali Ghouma.\n\n[On-Call-Lab:V4-WRONG-PORT]','en',f,None,'One Wrong Port | Kubernetes Service Troubleshooting'))
# The 260 standalone completed motion illustrations are separate presentations, not
# horizontal/vertical copies; publish as the original series after the narrated lessons.
motion=Path('/work/motion')
for row in json.loads((motion/'copy.json').read_text(encoding='utf-8-sig')):
    k=row.get('id');f=motion/(str(k)+'.mp4')
    if k and f.is_file() and f.stat().st_size>10000 and row.get('title'):
        key='MOTION-'+k
        title=row['title']+' | Kubernetes Motion'
        desc=row.get('caption','')+'\n\nMohamed Ali Ghouma.\nSources:\n'+'\n'.join(row.get('sources',[]))+'\n\n[On-Call-Lab:'+key+']'
        tasks.append((key,title,desc,'en',f,None,title))
# Shorts use existing manifest and calendar. Never claim jobs already in Buffer.
cal=json.loads((S/'rhythm-calendar.json').read_text(encoding='utf-8-sig'))
for s in cal:
    if s['kind']!='short':continue
    f=S/'rhythm-media'/(s['id']+'.mp4');mfile=f.with_suffix('.json')
    if not f.exists() or not mfile.exists():continue
    m=json.loads(mfile.read_text(encoding='utf-8-sig'))
    if not m.get('description') or not m.get('sha256'):continue
    tasks.append((s['id'],s['title'],m['description']+'\n\n[On-Call-Lab:'+s['id']+']','en',f,(s,m),s['title']))
# English editions before French; preserve distinct languages, and prioritize both sets before remaining alternate shorts.
tasks.sort(key=lambda x:(0 if x[0]=='missing-third-pod' else 0.5 if x[0].startswith(('E011','E013','V6-E01','V4-')) else 1 if x[0].endswith('-EN') else 2 if x[0].startswith('short-') else 4 if x[0].startswith('MOTION-') else 3,x[0]))
(W/'inventory.json').write_text(json.dumps([{'key':k,'title':t,'language':l,'bytes':f.stat().st_size} for k,t,d,l,f,s,a in tasks],indent=2,ensure_ascii=False))
log('QUEUE',len(tasks),'candidates')
resume_at=datetime.datetime.fromisoformat(state['next_retry_at']) if state.get('next_retry_at') else datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(minutes=30)
state['next_retry_at']=resume_at.isoformat();save();delay=max(0,(resume_at-datetime.datetime.now(datetime.timezone.utc)).total_seconds());log('Respecting repeated YouTube HTTP 429: waiting',int(delay),'seconds before next insert');time.sleep(delay)
rate_wait=1800
for key,title,desc,lang,file,short,base in tasks:
    if key in state['done'] or key in state['blocked']:continue
    matches=[v for v in live if '[On-Call-Lab:'+key+']' in v['snippet'].get('description','') or norm(v['snippet']['title'])==norm(title[:100]) or (not short and norm(v['snippet']['title'])==norm(base) and v['snippet'].get('defaultAudioLanguage',v['snippet'].get('defaultLanguage','en'))==lang)]
    if matches:
        state['done'][key]={'id':matches[0]['id'],'privacy':matches[0]['status']['privacyStatus'],'existing':True};save();continue
    if short:
        s,m=short
        row=c.execute('select status from jobs where slot=?',(key,)).fetchone()
        if row and row[0]!='night_pending':
            state['blocked'][key]='Existing publisher receipt: '+str(row[0]);save();continue
        if not row:
            try:
                c.execute('insert into jobs values (?,?,?,?,?,?,?,?,?)',(key,'short',s['due'],title,m['description'],m['sha256'],'night_pending','',''));c.commit()
            except sqlite3.IntegrityError:c.rollback();state['blocked'][key]='Concurrent publisher reserved';save();continue
        if hashlib.sha256(file.read_bytes()).hexdigest()!=m['sha256']:
            state['blocked'][key]='Manifest digest mismatch';save();continue
    while True:
        try:
            t=y.access()
            if key not in state['sessions']:
                loc=insert(t,title,desc,lang,file);state['sessions'][key]=loc;save()
            res=y.upload(t,state['sessions'][key],file)
            vid=res.get('id')
            if not vid:raise RuntimeError('Missing video ID after upload')
            state['done'][key]={'id':vid,'privacy':res.get('status',{}).get('privacyStatus','unknown')};state['sessions'].pop(key,None);save()
            v=y.stats(y.access(),vid)
            if v:state['done'][key]['privacy']=v[0]['status']['privacyStatus'];save();live+=v
            if short:
                c.execute("update jobs set status=?,remote=?,link=? where slot=? and status='night_pending'",('published' if state['done'][key]['privacy']=='public' else 'direct_uploaded',vid,'https://www.youtube.com/watch?v='+vid,key));c.commit()
            state.pop('next_retry_at',None);save();rate_wait=1800;log('UPLOADED',key,vid,state['done'][key]['privacy'],title)
            if state['done'][key]['privacy']!='public':log('WARNING publication restricted by YouTube')
            break
        except y.YouTubeHTTPError as e:
            log('API',key,e)
            if limit(e):
                log('PLATFORM LIMIT: pausing 24 hours, then retrying the same item');time.sleep(86400);continue
            if e.status==429 or getattr(e,'reason','') in ('rateLimitExceeded','userRateLimitExceeded'):
                state['next_retry_at']=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=rate_wait)).isoformat();save();log('RATE LIMIT: waiting',rate_wait,'seconds');time.sleep(rate_wait);rate_wait=min(rate_wait*2,86400);continue
            if e.status in (500,502,503,504):
                time.sleep(120);continue
            state['blocked'][key]=str(e);save()
            if e.status in (401,403):log('AUTH/PERMISSION BLOCK: stopping');sys.exit(2)
            break
        except (OSError,TimeoutError) as e:
            log('TRANSPORT ERROR; retrying saved session' if key in state['sessions'] else 'Uncertain session initialization; hold',key,type(e).__name__)
            if key in state['sessions']:time.sleep(120);continue
            state['blocked'][key]='Uncertain session initiation; check remotely before retry';save();break
        except Exception as e:
            state['blocked'][key]=type(e).__name__;save();log('HOLD',key,type(e).__name__);break
log('FINISHED',len(state['done']),len(state['blocked']))

