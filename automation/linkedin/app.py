"""Standalone English 2027 season. A bare invocation is always an offline preview."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time as clock
from urllib.parse import urlsplit
from calendar_plan import PARIS, COUNT, agenda, caption, date, datetime, timedelta, zulu
from buffer_api import Buffer
from results import audience, compare

ROOT=Path(__file__).parent.resolve()
STATE=Path(os.environ.get("STATE_DIR",ROOT/"state"))
MOTION=ROOT/"motion"
NOW=lambda: datetime.now(PARIS)


def database():
    STATE.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(STATE/"motion-2027.sqlite3", timeout=10)
    db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs (
        slot TEXT PRIMARY KEY, due TEXT UNIQUE NOT NULL, channel TEXT NOT NULL,
        fmt TEXT, digest TEXT UNIQUE, media_hash TEXT UNIQUE, state TEXT NOT NULL, remote TEXT UNIQUE,
        details TEXT, metrics TEXT, metrics_at TEXT, link TEXT, checked TEXT);
    CREATE TABLE IF NOT EXISTS config (k TEXT PRIMARY KEY, v TEXT NOT NULL);
    """)
    return db


def mode():
    m=os.getenv("MODE","preview").strip()
    if m not in ("preview","live"):
        raise ValueError("Choose preview or live")
    return m


def pinned(db, client):
    with db:
        db.execute("INSERT OR IGNORE INTO config VALUES ('channel',?)",(client.channel,))
    if db.execute("SELECT v FROM config WHERE k='channel'").fetchone()[0]!=client.channel:
        raise ValueError("Database is bound to another Buffer channel")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def update_report(db,client,now):
    rows=db.execute("""SELECT * FROM jobs WHERE remote IS NOT NULL AND due<=?
        AND (checked IS NULL OR checked < ?) AND (due > ? OR state='scheduled')
        ORDER BY checked, due DESC LIMIT 10""",
        (zulu(now),zulu(now-timedelta(hours=23)),zulu(now-timedelta(days=12)))).fetchall()
    for r in rows:
        try:
            a=client.stats(r["remote"])
            metrics={m["type"]:m["value"] for m in (a.get("metrics") or [])}
            status=a["status"].lower()
            with db:
                db.execute("""UPDATE jobs SET state=?,metrics=?,metrics_at=?,link=?,checked=?
                    WHERE slot=?""",(status,json.dumps(metrics),a["metricsUpdatedAt"],a["externalLink"],
                    zulu(now),r["slot"]))
            if status not in ("sent","scheduled"):
                print("ATTENTION",r["slot"],status)
        except Exception as e:
            print("Metrics unavailable for",r["slot"],type(e).__name__)
    export(db,now)


