"""Independent 2027 YouTube calendar and approval predicates."""
import hashlib,json,os,re
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
ROOT=Path("/work"); MOTION=ROOT/"motion"; REVIEW=ROOT/"state"/"ollama-review"
STATE=Path("/ytstate"); STATE.mkdir(exist_ok=True)
MEDIA=STATE/"rhythm-media"; MEDIA.mkdir(exist_ok=True)
FIELDS=("id","title","caption","alt","sources","lines","takeaway","kind","section","force_annual","icons","number","date","lang")
def canonical(x):return " ".join(x.casefold().split())
def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1048576),b""):h.update(b)
    return h.hexdigest()
def digest(p):
    return hashlib.sha256(json.dumps({k:p[k] for k in FIELDS if k in p},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def write(path,obj):
    tmp=path.with_name(path.name+"."+os.urandom(8).hex()+".tmp");tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8");tmp.replace(path)
def catalog():
    p=json.loads((MOTION/"copy.json").read_text(encoding="utf-8-sig"))
    assert len(p)==260 and len(set(x["id"] for x in p))==260 and all(x["lang"]=="EN" for x in p)
    return p
def approval(p):
    try:
        v=json.loads((REVIEW/(p["id"]+".json")).read_text(encoding="utf-8"))
        h=sha(MOTION/(p["id"]+".mp4"))
        if v.get("review_version")==3 and v.get("model")=="qwen3:8b" and v.get("status")=="pass" and v.get("digest")==digest(p) and v.get("video_sha256")==h and v.get("support") and not v.get("issues"):
            return {"id":p["id"],"digest":digest(p),"media_sha256":h}
    except (OSError,ValueError):pass
    return None
def due(d,h):return datetime(d.year,d.month,d.day,h,0,tzinfo=timezone.utc)
def zulu(d):return d.isoformat().replace("+00:00","Z")
def short_title(p):return "Kubernetes: "+p["title"] if "kubernetes" not in p["title"].lower() else p["title"]
def base_plan():
    posts=catalog(); slots=[];start=date(2027,1,1);first=date(2027,1,4)
    for i in range(365):
        d=start+timedelta(days=i)
        if d<first:
            pair=[(0,2),(1,4),(3,0)][i]; src=[posts[n] for n in pair]; variant="case"
        else:
            week,day=divmod((d-first).days,7)
            if day<5:src=[posts[week*5+day]];variant="original"
            else:
                pair=(0,2) if day==5 else (1,4);src=[posts[week*5+n] for n in pair];variant="case"
        title=short_title(src[0]) if variant=="original" else "Kubernetes cases: "+src[0]["title"]+" / "+src[1]["title"]
        slots.append({"id":"short-"+d.isoformat(),"kind":"short","variant":variant,"date":d.isoformat(),"due":zulu(due(d,17)),"ids":[p["id"] for p in src],"title":title[:98]})
    for i in range(52):
        d=date(2027,1,3)+timedelta(days=i*7);src=posts[i*5:i*5+5]
        title="Kubernetes practical lab: "+src[0]["section"]+" & "+src[-1]["section"]
        slots.append({"id":"tutorial-"+d.isoformat(),"kind":"tutorial","variant":"lab","date":d.isoformat(),"due":zulu(due(d,9)),"ids":[p["id"] for p in src],"title":title[:98]})
    assert len(slots)==417 and len({s["id"] for s in slots})==417
    return sorted(slots,key=lambda x:x["due"])
def parse(s):return datetime.fromisoformat(s)
def caption(p):
    return re.sub(r"(?:^|\s)#[A-Za-z0-9_]+","",p["caption"]).strip()
def source_items(s,posts):
    index={p["id"]:p for p in posts}
    return [index[i] for i in s["ids"]]
def approved_inputs(s,posts):
    proofs=[approval(p) for p in source_items(s,posts)]
    return proofs if all(proofs) else None
def original_manifest(s,posts):
    try:
        m=json.loads((MEDIA/(s["id"]+".json")).read_text(encoding="utf-8"))
        if m["slot"]!=s or m["inputs"]!=approved_inputs(s,posts) or not m["inputs"] or m["status"]!="pass":return
        f=MEDIA/(s["id"]+".mp4")
        if m["sha256"]!=sha(f):return
        if s["kind"]=="short" and not 5<=m["duration"]<=180:return
        if s["kind"]=="tutorial" and m["duration"]<180:return
        return m
    except (KeyError,ValueError,OSError):return None
def describe(s,src):
    lines=[s["title"],"English Kubernetes Field Notes by Mohamed Ali Ghouma. Educational animation with local AI-assisted narration."]
    for p in src:lines += ["",p["title"],caption(p)]
    urls=list(dict.fromkeys(u for p in src for u in p["sources"]))
    lines+=["","Official technical references:"]+urls+["","#Kubernetes #DevOps"+(" #Shorts" if s["kind"]=="short" else "")]
    return "\n".join(lines)[:4800]

IDEAS={'2027-01-03': ['5 Kubernetes Incidents, From Service Timeouts to Argo CD', 'WORKS INSIDE. WHY?', 'Your app works from another Pod. Outside the cluster, it times out. Where would you look first?'], '2027-01-10': ['Kubernetes Pods Explained Through 5 Startup and Shutdown Problems', 'RUNNING ≠ READY', 'The dashboard says Running. The Service has zero ready backends. Both can be true.'], '2027-01-17': ['Kubernetes Jobs and CronJobs Explained in 5 Realistic Scenarios', 'WHY DID IT RUN TWICE?', 'Your worker saved the result. Then it crashed. Can the next attempt write it again?'], '2027-01-24': ['Kubernetes Scheduling Explained With Labels, Taints and Zones', '3 PODS. 1 ZONE.', 'Three Pods run on three different nodes. Can one zone outage take down all three?'], '2027-01-31': ['Why Your Kubernetes Pod Still Uses the Old Config', 'STILL THE OLD VALUE', 'The ConfigMap changed. Your application still shows yesterday’s setting. How does it read the value?'], '2027-02-07': ['Kubernetes Labels and Selectors That Match the Wrong Pods', 'WHAT MATCHED?', 'You filtered out one label value. Why did a Pod with no such label still appear?'], '2027-02-14': ['Why a Kubernetes Deployment Rollout Gets Stuck', 'ROLLOUT STALLED', 'A new Pod is Ready. Why is the old replica still running?'], '2027-02-21': ['StatefulSet vs DaemonSet in Kubernetes, With Update Examples', 'WHICH POD FIRST?', 'You’ve changed the template. Which Pod will the controller update first?'], '2027-02-28': ['Kubernetes Services and DNS Explained From Port 80 to the Pod', '80 → 8080', 'Your client connects to port 80. The Pod listens on 8080. What connects the two?'], '2027-03-07': ['Kubernetes Ingress and Gateway API Routing Problems Explained', 'ROUTE DETACHED', 'A route exists in the cluster. What tells you that the Gateway actually accepted it?'], '2027-03-14': ['How to Debug Kubernetes NetworkPolicy When Traffic Stops', 'WHO BLOCKED IT?', 'The server allows incoming traffic. What if the client can’t send it?'], '2027-03-21': ['Kubernetes CPU and Memory Requests, Limits and Scheduling', 'IDLE BUT FULL?', 'CPU usage is low and the scheduler still says the node is full. Which number is it checking?'], '2027-03-28': ['Kubernetes Probes Explained With a Slow-Starting App', 'RESTART OR WAIT?', 'Your application takes a minute to warm up. Which probe gives it time?'], '2027-04-04': ['Why Kubernetes Node Drains Stall and How to Read a PDB', 'DRAIN BLOCKED', 'You can afford one unavailable replica. One has already failed. Can a second one be evicted?'], '2027-04-11': ['Why Your Kubernetes HPA Won’t Scale Down Yet', 'WHY STILL 6?', 'Traffic dropped ten minutes ago. What could still be holding the replica count up?'], '2027-04-18': ['Kubernetes Persistent Volumes From Pending PVC to Reclaim', 'PVC PENDING', 'Your claim is Pending. Does the storage system need a fix, or is it waiting for a Pod?'], '2027-04-25': ['Kubernetes RBAC Explained Through a Forbidden Pod Log Request', 'PODS YES. LOGS NO.', 'You can list the Pods. Why does the API refuse to show their logs?'], '2027-05-02': ['5 kubectl Checks for a Failing Kubernetes Pod', 'BEFORE THE RESTART', 'The container restarted and its new logs look clean. Where did the error go?'], '2027-05-09': ['What Happens Between a Kubernetes Deployment and a Running Pod?', 'WHO STARTS IT?', 'You asked for three replicas. The dashboard shows two. Which controller do you check first?'], '2027-05-16': ['Kubernetes API Reliability, From etcd Quorum to HTTP 429', 'API OVERLOADED?', 'The API answers a health check, yet clients receive 429 responses. What would you compare?'], '2027-05-23': ['How Kubernetes Decides Which Zone Gets the Next Pod', 'WHERE DOES #6 GO?', 'Five replicas are already running. Before you place the sixth, which zones actually count?'], '2027-05-30': ['Kubernetes Priority, Preemption and Taints Explained', 'HIGH PRIORITY. PENDING.', 'Your highest-priority Pod is waiting. Can evicting another Pod even help it fit?'], '2027-06-06': ['Kubernetes Image Pull Errors, Tags and Runtime Choices', 'PULL FAILED', 'The Pod keeps trying to pull an image. Which event showed the original error?'], '2027-06-13': ['Why Kubernetes Returns 403 When the Node Has Capacity', 'ROOM LEFT. DENIED.', 'Your node has capacity. What limit applies to the namespace instead?'], '2027-06-20': ['Why a Kubernetes Pod Fails Restricted Security Checks', 'CHECK THE SIDECAR', 'The main container passes the checks. Could a helper be blocking the entire Pod?'], '2027-06-27': ['Kubernetes Service Accounts and Token Expiry Explained', 'TOKEN EXPIRED?', 'A worker ran fine for hours. Now its API calls fail. Which identity is it using?'], '2027-07-04': ['How Kubernetes Secrets Reach Pods and What Changes on Rotation', 'NEW SECRET. OLD VALUE.', 'A Secret changed. When will the application actually read the new value?'], '2027-07-11': ['Why a Kubernetes PVC Won’t Bind to a Bigger Volume', 'BIG ENOUGH. NO MATCH.', 'The volume has more space than you asked for. What else has to match?'], '2027-07-18': ['Kubernetes Volume Snapshots, Clones and Restores Explained', 'RESTORE TO WHAT?', 'You have a snapshot. What has to happen before a Pod can use the restored data?'], '2027-07-25': ['How Kubernetes Service Traffic Reaches an EndpointSlice', 'ONE CLIENT. ONE POD?', 'Two clients call the same Service. Why does one keep reaching the same backend?'], '2027-08-01': ['How to Trace a Kubernetes DNS Failure From Pod to CoreDNS', 'NAME NOT FOUND', 'One Pod resolves a Service name and its neighbor can’t. Where do their DNS settings differ?'], '2027-08-08': ['Why Kubernetes Reports DiskPressure With Free Space Left', 'DISK NOT FULL?', 'The dashboard shows free disk space. What else could trigger a node pressure signal?'], '2027-08-15': ['Where Kubernetes Logs Go After a Restart or Rollout', 'WHICH REPLICA?', 'A line in your logs explains the failure. Which replica actually wrote it?'], '2027-08-22': ['From kubectl top to HPA Decisions in Kubernetes', 'WHICH CPU NUMBER?', 'The sidecar is busy. Is the autoscaler measuring that container or the app?'], '2027-08-29': ['How to Trace a Kustomize Patch Across Environments', 'PATCH HIT BOTH', 'One patch changed two workloads. What did the target selector actually match?'], '2027-09-05': ['How kubectl Finds Kubernetes Resources and API Versions', 'WHICH API VERSION?', 'Your manifest names a resource. Does this cluster serve that version?'], '2027-09-12': ['Kubernetes Operators and CRDs Explained Through Missing Updates', 'OBJECT CREATED. NOW WHAT?', 'The API accepted your custom resource. Which component should act on it?'], '2027-09-19': ['Kubernetes Admission Explained With Dry Runs and Webhooks', 'WHAT CHANGED?', 'What would the API server change before saving your manifest?'], '2027-09-26': ['How to Read Kubernetes Audit Events During an Incident', '5 EVENTS. 1 REQUEST?', 'Five audit events appeared. How many different requests do they represent?'], '2027-10-03': ['Kubernetes Container Lifecycle Hooks and Graceful Shutdown', 'TIME RAN OUT', 'A container is shutting down while requests still arrive. What happens to the remaining time?'], '2027-10-10': ['How Kubernetes Native Sidecars Start, Restart and Stop', 'WHO STOPS LAST?', 'Your main container finishes. What should happen to the helper beside it?'], '2027-10-17': ['Kubernetes Job Retries, Failed Indexes and Pod Evictions', 'RETRY OR STOP?', 'A task failed because its input is invalid. Should that failure spend another retry?'], '2027-10-24': ['Will Your Kubernetes Workload Survive a Zone Outage?', 'ONE ZONE DOWN', 'The Pods can start elsewhere. Can their storage follow them?'], '2027-10-31': ['How to Plan a Kubernetes Upgrade Across API Servers and Nodes', 'WHICH NODE FIRST?', 'Your API servers are on two versions. Which upgrade steps are still available?'], '2027-11-07': ['What Helm Render, Dry Run and Rollback Actually Show You', 'RENDERED. WILL IT RUN?', 'The chart renders successfully on your laptop. What have you proved about the cluster?'], '2027-11-14': ['Why Argo CD Shows Synced but Unhealthy', 'SYNCED ≠ HEALTHY', 'Git matches the live configuration. Why is Argo CD still reporting an unhealthy app?'], '2027-11-21': ['How to Isolate a Broken Kubernetes Service Connection', '1 OF 3 FAILS', 'One in three backend requests fails. Can you isolate the failing hop?'], '2027-11-28': ['Kubernetes TLS Troubleshooting From Ingress to Certificates', 'WRONG HOSTNAME?', 'The connection reaches the Ingress. Which hostname does the certificate actually cover?'], '2027-12-05': ['What Kubernetes Namespaces Isolate and What They Share', 'ONE CLUSTER. TWO TEAMS.', 'Two teams have separate namespaces. Could one still exhaust a shared resource?'], '2027-12-12': ['How to Diagnose a Kubernetes Node That Stopped Reporting', 'LAST HEARTBEAT?', 'A node stopped reporting. When did the control plane last hear from it?'], '2027-12-19': ['How to Test a Kubernetes Recovery Beyond a Successful Backup', 'ARE THE ORDERS BACK?', 'The restore completed successfully. Can your test customer still find yesterday’s order?'], '2027-12-26': ['5 Questions for a Kubernetes Architecture Review', 'CAN YOU REBUILD IT?', 'If the workload disappeared today, could another engineer reproduce it from your configuration?']}
EDITION="field-notes-rhythm-1"
NORMAN="en_US-norman-medium"
VOICE_HASH="b9739443232a80a59c7d18810dd856899bf16a7964725f5ab81ea49b1351cb71"
SPECIAL={
 "short-2027-01-09":("probes","Zero Restarts. Why Did Kubernetes Stop Sending Traffic?", "This Pod stopped receiving requests. Now it's serving traffic again. How many times did it restart? Zero. Watch the Ready condition. A failed readiness probe can take the Pod out of normal Service traffic while the container keeps running. When readiness recovers, traffic can return."),
 "short-2027-01-10":("identity","Same Name, Same Storage. Is It the Same Kubernetes Pod?", "The database Pod is back. Same name. Same storage. But is it the same Pod? Compare the UIDs. Imagine yesterday's ended in seven. Today's ends in four. That's a replacement. A StatefulSet can reuse a Pod name. The new Pod still gets a new identity."),
 "short-2027-01-29":("k020","Can One Zone Outage Take Down All 3 Kubernetes Pods?", "Three pods, on three different nodes. If one zone goes down, how many survive? In this example, none of them. All three nodes are in zone A. First, check the zone labels on your nodes. Then use a topology spread constraint to spread the pods across zones. Now watch what happens when that same zone fails. Same outage. Two pods stay online.")
}
def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def plan():
    slots=base_plan()
    for s in slots:
        if s['kind']=='tutorial':
            s['title'],s['thumb'],s['hook']=IDEAS[s['date']]
        elif s['id'] in SPECIAL:
            id_,title,_=SPECIAL[s['id']]
            assert id_ in s['ids']
            s.update(ids=[id_],title=title,variant="spotlight")
        elif s['variant']=='case':
            a,b=s['title'].removeprefix('Kubernetes cases: ').split(' / ',1)
            s["title"]=("Kubernetes Quiz | "+a+" • "+b)[:99]
        s["edition"]=EDITION
    assert len({canonical(s['title']) for s in slots})==417
    assert len({(s["variant"],tuple(s["ids"])) for s in slots})==417
    return slots
def short_scripts(s,src):
    if s['variant']=='spotlight':return [SPECIAL[s['id']][2]]
    def core(p):
        return '\n'.join(x.strip() for x in caption(p).splitlines() if x.strip() and not x.lstrip().startswith("kubectl "))
    if s["variant"]=="original":
        p=src[0];body=core(p)
        if len(body.split())<46:
            # Only reuse already approved, complete visible sentences. Keep commands on screen.
            parts=[b for a,b in p.get("lines",[]) if b.endswith(('.','?')) and canonical(b) not in canonical(body)]
            if parts:body+='\n'+' '.join(parts)
        return [body]
    tracks=[]
    for p in src:
        body=core(p)
        title=p['title']
        if not body.lower().startswith(title.lower()):body=title.rstrip('.!?')+('?' if title.endswith('?') else '.')+'\n'+body
        tracks.append(body)
    return tracks
def certificate_ok(cert,text,proof,slot):
    if cert.get('key')!=[EDITION,proof,fingerprint(text),fingerprint(slot),'qwen3:8b']:return False
    r=cert['review']; ev=cert['evidence']
    return r['verdict']=='pass' and r.get('issues')==[] and bool(r.get('support')) and all(
      len(canonical(q['quote']))>=20 and any(canonical(q['quote']) in canonical(snippet) for snippet in ev[q['url']])
      for q in r['support'])
def seal(m):
    return fingerprint({k:v for k,v in m.items() if k!='seal'})
def manifest(s,posts):
    try:
        m=original_manifest(s,posts)
        if not m or m.get("seal")!=seal(m) or m["voice"]!=NORMAN or m["voice_sha256"]!=VOICE_HASH or m["version"]!=EDITION:return
        if not m['decode_ok'] or not m['timings_ok'] or not m['rates'] or m['slot']!=s:return
        if len(m["scripts"])!=len(s["ids"]) or len(set(map(canonical,m["scripts"])))!=len(m["scripts"]):return
        if s['kind']=='short':
            if m['scripts']!=short_scripts(s,source_items(s,posts)):return
        else:
            if not all(110<=len(x.split())<=260 for x in m['scripts']):return
            if m['thumbnail_sha256']!=sha(MEDIA/(s['id']+'.jpg')):return
        if s['kind']=='tutorial' or s["variant"]=="spotlight":
            if len(m['certificates'])!=len(s['ids']) or not all(certificate_ok(c,x,p,s) for c,x,p in zip(m['certificates'],m['scripts'],m['inputs'])):return
        return m
    except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError):return None
def synopsis(s,src,scripts,offsets):
    lines=[s.get("hook") or scripts[0].split('\n')[0][:330],""]
    if s['kind']=='tutorial':
        for p,a in zip(src,offsets):
            mm,ss=divmod(int(a),60)
            lines.append(f'{mm}:{ss:02d} '+p['title'])
    else:
        lines.extend(p['title'] for p in src if p['title'] not in lines[0])
    urls=list(dict.fromkeys(u for p in src for u in p["sources"]))
    lines+=["","Kubernetes Field Notes | Mohamed Ali Ghouma","Illustrative examples with AI-assisted English narration.","","Official references"]+urls+["","#Kubernetes #DevOps"+(" #Shorts" if s["kind"]=="short" else "")]
    return '\n'.join(lines).replace('<','(').replace('>',')')[:4500]
