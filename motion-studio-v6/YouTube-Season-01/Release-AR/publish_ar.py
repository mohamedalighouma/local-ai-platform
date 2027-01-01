"""One-time public transfer of finished Season 01 Arabic episodes. No posting schedule."""
import os, json, time, sys, re, hashlib, subprocess, datetime, urllib.parse, socket, http.client, urllib.error
from pathlib import Path
import yt_direct as d
d.write=lambda *a:None  # refresh only in memory. Publisher configuration is read-only.
OUT=Path('/out')
source=Path('/arabic')
expected=os.environ["YOUTUBE_CHANNEL_ID"]
episodes={
 "01": [
  "Traditional vs. Agentic DevOps",
  "الخطوة الخامسة",
  "دقّ الجرس ست مرات وانطفأت فوانيس الميناء. هل فشلت ستة releases، أم أن المشكلة نفسها أطلقت ستة تنبيهات؟",
  "أمام لوما خمسة tool calls بصلاحية read-only. تتبّع الأدلة في الـ events والـ logs، وقرّر متى نترك المهمة للـ CI/CD pipeline ومتى نحتاج إلى قرار بشري.",
  "Agentic DevOps,CI/CD,AI agents"
 ],
 "02": [
  "Kubernetes for AI",
  "حي أضيق من اللازم",
  "حجز روبوت بحجم ليمونة حيًّا كاملًا، وحقيبته فارغة. أين ذهبت كل المساحة؟",
  "تتبّع رحلة الطلب من الـ Pod إلى الـ model server. اكتشف كيف يختار الـ Kubernetes scheduler مكان تشغيل الـ Pods، وما الذي يحدّد حاجة التطبيق إلى CPU أو GPU.",
  "Kubernetes scheduling,GPU,AI infrastructure"
 ],
 "03": [
  "Ollama vs. vLLM",
  "طابور تحت الأمواج",
  "ثلاثون رسالة عاجلة عالقة تحت الماء، والمدّ يرتفع. هل يستطيع الفريق فرزها في الوقت المناسب من دون كشف محتواها؟",
  "قارن بين Ollama وvLLM واكتشف كيف يؤثر الـ context والـ continuous batching في الـ latency والـ throughput. الأسعار والسباق أمثلة تعليمية خيالية.",
  "local models,Ollama,vLLM,AI inference"
 ]
}
def say(*s):
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),*s,flush=True)
def load(p):
 return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,o):
 tmp=p.with_suffix('.tmp')
 tmp.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
 tmp.replace(p)
def check(test,note):
 if not test:raise RuntimeError('check: '+note)
def filehash(f):
 h=hashlib.sha256()
 with f.open('rb') as r:
  for b in iter(lambda:r.read(1048576),b''):h.update(b)
 return h.hexdigest()