def export(db,now):
    rows=db.execute("SELECT * FROM jobs ORDER BY due").fetchall()
    keys=sorted({k for r in rows for k in json.loads(r["metrics"] or "{}")})
    def safe(x):
        if isinstance(x,str) and x.lstrip().startswith(("=","+","-","@")):
            return "'"+x
        return x
    with (STATE/"performance.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["slot","Paris","lang","format","topic","status","Buffer ID","permalink","metrics UTC"]+keys)
        for r in rows:
            post=json.loads(r["details"])
            data=json.loads(r["metrics"] or "{}")
            values=[r["slot"],datetime.fromisoformat(r["due"]).astimezone(PARIS).isoformat(),
                    post["lang"],r["fmt"],post["topic"],r["state"],r["remote"],r["link"],r["metrics_at"]]
            writer.writerow([safe(x) for x in values+[data.get(k) for k in keys]])
    recent=[r for r in rows if zulu(now-timedelta(days=7))<=r["due"]<zulu(now)]
    report=dict(as_of=zulu(now),window="last 7 days by planned publication date",
                sent=sum(r["state"]=="sent" for r in recent),
                unconfirmed=[r["slot"] for r in recent if r["state"]!="sent"],
                scheduled=[r["slot"] for r in rows if r["state"]=="scheduled" and r["due"]>=zulu(now)],
                review=[r["slot"] for r in rows if r["state"] not in ("sent","scheduled","skipped")],
                audience=audience(db,now),comparison=compare(db,STATE,now),
                note="Missing metrics are unknown. Comparison uses 7 to <9 day snapshots, past 42 days.")
    (STATE/"week.json").write_text(json.dumps(report,indent=2),encoding="utf-8")


def reconcile(db,slot,remote):
    if not db.execute("SELECT 1 FROM jobs WHERE slot=? AND state='uncertain'",(slot,)).fetchone():
        raise ValueError("No matching uncertain slot")
    status="skipped"
    if remote!="skip":
        client=Buffer()
        client.verify()
        pinned(db,client)
        status=client.stats(remote)["status"].lower()
    with db:
        db.execute("UPDATE jobs SET state=?,remote=? WHERE slot=? AND state='uncertain'",
                   (status,None if remote=="skip" else remote,slot))


def canonical(text):
    return " ".join(text.casefold().split())


def inventory():
    raw=json.loads((MOTION/"copy.json").read_text(encoding="utf-8-sig"))
    raw+=json.loads(Path('/extras/motion/copy.json').read_text())
    if [p['id'] for p in raw[260:]]!=['k261','k262','k263']: raise ValueError('Extension order')
    if not isinstance(raw,list) or len(raw)!=COUNT:
        raise ValueError(f"Expected {COUNT} captions in motion/copy.json")
    ids=set()
    bodies=set()
    for i,p in enumerate(raw,1):
        if not isinstance(p,dict) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}",str(p.get("id",""))):
            raise ValueError(f"Unsupported identifier at position {i}")
        k=p["id"]
        if not isinstance(k,str) or k in ids or k in ("aux","con","nul","prn"):
            raise ValueError(f"Duplicate or invalid id at position {i}")
        ids.add(k)
        if p.get("lang")!="EN":
            raise ValueError(f"{k} must use EN")
        if not isinstance(p.get("caption"),str) or not 1<=len(caption(p))<=3000 or "\x00" in p["caption"]:
            raise ValueError(f"Check caption for {k}")
        norm=canonical(caption(p))
        if norm in bodies:
            raise ValueError(f"Duplicate caption for {k}")
        bodies.add(norm)
        if not isinstance(p.get("alt"),str) or not p["alt"].strip():
            raise ValueError(f"Missing video description for {k}")
        sources=p.get("sources")
        if not isinstance(sources,list) or not sources or not all(
                isinstance(url,str) and urlsplit(url).scheme=="https" and urlsplit(url).hostname
                for url in sources):
            raise ValueError(f"Missing HTTPS sources for {k}")
        p["topic"]=str(p.get("title") or caption(p).splitlines()[0])[:130]
    return raw


def check_video(post):
    path=(Path("/extras/motion") if post["id"] in ("k261","k262","k263") else MOTION)/(post["id"]+".mp4")
    if path.is_symlink() or not path.is_file():
        raise ValueError("missing")
    if not 1024<=path.stat().st_size<=100*1024*1024:
        raise ValueError("invalid size")
    with path.open("rb") as f:
        if f.read(12)[4:8]!=b"ftyp":
            raise ValueError("bad MP4 header")
        f.seek(0)
        sha=hashlib.sha256()
        while data:=f.read(1024*1024):
            sha.update(data)
    return path,sha.hexdigest()


def safe_csv(text):
    return "'"+text if text.lstrip().startswith(("=","+","-","@")) else text


def plan(check=False):
    """Expand all 260 slots even before the first week, without opening Buffer or the ledger."""
    posts=inventory()
    outbox=STATE/"outbox"
    outbox.mkdir(parents=True,exist_ok=True)
    by_hash={}
    entries=[]
    for n,(s,p) in enumerate(zip(agenda(posts),posts),1):
        key=p["id"]
        entry=dict(id=key,position=n,paris=s["due"].isoformat(),utc=zulu(s["due"]),
                   lang=p["lang"],media="motion/"+key+".mp4",status="not checked")
        (outbox/(key+".txt")).write_text(caption(p),encoding="utf-8")
        if check:
            try:
                _,sha=check_video(p)
                entry["sha256"]=sha
                if sha in by_hash:
                    entry["status"]="duplicate of "+by_hash[sha]
                else:
                    by_hash[sha]=key
                    entry["status"]="ready"
            except (OSError,ValueError) as exc:
                entry["status"]=str(exc)
        entries.append(entry)
    with (STATE/"calendar.csv").open("w",encoding="utf-8-sig",newline="") as f:
        out=csv.writer(f)
        out.writerow(["No","ID","Paris","UTC","Language","Video","Status","Caption","Description","Sources"])
        for row,p in zip(entries,posts):
            out.writerow([row["position"],row["id"],row["paris"],row["utc"],row["lang"],
                          row["media"],row["status"],safe_csv(caption(p)),safe_csv(p["alt"]),
                          " ".join(p["sources"])])
    print("LOCAL ONLY | 263 EN slots | 2026-12-30 to 2027-12-31 | state/calendar.csv")
    if check:
        ready=sum(x["status"]=="ready" for x in entries)
        (STATE/"preview.json").write_text(json.dumps(entries,indent=2),encoding="utf-8")
        print(f"{ready} ready, {COUNT-ready} incomplete or duplicate. See state/preview.json")
    return entries


