"""Authorized one-time public probe, using a bonus video outside the 260-post schedule."""
import hashlib,json,time
from pathlib import Path
from datetime import timedelta
import app
from buffer_api import Buffer,CREATE
from calendar_plan import caption,zulu
db=app.database()
client=Buffer();client.verify();app.pinned(db,client)
slot="bonus-2026-service-selector"
r=db.execute("SELECT * FROM jobs WHERE slot=?",(slot,)).fetchone()
if r is None:
    p=json.loads(Path("/probe_post.json").read_text(encoding="utf-8-sig"))
    p["lang"]="EN"; p["topic"]=p["topic"]
    p["caption"]="\n\n".join((p["hook"],p["body"],p["source"],"Prepared with AI assistance."))
    media=app.STATE/"probe.mp4"
    raw=media.read_bytes()
    if len(raw)<1024 or raw[4:8]!=b"ftyp": raise ValueError("Invalid probe video")
    sha=hashlib.sha256(raw).hexdigest()
    if (app.STATE/"PAUSE").exists():raise RuntimeError("Paused")
    if any(app.canonical(x.get("text") or "")==app.canonical(p["caption"]) for x in client.queue()):raise RuntimeError("Matching queued post; inspect")
    s={"id":slot,"due":app.NOW().replace(microsecond=0)}
    if not app.reserve(db,s,p,client,sha):raise RuntimeError("Duplicate prevented")
    assets=client.upload(media,p["topic"],expected_digest=sha)
    obj={"text":p["caption"],"channelId":client.channel,"schedulingType":"automatic","mode":"shareNow","assets":assets,"aiAssisted":True,"needsApproval":False}
    result=client.query(CREATE,input=obj)["createPost"]
    if result.get("__typename")!="PostActionSuccess" or not result.get("post",{}).get("id"):raise RuntimeError("Uncertain or rejected submission; inspect Buffer. Do not retry.")
    post=result["post"]; status=post["status"].lower()
    with db:db.execute("UPDATE jobs SET remote=?,state=? WHERE slot=?",(post["id"],status,slot))
    print("Buffer receipt",post["id"],status,flush=True)
else:
    if not r["remote"]:raise RuntimeError("Uncertain previous probe. Do not retry; reconcile manually.")
    print("Existing probe; polling only",r["remote"],flush=True)
for _ in range(12):
    r=db.execute("SELECT * FROM jobs WHERE slot=?",(slot,)).fetchone()
    a=client.stats(r["remote"]); status=a["status"].lower(); link=a.get("externalLink")
    with db:db.execute("UPDATE jobs SET state=?,link=?,checked=? WHERE slot=?",(status,link,zulu(app.NOW()),slot))
    print("Probe status:",status,link or "(not available)",flush=True)
    if status=="sent" and link:
        (app.STATE/"probe-confirmation.json").write_text(json.dumps({"status":status,"url":link,"buffer_id":r["remote"]},indent=2))
        break
    if status in ("error","draft","needs_approval"):raise RuntimeError("Publication not confirmed")
    time.sleep(10)
else:raise RuntimeError("Publication not confirmed yet. Poll again; do not resubmit.")
