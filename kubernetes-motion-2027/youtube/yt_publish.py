"""Independent, idempotent YouTube scheduler; no LinkedIn mutations."""
import sys,time,sqlite3
from datetime import datetime,timezone,timedelta
from yt_common import *
import yt_direct as direct
sys.path.insert(0,"/app")
from buffer_api import Buffer,CREATE
CHANNEL_QUERY="""query Channels($org:OrganizationId!){channels(input:{organizationId:$org}){id service type serviceId displayName name isDisconnected isLocked isQueuePaused}}"""
class YoutubeBuffer(Buffer):
    def __init__(self):
        super().__init__()
        # Docker --env-file preserves dotenv quoting, unlike Compose.
        self.org=self.org.strip("\"'")
        self.headers["Authorization"]="Bearer "+self.headers["Authorization"][7:].strip("\"'")
    def verify(self):
        channels=self.query(CHANNEL_QUERY,org=self.org)["channels"]
        matches=[c for c in channels if c["service"].lower()=="youtube" and c["type"].lower()=="channel" and c["serviceId"]==direct.CHANNEL and (c["displayName"] or c["name"]) in ("dali","Mohamed Ali Ghouma DevOps Engineer","Mohamed Ali Ghouma | Kubernetes & DevOps")]
        if len(matches)!=1:raise RuntimeError("YouTube channel not uniquely verified")
        c=matches[0]
        if any(c[k] for k in ("isDisconnected","isLocked","isQueuePaused")):raise RuntimeError("YouTube Buffer channel unavailable")
        self.channel=c["id"]
    def create(self,s,m,assets):
        obj=dict(text=m["description"],channelId=self.channel,schedulingType="automatic",mode="customScheduled",dueAt=s["due"],aiAssisted=True,needsApproval=False,assets=assets,metadata={"youtube":{"title":s["title"],"type":"short","privacy":"public","categoryId":"27","madeForKids":False,"notifySubscribers":True,"license":"youtube","embeddable":True,"isAiGenerated":True}})
        r=self.query(CREATE,input=obj)["createPost"]
        if r.get("__typename")!="PostActionSuccess":raise RuntimeError("Buffer rejected or returned uncertain creation: "+str(r.get("message",""))[:180])
        return r["post"]
def dbopen():
    c=sqlite3.connect(STATE/"youtube.sqlite3",timeout=30)
    c.execute("create table if not exists jobs(slot text primary key, kind text, due text, title text, caption text, hash text, status text, remote text, link text)")
    c.commit();return c
def record(c,s,m,status,remote="",link=""):
    if status=="creating":
        c.execute("insert into jobs values (?,?,?,?,?,?,?,?,?)",(s["id"],s["kind"],s["due"],s["title"],m["description"],m["sha256"],status,remote,link));c.commit();return
    c.execute("insert into jobs values (?,?,?,?,?,?,?,?,?) on conflict(slot) do update set status=excluded.status, remote=excluded.remote, link=excluded.link",(s["id"],s["kind"],s["due"],s["title"],m["description"],m["sha256"],status,remote,link));c.commit()
def job(c,s):return c.execute("select status,remote,hash from jobs where slot=?",(s["id"],)).fetchone()
def equal_time(a,b):return abs((parse(a)-parse(b)).total_seconds())<2
def shorts(c,slots,posts):
    b=YoutubeBuffer();b.verify();q=b.queue()
    for s in slots:
        if s["kind"]!="short":continue
        # Never overwrite any existing receipt (including uncertain ones).
        if job(c,s):continue
        m=manifest(s,posts)
        if not m:continue
        if any(equal_time(x["dueAt"],s["due"]) or x["text"].strip()==m["description"].strip() for x in q):
            print("QUEUE COLLISION HOLD",s["id"],flush=True);continue
        if c.execute("select 1 from jobs where due=? or hash=? or title=?",(s["due"],m["sha256"],s["title"])).fetchone():continue
        if len(q)>=10:break
        if any(abs((parse(x["dueAt"])-parse(s["due"])).total_seconds())<86399 for x in q):continue
        if parse(s["due"])<=datetime.now(timezone.utc)+timedelta(minutes=5):continue
        assets=b.upload(MEDIA/(s["id"]+".mp4"),s["title"],expected_digest=m["sha256"])
        record(c,s,m,"creating")
        try:
            r=b.create(s,m,assets)
            if not r.get("id") or not equal_time(r["dueAt"],s["due"]) or r["status"].lower()!="scheduled":raise RuntimeError("Unexpected Buffer receipt")
            record(c,s,m,"scheduled",r["id"])
            q.append({"id":r["id"],"dueAt":r["dueAt"],"text":m["description"]})
            print("SHORT SCHEDULED",s["id"],r["id"],r["dueAt"],flush=True)
        except Exception as e:
            print("SHORT HOLD",s["id"],type(e).__name__,flush=True);break
    for slot,remote in c.execute("select slot,remote from jobs where kind='short' and status='scheduled' and due<?",(zulu(datetime.now(timezone.utc)),)).fetchall():
        try:
            r=b.stats(remote)
            if r.get("status","").lower() in ("sent","published") and r.get("externalLink"):
                c.execute("update jobs set status='published',link=? where slot=?",(r["externalLink"],slot));c.commit()
        except Exception:pass