def pin_season(db,posts):
    order=digest(json.dumps([p["id"] for p in posts[:260]]).encode())
    with db:
        db.execute("INSERT OR IGNORE INTO config VALUES ('motion2027',?)",(order,))
    if db.execute("SELECT v FROM config WHERE k='motion2027'").fetchone()[0]!=order:
        raise ValueError("Campaign IDs or ordering changed. Restore the original copy.json order.")


def reserve(db,s,p,client,sha):
    # Check and reserve atomically across competing instances using this state directory.
    try:
        db.execute("BEGIN IMMEDIATE")
        if db.execute("SELECT 1 FROM jobs WHERE state='uncertain'").fetchone():
            raise RuntimeError("Review uncertain job before scheduling another")
        db.execute("""INSERT INTO jobs(slot,due,channel,fmt,digest,media_hash,state,details)
            VALUES(?,?,?,?,?,?,'uncertain',?)""",
            (s["id"],zulu(s["due"]),client.channel,"mp4",digest(canonical(caption(p)).encode()),
             sha,json.dumps(p,ensure_ascii=False)))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        db.rollback()
        return False
    except Exception:
        db.rollback()
        raise


def transmit(db,client,s,p,media,sha):
    if mode()!="live" or (STATE/"PAUSE").exists():
        return False
    if not reserve(db,s,p,client,sha):
        print("Duplicate prevented",s["id"])
        return False
    # Upload is not a post. A failed upload can be retried safely before any createPost call.
    try:
        assets=client.upload(media,p["topic"],expected_digest=sha)
        if (STATE/"PAUSE").exists() or s["due"]<NOW()+timedelta(minutes=30):
            raise RuntimeError("Paused or too near due time.")
    except Exception:
        with db:
            db.execute("DELETE FROM jobs WHERE slot=? AND state='uncertain' AND remote IS NULL",(s["id"],))
        raise
    # Once createPost is attempted, retain uncertain until a remote receipt is verified.
    result=client.schedule(caption(p),s["due"],assets)
    status=result["status"].lower()
    if status!="scheduled" or datetime.fromisoformat(result["dueAt"])!=s["due"]:
        raise RuntimeError("Unexpected Buffer receipt. Inspect the queue.")
    with db:
        db.execute("UPDATE jobs SET remote=?,state=? WHERE slot=?",(result["id"],status,s["id"]))
    print("SCHEDULED",s["id"],zulu(s["due"]),result["id"])
    return True


