import json,sqlite3,os,html,datetime as dt,hashlib,time,sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import yt_common as y
from buffer_api import Buffer,CHANNELS,CREATE,BlockRedirects
from urllib.request import Request,build_opener
from urllib.parse import urlencode,urlsplit
from zoneinfo import ZoneInfo
PARIS=ZoneInfo('Europe/Paris')
UTC=dt.timezone.utc
targets=('instagram','facebook','tiktok')
def check(ok):
 if not ok:raise ValueError('hold')
def open_db(path='/data/routes.db'):
 c=sqlite3.connect(path)
 c.row_factory=sqlite3.Row
 c.executescript("""create table if not exists slots(platform text,slot text,due text,sha text,title text,caption text,state text,remote text, primary key(platform,slot),unique(platform,due),unique(platform,sha),unique(platform,remote),unique(platform,caption));
 create table if not exists checks(task text primary key,checked text,result text);""")
 return c
def mirror(c):
 with sqlite3.connect('file:/ytstate/youtube.sqlite3?mode=ro',uri=True) as db:
  jobs=db.execute("select slot,due,hash,status,remote from jobs where kind='short'").fetchall()
 for k,d,h,state,r in jobs:
  old=c.execute("select due,sha from slots where platform='youtube' and slot=?",(k,)).fetchone()
  if not old:continue
  if old['sha']!=h:state+=' (different file hash)'
  if y.parse(old['due'])!=y.parse(d):state='receipt conflict'
  c.execute("update slots set state=?,remote=? where platform='youtube' and slot=?",(state,r or None,k))
 return dict(c.execute("select state,count(*) from slots where platform='youtube' group by state").fetchall())
def sync(c):
 posts=y.catalog()
 for s in y.plan():
  if s['kind']!='short':continue
  m=y.manifest(s,posts)
  check(m)
  for platform in (*targets,'youtube'):
   due=s['due'] if platform=='youtube' else y.zulu(dt.datetime.fromisoformat(s['date']+'T18:00').replace(tzinfo=PARIS).astimezone(UTC))
   caption=m['description'].replace('#Shorts','#Reels' if platform!='tiktok' else '#TechTok') if platform!='youtube' else m['description']
   check(len(caption)<=2200)
   state='existing publisher' if platform=='youtube' else 'staged'
   c.execute("insert into slots values(?,?,?,?,?,?,?,NULL) on conflict(platform,slot) do nothing",(platform,s['id'],due,m['sha256'],s['title'],caption,state))
   check(c.execute('select 1 from slots where platform=? and slot=? and due=? and sha=? and caption=?',(platform,s['id'],due,m['sha256'],caption)).fetchone())
 check(c.execute('select count(*) from slots').fetchone()[0]==1460)
 return mirror(c)
def tiktok_client(channel):
 b=Buffer()
 choices=[x for x in b.query(CHANNELS,org=b.org)['channels'] if x['service'].lower()=='tiktok' and x['id']==channel]
 check(len(choices)==1 and not any(choices[0][k] for k in ('isDisconnected','isLocked','isQueuePaused')))
 check(choices[0]['name'].strip().lower().lstrip('@')=='mohamdalighouma')
 b.channel=channel
 return b
def tt_send(b,row,path):
 due=y.parse(row['due'])
 assets=b.upload(path,row['title'],expected_digest=row['sha'])
 obj=dict(channelId=b.channel,text=row['caption'],assets=assets,mode='customScheduled',schedulingType='automatic',dueAt=row['due'],aiAssisted=True,needsApproval=False,metadata={'tiktok':{'isAiGenerated':True}})
 r=b.query(CREATE,input=obj)['createPost']
 check(r['__typename']=='PostActionSuccess' and r['post']['status'].lower()=='scheduled' and y.parse(r['post']['dueAt'])==due)
 return r['post']['id']
def meta_client(platform,account):
 check(account.isdigit())
 if platform=='facebook':check(account=='1504585592741902')
 token=Path('/data/'+platform+'.token').read_text().strip()
 version=os.environ['META_VERSION']
 check(version.startswith('v') and version[1:].replace('.','').isdigit())
 def api(endpoint,params=None,raw=None):
  url='https://graph.facebook.com/'+version+'/'+endpoint
  headers={'Authorization':'Bearer '+token}
  data=urlencode(params).encode() if params is not None else None
  if raw:
   check(urlsplit(endpoint).hostname=='rupload.facebook.com' and endpoint.startswith('https://'))
   url=endpoint
   data=raw.read_bytes()
   headers={'Authorization':'OAuth '+token,'offset':'0','file_size':str(len(data)),'Content-Type':'application/octet-stream'}
  with build_opener(BlockRedirects).open(Request(url,data=data,headers=headers),timeout=90) as f:return json.load(f)
 check(api(('me' if platform=='facebook' else account)+'?fields=id')['id']==account)
 if platform=='instagram':
  check(api(account+'?fields=username')['username'].lower()=='moha.medalighouma')
  check(api('1504585592741902?fields=instagram_business_account')['instagram_business_account']['id']==account)
 return api