def editorial_ready(s,m):
    # Existing manifest proof remains mandatory. Exact reviewed replacement text
    # is also required for chapters previously identified as unsuitable.
    if s['kind']!='tutorial':return True
    try:
        rules=json.loads((STATE/'rhythm-release-20261226'/'editorial-publish-rules.json').read_text(encoding='utf-8'))
        assert isinstance(rules,dict)
        required=rules.get(s['id'],{})
        assert isinstance(required,dict)
        return all(re.fullmatch(r'[0-9a-f]{64}',h) and fingerprint(m['scripts'][s['ids'].index(k)])==h for k,h in required.items())
    except (OSError,ValueError,TypeError,KeyError,IndexError,AssertionError):return False
# Local initiation journal: no video bytes can be sent prior to a persisted session.
def init_audit_table(c):
    c.execute("create table if not exists tutorial_init_audit(event_id integer primary key, slot text not null, at text not null, event text not null, receipt_json text not null, detail text not null, retry_after text)")
    c.commit()

def init_transition(c,slot,expected,target,event,detail,retry_after=None):
    row=c.execute("select * from jobs where slot=?",(slot,)).fetchone()
    if not row or row[1]!="tutorial" or row[6]!=expected or row[7] or row[8]:
        raise RuntimeError("Unexpected initiation receipt state")
    session=direct.SECRET/(slot+".session.json")
    if session.exists() or any(session.parent.glob(session.name+".*.tmp")):
        raise RuntimeError("Unexpected persisted upload session")
    c.execute("insert into tutorial_init_audit(slot,at,event,receipt_json,detail,retry_after) values(?,?,?,?,?,?)",(slot,zulu(datetime.now(timezone.utc)),event,json.dumps(list(row),ensure_ascii=False),detail,retry_after))
    n=c.execute("update jobs set status=? where slot=? and status=? and remote='' and link=''",(target,slot,expected)).rowcount
    if n!=1:
        c.rollback();raise RuntimeError("Initiation receipt changed")
    c.commit()

def init_failure(c,s,e):
    # Only called from the metadata POST, never from session write or media PUT.
    status=getattr(e,"status",None);reason=getattr(e,"reason","other")
    allowed={"uploadLimitExceeded","quotaExceeded","dailyLimitExceeded","dailyLimitExceededUnreg","rateLimitExceeded","userRateLimitExceeded","backendError","forbidden","insufficientPermissions","invalidPublishAt","invalidTitle","invalidDescription","invalidCategoryId","authError","other"}
    if reason not in allowed:reason="other"
    retry=None
    if (status==400 and reason=="uploadLimitExceeded") or (status in (403,429) and reason in {"uploadLimitExceeded","quotaExceeded","dailyLimitExceeded","dailyLimitExceededUnreg","rateLimitExceeded","userRateLimitExceeded"}):
        retry=zulu(datetime.now(timezone.utc)+timedelta(hours=24,minutes=5))
    detail="metadata init only; HTTP "+str(status if isinstance(status,int) else "unknown")+" reason "+reason
    init_transition(c,s["id"],"creating","init_failed_no_media","metadata_failed",detail,retry)
    print("TUTORIAL INIT FAILED NO MEDIA",s["id"],detail,"retry_after",retry or "manual investigation",flush=True)