def cycle(db,now):
    if mode()!="live":
        return plan(check=True)
    if (STATE/"PAUSE").exists():
        print("Paused locally. Existing Buffer queue remains active.")
        return
    posts=inventory()
    if now.date()>date(2028,1,14):
        print("Season and metrics window closed.")
        return
    client=Buffer()
    client.verify()
    pinned(db,client)
    pin_season(db,posts)
    update_report(db,client,now)
    unresolved=db.execute("SELECT * FROM jobs WHERE state='uncertain'").fetchall()
    if unresolved:
        remote_queue=client.queue()
        for r in unresolved:
            expected=canonical(caption(json.loads(r["details"])))
            matches=[x for x in remote_queue if x.get("id") and x.get("dueAt") and canonical(x.get("text") or "")==expected and datetime.fromisoformat(x["dueAt"])==datetime.fromisoformat(r["due"])]
            if len(matches)==1:
                with db:
                    db.execute("UPDATE jobs SET state='scheduled',remote=? WHERE slot=? AND state='uncertain'",(matches[0]["id"],r["slot"]))
                print("RECONCILED exact queued receipt",r["slot"])
        if db.execute("SELECT 1 FROM jobs WHERE state='uncertain'").fetchone():
            raise RuntimeError("Uncertain write with no unique matching receipt; duplicate prevention active.")
    auth=os.getenv("CONNECTED_ON","")
    if auth and (now.date()-date.fromisoformat(auth)).days>=53:
        print("REMINDER: check LinkedIn connection in Buffer and refresh CONNECTED_ON.")
    current=[(s,p) for s,p in zip(agenda(posts),posts)
             if now+timedelta(hours=1)<=s["due"]<=now+timedelta(days=14)]
    if not current:
        print("No new slots inside the next fourteen days.")
        return
    queued=client.queue()
    if len(queued)>=10:
        print("Channel queue full. Waiting.")
        return
    if any(not x.get("dueAt") for x in queued):
        raise RuntimeError("A queued post has no publication time. Check Buffer.")
    busy={datetime.fromisoformat(x["dueAt"]).astimezone(PARIS).date() for x in queued}
    pending={canonical(x.get("text") or "") for x in queued}
    for s,p in current:
        if db.execute("SELECT 1 FROM jobs WHERE slot=?",(s["id"],)).fetchone():
            continue
        if s["due"].date() in busy or canonical(caption(p)) in pending:
            print("HELD",s["id"],"occupied day or duplicate in Buffer")
            continue
        if os.getenv("AI_REVIEW_REQUIRED","false").lower()=="true":
            record=(Path("/extras/state") if p["id"] in ("k261","k262","k263") else STATE)/"ollama-review"/(p["id"]+".json")
            data={k:p[k] for k in ("id","title","caption","alt","sources","lines","takeaway","kind","section","force_annual","icons","number","date","lang") if k in p}
            current_hash=hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
            try:
                proof=json.loads(record.read_text(encoding="utf-8"))
                approved=(proof.get("review_version")==3 and proof.get("digest")==current_hash and proof.get("status")=="pass" and proof.get("model")==os.getenv("OLLAMA_MODEL","qwen3:8b") and bool(proof.get("support")))
            except (OSError,ValueError):
                approved=False
            if not approved:
                print("HELD",s["id"],"Ollama review pending or concerns flagged")
                continue
        try:
            media,sha=check_video(p)
        except (ValueError,OSError) as exc:
            print("HELD",s["id"],str(exc)[:115])
            continue
        if os.getenv("AI_REVIEW_REQUIRED","false").lower()=="true" and proof.get("video_sha256")!=sha:
            print("HELD",s["id"],"video changed since review")
            continue
        if transmit(db,client,s,p,media,sha):
            busy.add(s["due"].date())
            pending.add(canonical(caption(p)))
            queued.append({"dueAt":zulu(s["due"]),"text":caption(p)})
        if len(queued)>=10:
            break
    export(db,now)


def main():
    parser=argparse.ArgumentParser(description="Kubernetes Motion 2027. Preview never sends a request.")
    parser.add_argument("task",nargs="?",default="preview",choices=["discover","verify","plan","preview",
                        "once","loop","resolve","pause","resume","report","count"])
    parser.add_argument("args",nargs="*")
    args=parser.parse_args()
    if args.task in ("plan","preview"):
        return plan(check=args.task=="preview")
    if args.task=="discover":
        return Buffer().discover()
    if args.task=="verify":
        c=Buffer()
        c.verify()
        print("Verified",c.name,"scheduled via Buffer",len(c.queue()),"no uploads or posts")
        return
    if args.task=="once" and mode()=="preview":
        return plan(check=True)
    db=database()
    if args.task=="pause":
        (STATE/"PAUSE").touch()
        return
    if args.task=="resume":
        (STATE/"PAUSE").unlink(missing_ok=True)
        return
    if args.task=="resolve":
        return reconcile(db,*args.args)
    if args.task=="count":
        print(audience(db,NOW(),int(args.args[0])))
        return export(db,NOW())
    if args.task=="report":
        c=Buffer()
        c.verify()
        pinned(db,c)
        return update_report(db,c,NOW())
    if args.task=="once":
        return cycle(db,NOW())
    while True:
        try:
            print(NOW().isoformat(),mode())
            cycle(db,NOW())
        except Exception as e:
            print("ATTENTION",type(e).__name__,str(e)[:150])
        clock.sleep(3600)


if __name__=="__main__":
    main()