def meta_send(api,row,path):
 if row['platform']=='facebook':
  r=api('me/video_reels',dict(upload_phase='start'))
  check(api(r['upload_url'],raw=path).get('success'))
  check(api('me/video_reels',dict(upload_phase='finish',video_id=r['video_id'],video_state='PUBLISHED',description=row['caption'])).get('success'))
  return r['video_id']
 r=api(os.environ['INSTAGRAM_ID']+'/media',dict(media_type='REELS',upload_type='resumable',caption=row['caption'],share_to_feed='true'))
 check(api(r['uri'],raw=path).get('success'))
 for _ in range(10):
  status=api(r['id']+'?fields=status_code')['status_code']
  if status=='FINISHED':return api(os.environ['INSTAGRAM_ID']+'/media_publish',dict(creation_id=r['id']))['id']
  check(status=='IN_PROGRESS')
  time.sleep(8)
 raise TimeoutError()
def send_once(c,row,send):
 with c:
  if not c.execute("update slots set state='uncertain' where platform=? and slot=? and state='staged' and not exists(select 1 from slots where platform=? and state='uncertain')",(row['platform'],row['slot'],row['platform'])).rowcount:return 'blocked'
 receipt=send()
 check(receipt)
 with c:c.execute("update slots set state=?,remote=? where platform=? and slot=?",({'tiktok':'scheduled','facebook':'submitted','instagram':'published'}[row['platform']],receipt,row['platform'],row['slot']))
 return 'receipt recorded'
def cycle(c,platform):
 check(platform in targets)
 account=os.getenv(platform.upper()+'_ID')
 if not account or os.getenv('CROSSPOST_'+platform.upper())!='live' or Path('/data/PAUSE').exists():return 'preview - connection and activation required'
 now=dt.datetime.now(UTC)
 tt=platform=='tiktok'
 rows=c.execute("select * from slots where platform=? and state='staged' order by due",(platform,))
 for row in rows:
  delta=(y.parse(row['due'])-now).total_seconds()
  if not (3600<delta<864000 if tt else -1800<delta<=0):continue
  s=next(x for x in y.plan() if x['id']==row['slot'])
  m=y.manifest(s,y.catalog())
  check(m and m['sha256']==row['sha'])
  path=y.MEDIA/(row['slot']+'.mp4')
  if tt:
   client=tiktok_client(account);queue=client.queue()
   if len(queue)>=10:return 'full'
   check(not any(y.parse(q['dueAt']).astimezone(PARIS).date()==y.parse(row['due']).astimezone(PARIS).date() or y.canonical(q['text'])==y.canonical(row['caption']) for q in queue))
  else:client=meta_client(platform,account)
  if Path('/data/PAUSE').exists():return 'paused'
  return send_once(c,row,lambda:(tt_send if tt else meta_send)(client,row,path))
 return 'no slot due'
def run(t):
 with open_db() as c:
  if t=='inventory':r=sync(c)
  elif t=='youtube':r=mirror(c)
  else:r=cycle(c,t)
  c.execute('insert or replace into checks values(?,?,?)',(t,dt.datetime.now(PARIS).isoformat(timespec='minutes'),json.dumps(r)))
  return r
class Handler(BaseHTTPRequestHandler):
 def do_POST(self):
  if self.server.server_port!=8071:return self.send_error(403)
  try:
   task=self.path.split('/')[-1]
   if self.path.startswith('/check/') and task in targets:
    with open_db() as c:
     n=c.execute('select count(distinct sha) from slots where platform=?',(task,)).fetchone()[0]
     check(n==365)
     result=dict(platform=task,assets=n,live=False)
   else:result=run(task)
   data=json.dumps(dict(result=result))
  except Exception as exc:return self.send_error(503,type(exc).__name__)
  self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(data.encode())
 def do_GET(self):
  with open_db() as c:
   page='<meta charset=utf-8><title>Motion • Video calendar</title><style>body{font:16px system-ui;color:#123046;margin:5%}td,th{padding:9px;border-bottom:1px solid #ccc;text-align:left}</style><h1>Motion 2027 · Video calendar</h1><p>Paris time · Staged videos have no platform reservation. YouTube runs separately. Creating and uncertain entries require reconciliation.</p>'
   for title,cols,q in [('Routes','Platform|Status|Videos','select platform,state,count(*) from slots group by platform,state'),('Last checks','Workflow|Checked|Result','select * from checks'),('Calendar','Platform|Time|Title|Status','select platform,due,title,state from slots order by due,platform')]:
    page+='<h2>'+title+'</h2><table><tr>'+''.join('<th>'+v+'</th>' for v in cols.split('|'))+'</tr>'
    for row in c.execute(q):
     cells=list(row)
     if title=='Calendar':cells[1]=y.parse(row[1]).astimezone(PARIS).strftime('%Y-%m-%d %H:%M')
     page+='<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in cells)+'</tr>'
    page+='</table>'
  self.send_response(200);self.send_header('Content-Type','text/html');self.end_headers();self.wfile.write(page.encode())
if __name__=='__main__':
 import threading
 threading.Thread(target=HTTPServer(('',8080),Handler).serve_forever,daemon=True).start()
 HTTPServer(('',8071),Handler).serve_forever()