def init_retry_slots(c,slots):
    # Uncertain post-session states always block new attempts.
    if c.execute("select 1 from jobs where kind='tutorial' and status='creating' limit 1").fetchone():
        print("TUTORIAL INIT HOLD: unresolved upload receipt",flush=True);return [],set()
    failed=c.execute("select slot from jobs where kind='tutorial' and status='init_failed_no_media' order by due").fetchall()
    if failed:
        # A failed metadata POST blocks new starts until explicit rate-limit backoff expires.
        if len(failed)!=1:return [],set()
        slot=failed[0][0]
        last=c.execute("select retry_after from tutorial_init_audit where slot=? and event in ('metadata_failed','metadata_backoff_confirmed') order by event_id desc limit 1",(slot,)).fetchone()
        if not last or not last[0] or parse(last[0])>datetime.now(timezone.utc):
            print("TUTORIAL INIT BACKOFF",slot,last[0] if last and last[0] else "manual investigation",flush=True);return [],set()
        return [s for s in slots if s["id"]==slot],{slot}
    retry={x[0] for x in c.execute("select slot from jobs where kind='tutorial' and status='init_retry_ready'")}
    return slots,retry

def retry_title_clear(token,title):
    ch=direct.api(token,"channels",{"part":"id,contentDetails","mine":"true"})
    own=[x for x in ch.get("items",[]) if x.get("id")==direct.CHANNEL]
    if len(own)!=1:raise RuntimeError("Authorized channel unavailable")
    playlist=own[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    page=None;seen=set()
    while True:
        params={"part":"snippet,contentDetails","playlistId":playlist,"maxResults":50}
        if page:params["pageToken"]=page
        res=direct.api(token,"playlistItems",params)
        if any(x["snippet"]["title"]==title for x in res["items"]):return False
        page=res.get("nextPageToken")
        if not page:return True
        if page in seen:raise RuntimeError("Playlist pagination repeated")
        seen.add(page)

def tutorials(c,slots,posts):
    if not direct.CLIENT.exists() or not direct.TOKEN.exists():
        print("TUTORIAL AUTH REQUIRED: local desktop OAuth",flush=True);return
    token=direct.access();direct.verify(token)
    init_audit_table(c)
    eligible,retry=init_retry_slots(c,slots)
    for s in eligible:
        if s["kind"]!="tutorial":continue
        prior=job(c,s)
        retrying=s["id"] in retry
        if prior and not retrying:continue
        if retrying and (not prior or prior[0] not in ("init_retry_ready","init_failed_no_media") or prior[1]):raise RuntimeError("Invalid retry status")
        m=manifest(s,posts)
        if not m:continue
        if not editorial_ready(s,m):
            print("TUTORIAL EDITORIAL HOLD",s["id"],flush=True);continue
        f=MEDIA/(s["id"]+".mp4");session=direct.SECRET/(s["id"]+".session.json")
        if retrying:
            current=c.execute("select due,title,caption,hash,remote,link from jobs where slot=?",(s["id"],)).fetchone()
            if current!=(s["due"],s["title"],m["description"],m["sha256"],"",""):raise RuntimeError("Retry receipt binding changed")
        if session.exists() or any(session.parent.glob(session.name+".*.tmp")) or c.execute("select 1 from jobs where slot<>? and (due=? or hash=? or title=?)",(s["id"],s["due"],m["sha256"],s["title"])).fetchone():continue
        if parse(s["due"])<=datetime.now(timezone.utc)+timedelta(minutes=10):continue
        if sha(f)!=m['sha256']:raise RuntimeError('Media changed')
        if retrying:
            if not retry_title_clear(token,s["title"]):
                print("TUTORIAL RECONCILIATION HOLD",s["id"],flush=True);return
            init_transition(c,s["id"],prior[0],"creating","retry_started","exact receipt; no saved session; authorized playlist checked")
        else:
            record(c,s,m,"creating")
        try:
            uri=direct.insert_session(token,s,m,f)
        except Exception as e:
            init_failure(c,s,e)
            break
        saved={"uri":uri,"sha256":m["sha256"]}
        write(session,saved)
        r=direct.upload(token,saved["uri"],f)
        if r.get("snippet",{}).get("channelId")!=direct.CHANNEL or not r.get("id"):raise RuntimeError("Tutorial upload receipt channel mismatch")
        if not equal_time(r.get("status",{}).get("publishAt","1900-01-01T00:00:00Z"),s["due"]):
            record(c,s,m,"private_hold",r["id"]);raise RuntimeError("YouTube did not confirm public schedule")
        record(c,s,m,"scheduled",r["id"],"https://www.youtube.com/watch?v="+r["id"])
        session.unlink(missing_ok=True);print("TUTORIAL SCHEDULED",s["id"],r["id"],flush=True)
    for slot,remote in c.execute("select slot,remote from jobs where kind='tutorial' and status='scheduled' and due<?",(zulu(datetime.now(timezone.utc)),)).fetchall():
        r=direct.stats(token,remote)
        if r and r[0]["id"]==remote and r[0]["snippet"]["channelId"]==direct.CHANNEL and r[0]["status"]["privacyStatus"]=="public":
            c.execute("update jobs set status='published' where slot=?",(slot,));c.commit()
def thumbnails(c,slots,posts):
    if not direct.CLIENT.exists() or not direct.TOKEN.exists():return
    c.execute("create table if not exists thumbnail_log(slot text primary key, video text unique, sha text, status text)")
    c.commit()
    by_id={s['id']:s for s in slots if s['kind']=='tutorial'}
    jobs=c.execute("select slot,remote,due,hash from jobs where kind='tutorial' and status='scheduled' and slot not in (select slot from thumbnail_log)").fetchall()
    if not jobs:return
    token=direct.access();direct.verify(token)
    for slot,remote,due,h in jobs:
        s=by_id.get(slot)
        if not s or not remote or not re.fullmatch(r'[A-Za-z0-9_-]{11}',remote):continue
        m=manifest(s,posts)
        if not m or h!=m['sha256']:continue
        row=direct.stats(token,remote)
        if not row or row[0]['id']!=remote or row[0]['snippet']['channelId']!=direct.CHANNEL or row[0]['status'].get('publishAt')!=due or row[0]['status'].get('privacyStatus')!='private':continue
        photo=(MEDIA/(slot+'.jpg')).read_bytes()
        if hashlib.sha256(photo).hexdigest()!=m['thumbnail_sha256'] or len(photo)>=2000000:raise ValueError('Thumbnail validation')
        c.execute('insert into thumbnail_log values(?,?,?,?)',(slot,remote,m['thumbnail_sha256'],'attempted'));c.commit()
        u='https://youtube.googleapis.com/upload/youtube/v3/thumbnails/set?videoId='+remote+'&uploadType=media'
        status,_,body=direct.safe_request(u,photo,{'Authorization':'Bearer '+token,'Content-Type':'image/jpeg'},'POST')
        if status==200 and json.loads(body).get("items"):
            c.execute("update thumbnail_log set status='accepted' where slot=?",(slot,));c.commit()
            print('THUMBNAIL ACCEPTED',slot,flush=True)

def once():
    c=dbopen();posts=catalog();now=datetime.now(timezone.utc)
    # Buffer queue is rolling; authenticated YouTube can schedule approved tutorials ahead.
    slots=[s for s in plan() if now<parse(s["due"]) and (s["kind"]=="tutorial" or parse(s["due"])<=now+timedelta(days=10))]
    for fn in (shorts,tutorials,thumbnails):
        try:fn(c,slots,posts)
        except Exception as e:print("PUBLISH HOLD",fn.__name__,type(e).__name__,"see local receipts",flush=True)
    counts=c.execute("select kind,status,count(*) from jobs group by kind,status").fetchall()
    write(STATE/"publish-status.json",{"updated":zulu(now),"counts":counts,"tutorial_oauth":direct.CLIENT.exists() and direct.TOKEN.exists()})
    print("STATUS",counts,flush=True)
if __name__=="__main__":
    print("PUBLISHER",EDITION,flush=True)
    while True:
        once()
        if "--once" in sys.argv:break
        time.sleep(900)