def getmeta(k):
 topic,name,hook,about,extra=episodes[k]
 title=f'مغامرات Kubernetes بالعربية | {k} | {name} | {topic}'
 file=source/('Module-'+k)/('Module-'+k+'-AR.mp4')
 proof=load(file.parent/'QA-PASS.json')
 sub=file.parent/('Module-'+k+'-AR.ar.srt')
 check(filehash(sub)==proof['files'][sub.name]['sha256'],'subtitle source '+k)
 q=load(source/'queue.json')
 check(q['locale']=='ar' and k in q['completed'],'release record')
 check(proof['id']==k and proof['episode']==name and proof['pass'] and proof['duration']==1800 and proof['language']=='ara' and proof['fullDecode'] and proof['frames']==21900 and proof['quizCount']==8 and proof['interaction']['ok'] and proof['interaction']['score']=='8 / 8','verification')
 sha=proof['files'][file.name]['sha256']
 check(file.stat().st_size==proof['files'][file.name]['size'],'length')
 check(filehash(file)==sha,'digest '+k)
 p=load(OUT/(k+'-probe.json'))
 v,a,s=p['streams'][:3]
 check((v.get('width'),v.get('height'),int(v['nb_frames']))==(1920,1080,21900) and a['tags']['language']=='ara' and s['tags']['language']=='ara','track identities')
 check(all(float(x['duration'])==1800 for x in [v,a,p['format']]),'30 minutes')
 ch=p['chapters']
 check([float(c['start_time']) for c in ch]==[0,35,255,475,695,915,1135,1355,1575],'chapter clock')
 cues=[]
 for c in ch:
  t=int(float(c['start_time']))
  cues.append(f"{t//60:02d}:{t%60:02d} "+c['tags']['title'])
 notes='\n'.join(cues)
 description=(hook+'\n\n'+about+'\n\nعند كل سؤال من الأسئلة الثمانية، أوقف الفيديو مؤقتًا واختر A أو B قبل أن يكشف الفريق الإجابة.\n\nفصول الحلقة\n'+notes+'\n\nمغامرات Kubernetes — رحلة إلى الـ AI Cluster\nالموسم الأول | الحلقة '+k+' | النسخة العربية\nإعداد Mohamed Ali Ghouma\n\nتدور القصة في بيئة تدريب خيالية. أُنتجت أصوات الشخصيات باستخدام الذكاء الاصطناعي.\n\n#Kubernetes #DevOps #AI')
 check(len(title)<=100 and len(description.encode())<5000 and not set('<>').intersection(title+description),'metadata size')
 snippet=dict(title=title,description=description,defaultLanguage='ar',defaultAudioLanguage='ar',categoryId='27',tags=['مغامرات Kubernetes','بالعربية','Kubernetes','DevOps','The Kubernetes Adventures','Mohamed Ali Ghouma']+extra.split(','))
 return file,sha,{'snippet':snippet,'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False,'containsSyntheticMedia':True}}
def channel(token):
 items=d.api(token,'channels',{'mine':'true','part':'snippet,status,contentDetails'})['items']
 check(len(items)==1 and items[0]['id']==expected==d.CHANNEL and items[0]['status'].get('longUploadsStatus')=='allowed','channel and long upload capability')
 return items[0]['contentDetails']['relatedPlaylists']['uploads']
def catalogue(token,listing):
 params={'playlistId':listing,'maxResults':50,'part':'snippet,contentDetails,status'}
 rows=[]
 while True:
  r=d.api(token,'playlistItems',params)
  for v in r.get('items',[]):
   rows.append((v['snippet']['title'],v['snippet'].get('description',''),v['contentDetails']['videoId']))
  if not r.get('nextPageToken'):break
  params['pageToken']=r['nextPageToken']
 return rows
def stats(t,v):
 r=d.api(t,'videos',{'id':v,'part':'snippet,status,contentDetails,processingDetails'})
 out={}
 for i in r.get('items',[]):
  sn=i['snippet'];st=i['status'];p=i.get('processingDetails',{});c=i.get('contentDetails',{})
  check(sn['channelId']==expected and st.get('privacyStatus')=='public' and not st.get('publishAt'),'channel or visibility mismatch')
  out[i['id']]=dict(title=sn['title'],public=True,status=st.get('uploadStatus'),processing=p.get('processingStatus'),reason=st.get('failureReason') or st.get('rejectionReason'),duration=c.get('duration'),resolution=c.get('definition'),captions=c.get('caption'),lang=sn.get('defaultAudioLanguage'))
 return out
def destination(t,b,f):
 url='https://youtube.googleapis.com/upload/youtube/v3/videos?'+urllib.parse.urlencode(dict(part='snippet,status',notifySubscribers='false',uploadType='resumable'))
 _,hd,_=d.safe_request(url,json.dumps(b).encode(),{'Authorization':'Bearer '+t,'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(f.stat().st_size),'X-Upload-Content-Type':'video/mp4'},'POST',timeout=90)
 u=next((v for k,v in hd.items() if k.lower()=='location'),'')
 parts=urllib.parse.urlsplit(u)
 check(parts.scheme=='https' and parts.hostname in ('youtube.googleapis.com','www.googleapis.com','upload.youtube.com','youtube.k8s.googleapis.com','upload.googleapis.com','youtube.uploads.google.com'),'upload destination')
 return u
def push(token,url,f,k):
 total=f.stat().st_size
 offset=0;last=0;retry=0;query=False
 with f.open('rb') as src:
  while True:
   if query:
    data=b'';rng='bytes */'+str(total)
   else:
    src.seek(offset);data=src.read(8*1024*1024)
    check(bool(data),'incomplete transfer')
    rng=f'bytes {offset}-{offset+len(data)-1}/{total}'
   try:
    code,h,b=d.safe_request(url,data,{'Authorization':'Bearer '+token,'Content-Type':'video/mp4','Content-Length':str(len(data)),'Content-Range':rng},'PUT',timeout=200)
   except (d.YouTubeHTTPError,TimeoutError,ConnectionError,urllib.error.URLError,http.client.HTTPException) as e:
    if isinstance(e,d.YouTubeHTTPError) and e.status not in (408,429,500,502,503,504):raise
    retry+=1
    if retry>5:raise
    say(k,'network interruption, checking same upload',retry);time.sleep(2**retry);query=True;continue
   if code in [200,201]:return json.loads(b)
   check(code==308,'resumable reply')
   accepted=next((v for x,v in h.items() if x.lower()=='range'),'')
   nxt=int(accepted.rsplit('-',1)[1])+1 if accepted else 0
   check(0<=nxt<=total,'accepted range')
   if nxt>offset:retry=0
   elif not query:retry+=1
   check(retry<=5,'stalled transfer')
   offset=nxt;query=offset==total
   pct=offset*100//total
   if pct>=last+10:
    last=pct;say(k,'progress',pct)
def audit(ids,token=None):
 if token is None:token=d.access();channel(token)
 videos=stats(token,','.join(ids.values()))
 for k,vid in ids.items():
  info=videos.get(vid,{})
  say(k,vid,info.get('status'),info.get('processing'),info.get('duration'),info.get('resolution'),'captions',info.get('captions'),'public',info.get('public'),info.get('reason') or '')
 save(OUT/'verified-status.json',videos)
 return videos
def name_match(k,x,y):
 return (episodes[k][1] in x or ('الموسم الأول | الحلقة '+k+' | النسخة العربية') in y or ('module-'+k+'-ar') in x.lower() or ('مغامرات Kubernetes بالعربية | '+k) in x)
def run():
 t=d.access();listing=channel(t)
 ids={k:load(OUT/(k+'.json'))['videoId'] for k in episodes if (OUT/(k+'.json')).exists()}
 if sys.argv[1]=='inspect':
  if ids:audit(ids,t)
  return
 check(sys.argv[1] in ('preflight','upload'),'mode')
 rows=catalogue(t,listing);say('Existing',len(rows))
 files={}
 for k in episodes:
  f,sha,b=getmeta(k);files[k]=(f,sha,b);title=b['snippet']['title']
  save(OUT/(k+'-metadata.json'),b)
  matches=[vid for x,y,vid in rows if name_match(k,x,y)]
  if k in ids:check(ids[k] in matches,'previous result '+k)
  else:check(not matches,'duplicate '+k)
  say(k,'ready',f.stat().st_size,title)
 if sys.argv[1]=='preflight':return
 for k,(f,sha,b) in files.items():
  if k in ids:continue
  t=d.access();channel(t)
  pending=OUT/(k+'.pending')
  with pending.open('x') as x:x.write(sha)
  say(k,'starting PUBLIC')
  try:u=destination(t,b,f)
  except d.YouTubeHTTPError as e:
   if e.status in [400,401,403,429]:pending.unlink()
   raise
  v=push(t,u,f,k)
  vid=v['id']
  check(re.fullmatch(r'[A-Za-z0-9_-]{11}',vid),'YouTube ID')
  save(OUT/(k+'.json'),{'videoId':vid,'sha256':sha,'title':b['snippet']['title'],'channel':expected,'privacy':v.get('status',{}).get('privacyStatus'),'bytes':f.stat().st_size,'createdUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()})
  pending.unlink();ids[k]=vid
  say(k,'received',vid)
  check(v['snippet']['channelId']==expected and v['status']['privacyStatus']=='public','public insert result')
  for attempt in range(5):
   st=stats(t,vid)
   if vid in st:break
   time.sleep(4)
  check(vid in st and st[vid]['title']==b['snippet']['title'],'remote metadata '+k)
  say(k,'checked',st[vid]['status'],st[vid]['processing'])
  check(st[vid]['status'] not in ['failed','rejected','deleted'],'rejected '+k)
 audit(ids)
if __name__=='__main__':
 try:run()
 except Exception as e:
  say('STOP',type(e).__name__,getattr(e,'status',0),str(e) if str(e).startswith('check: ') else getattr(e,'reason','') if isinstance(e,d.YouTubeHTTPError) else '',getattr(e,'filename',''))
  sys.exit(1)