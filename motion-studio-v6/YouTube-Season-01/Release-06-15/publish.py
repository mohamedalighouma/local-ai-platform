"""One-time public transfer of finished Season 01 English episodes. No posting schedule."""
import os, json, time, sys, re, hashlib, subprocess, datetime, urllib.parse, socket, http.client, urllib.error
from pathlib import Path
import yt_direct as d
d.write=lambda *a:None  # refresh only in memory. Publisher configuration is read-only.
OUT=Path('/out')
source=Path('/english')
expected=os.environ["YOUTUBE_CHANNEL_ID"]
episodes={
 "10": [
  "CrashLoopBackOff Lab",
  "The Lighthouse That Forgot Its Name",
  "A lighthouse keeper keeps waking up in the same minute. The only clue is a message left by the last keeper.",
  "Investigate CrashLoopBackOff in a practice environment. Read the previous container log, check the missing setting and decide what evidence would prove the fix worked.",
  "CrashLoopBackOff,Kubernetes troubleshooting,container logs"
 ],
 "11": [
  "Kubernetes Security and RBAC",
  "The Key That Opened Too Much",
  "Pip has a key that opens every door in Cluster City. Which doors should an investigator actually be able to open?",
  "Follow a ServiceAccount through Roles and bindings. Test access to Pod logs, protect Secrets and decide whether an instruction found in a log can be trusted.",
  "RBAC,ServiceAccount,Kubernetes security,least privilege"
 ],
 "12": [
  "GitOps and Controlled Self-Healing",
  "The Bridge That Built Itself",
  "The bridge repairs itself beautifully. There is just one problem. It keeps fixing the wrong span.",
  "Read the Git diff, agree on a rollback trigger and watch what happens when the sync turns green. The crew still has to prove that passengers can cross safely.",
  "GitOps,self-healing,rollback,incident response"
 ],
 "13": [
  "Private AI and FinOps",
  "The Pearl Tax",
  "A bargain ferry charges by the word. The crew has one pocket of pearls and a cargo of messages that must stay private.",
  "Compare input and output tokens, fixed costs and cost per successful case. Choose where to run a workload without sending private data across the harbor. The prices are fictional examples.",
  "FinOps,private AI,token costs,local models"
 ],
 "14": [
  "Platform Engineering and Backstage",
  "The Build-a-District Fair",
  "The new district wins applause on opening day. By the next morning, nobody can find the person responsible for keeping it running.",
  "Follow a Backstage template from form inputs to service ownership. Choose permissions, health signals and a handoff plan that will still work after the fair closes.",
  "Backstage,platform engineering,developer portal,software templates"
 ],
 "15": [
  "A 12-Week AI DevOps Roadmap",
  "The Last Light on the Map",
  "One light is still missing from the map. This time the crew is waiting for you to lead the rescue.",
  "Turn twelve weeks of experiments into a reproducible project. Connect local tools, observe a failure, test agent permissions and show a reviewer exactly where human judgment is needed.",
  "AI DevOps,learning roadmap,Kubernetes lab,AI agents"
 ],
 "06": [
  "n8n Workflow Orchestration",
  "The Echo Parade",
  "One alarm just ordered a hundred rescue boats. Can Pip stop the parade before the harbor runs out of water?",
  "Trace a webhook through an n8n workflow. Decide which alerts are duplicates, when a retry is safe and how to avoid sending a second rescue boat after a timeout.",
  "n8n,webhooks,workflow orchestration,idempotency"
 ],
 "07": [
  "Multi-Agent Systems and A2A",
  "The Relay at Pier Seven",
  "Three agents are passing a soaking wet note down Pier Seven. The ink is disappearing, and nobody knows who owns the next decision.",
  "Compare A2A with MCP. Follow the evidence from one agent to the next and decide what belongs in a handoff before a human reviewer takes over.",
  "A2A,multi-agent systems,MCP,AI agents"
 ],
 "08": [
  "LangGraph and Agent Control",
  "The Staircase That Eats Tuesdays",
  "The crew has a ticket for Wednesday. Every wrong turn on the staircase sends them back to Tuesday.",
  "Use LangGraph to map a loop, set a tool budget and design a way out. What should happen when an agent resumes from a checkpoint after a human review?",
  "LangGraph,AI agents,checkpoints,human in the loop"
 ],
 "09": [
  "Observability and Incident Detection",
  "A Bell Without a Sound",
  "The warning tower has gone quiet. Is the harbor safe, or did the alarm fail before anyone could hear it?",
  "Trace a signal from metrics to notification routing. Check the silence matchers, send a test message and compare Kubernetes events with previous container logs.",
  "observability,incident detection,Prometheus,Alertmanager"
 ]
}
episodes=dict(sorted(episodes.items()))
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
 title=f'{topic} | {name} | The Kubernetes Adventures {k}'
 file=source/('Module-'+k)/('Module-'+k+'.mp4')
 if k=='03':
  file=Path('/three.mp4')
  sha='97b04c66ae36bcf04ab2df807b9934ea27e595d12106d2d869e2a97f674e4694'
  check(sha in Path('/special/QA.md').read_text(encoding='utf-8-sig') and file.stat().st_size==454319494,'03 approval')
 else:
  proof=load(file.parent/'QA-PASS.json')
  sub=file.parent/('Module-'+k+'.en.srt')
  check(filehash(sub)==proof['files'][sub.name]['sha256'],'subtitle source '+k)
  check(k in load(source/'queue.json')['completed'],'release record')
  check(proof['id']==k and proof['episode']==name and proof['pass'] and proof['duration']==1800 and proof['language']=='eng' and proof['fullDecode'] and proof['frames']==21900 and proof['quizCount']==8 and proof['interaction']['ok'] and proof['interaction']['score']=='8 / 8','verification')
  sha=proof['files'][file.name]['sha256']
  check(file.stat().st_size==proof['files'][file.name]['size'],'length')
 check(filehash(file)==sha,'digest '+k)
 p=load(OUT/(k+'-probe.json'))
 v,a,s=p['streams'][:3]
 check((v.get('width'),v.get('height'),int(v['nb_frames']))==(1920,1080,21900) and a['tags']['language']=='eng' and s['tags']['language']=='eng','track identities')
 check(all(float(x['duration'])==1800 for x in [v,a,p['format']]),'30 minutes')
 ch=p['chapters']
 check([float(c['start_time']) for c in ch]==[0,35,255,475,695,915,1135,1355,1575],'chapter clock')
 cues=[]
 for c in ch:
  t=int(float(c['start_time']))
  cues.append(f"{t//60:02d}:{t%60:02d} "+c['tags']['title'])
 notes='\n'.join(cues)
 description=(hook+'\n\n'+about+'\n\nPause at each of the eight questions and choose A or B before the crew reveals the answer.\n\nChapters\n'+notes+'\n\nThe Kubernetes Adventures - Journey into the AI Cluster\nSeason 01 | Module '+k+' | English\nCreated by Mohamed Ali Ghouma\n\nThis animated story uses a fictional practice environment and AI-generated character voices.\n\n#Kubernetes #DevOps #AI')
 check(len(title)<=100 and len(description.encode())<5000 and not set('<>').intersection(title+description),'metadata size')
 snippet=dict(title=title,description=description,defaultLanguage='en',defaultAudioLanguage='en',categoryId='27',tags=['Kubernetes','DevOps','The Kubernetes Adventures','Mohamed Ali Ghouma']+extra.split(','))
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
def run():
 t=d.access();listing=channel(t)
 ids={k:load(OUT/(k+'.json'))['videoId'] for k in episodes if (OUT/(k+'.json')).exists()}
 if sys.argv[1]=='inspect':
  if ids:audit(ids,t)
  return
 check(sys.argv[1] in ('preflight','upload'),'mode')
 rows=catalogue(t,listing);say('Existing',len(rows))
 pl=d.api(t,'playlists',{'id':os.environ['PLAYLIST_SEASON'],'part':'snippet,status'})['items'][0]
 check(pl['snippet']['channelId']==expected and pl['status']['privacyStatus']=='public','playlist')
 check([i for x,y,i in catalogue(t,os.environ['PLAYLIST_SEASON'])][:5]==os.environ['EXPECTED_FIRST_FIVE'].split(','),'wrong playlist')
 files={}
 for k in episodes:
  f,sha,b=getmeta(k);files[k]=(f,sha,b);title=b['snippet']['title']
  save(OUT/(k+'-metadata.json'),b)
  matches=[vid for x,y,vid in rows if episodes[k][1].lower() in x.lower() or ('Season 01 | Module '+k+' | English') in y or ('module-'+k+'.mp4') in x.lower() or ('the kubernetes adventures '+k) in x.lower()]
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