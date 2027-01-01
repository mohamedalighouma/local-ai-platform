"""Optional, read-only LinkedIn audience measurement and local 7-day post summaries."""
from datetime import timedelta, datetime
from pathlib import Path
from statistics import median
import csv
import json
import os
import re
from urllib.request import build_opener,Request
from buffer_api import BlockRedirects
from calendar_plan import zulu


def fetch_count():
    token=os.environ["LINKEDIN_STATS_TOKEN"]
    version=os.environ.get("LINKEDIN_STATS_VERSION","")
    if not re.fullmatch(r"20\d{2}(?:0[1-9]|1[0-2])",version):
        raise ValueError("Provide a currently supported LinkedIn API version")
    headers={"Authorization":"Bearer "+token, "X-Restli-Protocol-Version":"2.0.0",
             "Linkedin-Version":version,"Content-Type":"application/json"}
    req=Request("https://api.linkedin.com/rest/memberFollowersCount?q=me", headers=headers)
    with build_opener(BlockRedirects).open(req,timeout=20) as f:
        n=json.load(f)["elements"][0]["memberFollowersCount"]
    if type(n)!=int or n<0:
        raise ValueError("Unexpected response")
    return n


def audience(db,now,manual=None):
    db.execute("CREATE TABLE IF NOT EXISTS audience(day TEXT PRIMARY KEY, n INTEGER, origin TEXT)")
    today=now.date()
    current=today.isoformat()
    value=lambda d:db.execute("SELECT n FROM audience WHERE day=?",(d.isoformat(),)).fetchone()
    if manual is not None:
        if type(manual)!=int or not 0<=manual<=999999999:
            raise ValueError("Invalid count")
        with db:
            db.execute("INSERT OR REPLACE INTO audience VALUES(?,?,?)",(current,manual,"manual"))
    elif not value(today) and os.getenv("LINKEDIN_STATS_TOKEN"):
        try:
            n=fetch_count()
            with db:
                db.execute("INSERT OR IGNORE INTO audience VALUES(?,?,?)",(current,n,"authorized API"))
        except Exception as e:
            print("Optional stats unavailable",type(e).__name__)
    with db:
        db.execute("DELETE FROM audience WHERE day<?",((today-timedelta(days=35)).isoformat(),))
    row=db.execute("SELECT * FROM audience ORDER BY day DESC LIMIT 1").fetchone()
    if not row:
        return None
    d=datetime.fromisoformat(row[0]).date()
    result={"as_of":row[0],"followers":row[1],"remaining":max(0,50000-row[1]),"origin":row[2]}
    for days in [7,28]:
        past=value(d-timedelta(days=days))
        result[f"net_{days}d"]=row[1]-past[0] if past else None
    return result


def compare(db,state,now):
    """Freeze first available measurement around age 7d. Missing fields are kept empty."""
    db.execute("""CREATE TABLE IF NOT EXISTS snapshot(
        slot TEXT PRIMARY KEY, day TEXT, lang TEXT, format TEXT, impressions REAL,
        saves REAL, comments REAL, measured TEXT)""")
    for row in db.execute("SELECT * FROM jobs WHERE state='sent' AND metrics_at IS NOT NULL"):
        age=datetime.fromisoformat(row["metrics_at"])-datetime.fromisoformat(row["due"])
        if not timedelta(days=7)<=age<timedelta(days=9):
            continue
        data=json.loads(row["metrics"])
        def numeric(k):
            v=data.get(k)
            return v if type(v) in (float,int) and v>=0 else None
        if not numeric("impressions"):
            continue
        with db:
            db.execute("INSERT OR IGNORE INTO snapshot VALUES(?,?,?,?,?,?,?,?)",(
                row["slot"],row["due"],json.loads(row["details"])["lang"],row["fmt"],
                numeric("impressions"),numeric("saves"),numeric("comments"),row["metrics_at"]))
    rows=db.execute("SELECT * FROM snapshot WHERE day>=? ORDER BY day",
                    (zulu(now-timedelta(days=42)),)).fetchall()
    groups={}
    with (Path(state)/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        out=csv.writer(f)
        out.writerow(["Slot","Due (UTC)","Language","Format","Impressions","Saves","Comments","Metrics timestamp"])
        for r in rows:
            out.writerow(list(r))
            for k in ("lang","format"):
                groups.setdefault(r[k],[]).append(r)
    result={}
    for group,entries in groups.items():
        score=dict(n=len(entries),median_impressions=median(r["impressions"] for r in entries))
        for k in ("saves","comments"):
            rates=[r[k]*1000/r["impressions"] for r in entries if r[k] is not None]
            score[k+"_n"]=len(rates)
            score[k+"_per_1000_median"]=round(median(rates),2) if len(rates)>=4 else None
        result[group]=score
    return result

