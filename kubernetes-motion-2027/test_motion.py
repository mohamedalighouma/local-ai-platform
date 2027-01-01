"""Standard library tests. All fixtures are local and every write targets a fake Buffer object."""
import contextlib
import csv
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import app
from calendar_plan import agenda, datetime, timedelta, PARIS, zulu, ParisFallback
from buffer_api import Buffer


class FakeBuffer:
    channel="sample"
    def __init__(self):
        self.items=[]
        self.uploads=[]

    def verify(self):
        pass

    def queue(self):
        return list(self.items)

    def upload(self,media,title,expected_digest):
        assert app.digest(media.read_bytes())==expected_digest
        self.uploads.append(media.stem)
        return [{"video":{"id":media.stem}}]

    def schedule(self,caption,due,assets):
        assert assets[0]["video"]["id"]==self.uploads[-1]
        entry=dict(id=str(len(self.items)+1),text=caption,dueAt=zulu(due),status="scheduled")
        self.items.append(entry)
        return entry

    def stats(self,remote):
        return dict(id=remote,channelId=self.channel,status="sent",metrics=[dict(type="impressions",value=73)],
                    metricsUpdatedAt=None,externalLink=None)


class Campaign(unittest.TestCase):
    def setUp(self):
        stack=contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.tmp=Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.folder=self.tmp/"motion"
        self.folder.mkdir()
        self.posts=[dict(id=f"k{i:03}",lang="EN",caption=f"Kubernetes case {i}",alt=f"Scene {i}",
                         sources=["https://kubernetes.io/docs/"]) for i in range(1,261)]
        self.write_copy()
        for p in self.posts[:5]:
            self.video(p)
        stack.enter_context(patch.object(app,"STATE",self.tmp/"state"))
        stack.enter_context(patch.object(app,"MOTION",self.folder))
        stack.enter_context(patch.dict(os.environ,dict(MODE="live", BUFFER_API_KEY="dummy",
            BUFFER_CHANNEL_ID="sample", BUFFER_PROFILE_NAME="Demo",BUFFER_ORG_ID="org"),clear=True))
        self.now=datetime(2026,12,29,13,tzinfo=PARIS)
        self.fake=FakeBuffer()
        stack.enter_context(patch.object(app,"NOW",lambda:self.now))
        stack.enter_context(patch.object(app,"Buffer",lambda:self.fake))
        stack.enter_context(patch("buffer_api.send",side_effect=AssertionError("real request blocked")))
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.db=app.database()
        stack.callback(self.db.close)

    def video(self,p):
        # Structural fixture for the local MP4 header guard. No real video is needed.
        (self.folder/(p["id"]+".mp4")).write_bytes(b"0000ftypisom"+bytes(1024)+p["id"].encode())

    def write_copy(self):
        (self.folder/"copy.json").write_text(json.dumps(self.posts),encoding="utf-8")

    def tick(self):
        app.cycle(self.db,self.now)

    def test_windows_without_zone_database(self):
        windows=ParisFallback()
        for slot in agenda(self.posts):
            when=slot["due"]
            self.assertEqual(zulu(when),zulu(when.replace(tzinfo=windows)))
            self.assertEqual(when.isoformat(),datetime.fromisoformat(zulu(when)).astimezone(windows).isoformat())

    def test_quality_gate_binds_exact_catalog_and_video(self):
        os.environ["AI_REVIEW_REQUIRED"]="true"
        os.environ["OLLAMA_MODEL"]="qwen3:8b"
        folder=app.STATE/"ollama-review"
        folder.mkdir()
        fields=("id","title","caption","alt","sources","lines","takeaway","kind","section","force_annual","icons","number","date","lang")
        def proof(p,version=3,media="ok",status="pass"):
            data={k:p[k] for k in fields if k in p}
            h=app.digest(json.dumps(data,sort_keys=True,ensure_ascii=False).encode())
            sha=app.check_video(p)[1] if media=="ok" else "incorrect"
            (folder/(p["id"]+".json")).write_text(json.dumps(dict(review_version=version,model="qwen3:8b",digest=h,video_sha256=sha,status=status,support=[{"quote":"fixture"}])),encoding="utf-8")
        proof(self.posts[0]);proof(self.posts[1],version=2);proof(self.posts[2],media="bad");proof(self.posts[3],status="hold")
        proof(self.posts[4])
        self.posts[4]["caption"]="Changed after review"
        self.write_copy()
        self.tick()
        self.assertEqual(self.fake.uploads,["k001"])
        proof(self.posts[1]);proof(self.posts[2]);proof(self.posts[3]);proof(self.posts[4])
        self.tick()
        self.assertEqual(len(self.fake.uploads),5)

    def test_extra_editorial_fields(self):
        self.posts[0].update(title="Example",date="2027-01-04",category="networking")
        self.write_copy()
        self.assertEqual(app.inventory()[0]["title"],"Example")
        self.assertEqual(app.inventory()[0]["date"],"2027-01-04")

    def test_calendar_december_start(self):
        items=list(agenda(app.inventory()))
        self.assertEqual(len(items),260)
        self.assertEqual(len({s["due"].date() for s in items}),260)
        self.assertTrue(all(s["due"].weekday()<5 and s["lang"]=="EN" for s in items))
        self.assertEqual(zulu(items[0]["due"]),"2026-12-30T07:15:00Z")
        self.assertEqual(zulu(items[63]["due"]),"2027-03-29T06:15:00Z")
        self.assertEqual(zulu(items[-1]["due"]),"2027-12-28T11:15:00Z")

    def test_default_offline_and_partial_zip(self):
        del os.environ["MODE"]
        with patch.object(app,"Buffer",side_effect=AssertionError("network not allowed")):
            self.tick()
        result=json.loads((app.STATE/"preview.json").read_text())
        self.assertEqual(sum(r["status"]=="ready" for r in result),5)
        self.assertEqual((app.STATE/"outbox"/"k001.txt").read_text(),self.posts[0]["caption"])
        with (app.STATE/"calendar.csv").open(encoding="utf-8-sig") as file:
            self.assertEqual(len(list(csv.reader(file))),261)
        self.assertFalse(self.db.execute("SELECT * FROM jobs").fetchall())

    def test_full_preview_including_duplicate(self):
        for p in self.posts[5:]:
            self.video(p)
        self.assertTrue(all(row["status"]=="ready" for row in app.plan(True)))
        (self.folder/"k260.mp4").write_bytes((self.folder/"k001.mp4").read_bytes())
        self.assertEqual(app.plan(True)[-1]["status"],"duplicate of k001")

    def test_week_and_restart(self):
        self.tick()
        self.tick()
        with contextlib.closing(app.database()) as second:
            app.cycle(second,self.now)
        self.assertEqual(self.fake.uploads,["k001","k002","k003","k004","k005"])
        self.assertEqual(len(self.fake.items),5)
        self.assertEqual(self.fake.items[0]["text"],self.posts[0]["caption"])
        self.now+=timedelta(days=7)
        self.tick()
        self.assertEqual(json.loads((app.STATE/"week.json").read_text())["sent"],5)

    def test_missing_and_invalid_are_isolated(self):
        (self.folder/"k001.mp4").unlink()
        (self.folder/"k003.mp4").write_bytes(b"broken")
        self.tick()
        self.assertEqual(self.fake.uploads,["k002","k004","k005"])
        self.video(self.posts[0])
        self.tick()
        self.assertEqual(self.fake.uploads[-1],"k001")

    def test_queue_and_duplicate_guards(self):
        self.fake.items=[dict(dueAt="2026-12-30T18:00:00Z",text="unrelated"),
                         dict(dueAt="2027-01-09T15:00:00Z",text="  KUBERNETES CASE 3   ")]
        (self.folder/"k005.mp4").write_bytes((self.folder/"k002.mp4").read_bytes())
        self.tick()
        self.assertEqual(self.fake.uploads,["k002","k004"])

    def test_pause_queue_limit_and_late(self):
        (app.STATE/"PAUSE").touch()
        self.tick()
        (app.STATE/"PAUSE").unlink()
        self.fake.items=[{}]*10
        self.tick()
        self.fake.items=[]
        self.now=datetime(2027,1,5,11,45,tzinfo=PARIS)
        self.tick()
        self.assertFalse(self.fake.uploads)

    def test_exact_uncertain_receipt_auto_reconciles(self):
        real=self.fake.schedule
        def committed_then_timeout(*a,**kw):
            real(*a,**kw)
            raise TimeoutError()
        with patch.object(self.fake,"schedule",side_effect=committed_then_timeout),self.assertRaises(TimeoutError):
            self.tick()
        self.tick()
        self.assertEqual(self.fake.uploads.count("k001"),1)
        self.assertEqual(self.db.execute("SELECT state FROM jobs WHERE slot='k001'").fetchone()[0],"scheduled")
        self.assertEqual(len(self.fake.items),5)

    def test_failed_upload_retries_without_duplicate_post(self):
        with patch.object(self.fake,"upload",side_effect=TimeoutError()),self.assertRaises(TimeoutError):
            self.tick()
        self.assertFalse(self.db.execute("SELECT * FROM jobs").fetchall())
        self.tick()
        self.assertEqual(len(self.fake.items),5)

    def test_uncertain_never_retries(self):
        with patch.object(self.fake,"schedule",side_effect=TimeoutError()),self.assertRaises(TimeoutError):
            self.tick()
        with self.assertRaises(RuntimeError):
            self.tick()
        self.assertEqual(self.fake.uploads,["k001"])
        app.reconcile(self.db,"k001","skip")
        self.tick()
        self.assertEqual(self.fake.uploads.count("k001"),1)

    def test_wrong_profile_or_order(self):
        self.tick()
        self.fake.channel="other"
        with self.assertRaises(ValueError):
            self.tick()
        self.fake.channel="sample"
        self.posts.reverse()
        self.write_copy()
        with self.assertRaises(ValueError):
            self.tick()

    def test_invalid_copy(self):
        for k,bad in [("id","../escape"),("id","k002"),("lang","FR"),("caption"," Kubernetes CASE 2 "),
                      ("caption","x"*3001),("alt",""),("sources",["javascript:alert()"])]:
            with patch.dict(self.posts[0],{k:bad}),self.assertRaises(ValueError):
                self.write_copy()
                app.inventory()

    def test_profile_only(self):
        b=Buffer()
        channel=dict(id="sample",type="profile",service="linkedin",displayName="Demo",isDisconnected=False,
                     isLocked=False,isQueuePaused=False)
        b.query=lambda *a,**kw: {"channels":[channel]}
        b.verify()
        for k,v in [("type","page"),("service","other"),("displayName","Unknown"),("isQueuePaused",True),
                    ("isLocked",True),("isDisconnected",True),("id","other")]:
            with patch.dict(channel,{k:v}),self.assertRaises(RuntimeError):
                b.verify()

    def test_mock_api_payloads(self):
        b=Buffer()
        video=self.folder/"k001.mp4"
        with self.assertRaises(RuntimeError):
            b.upload(video,"title",expected_digest="wrong")
        with patch("buffer_api.send",return_value=dict(status="ready",type="video",id="asset")):
            files=b.upload(video,"title",expected_digest=app.digest(video.read_bytes()))
        self.assertEqual(files,[{"video":{"id":"asset"}}])
        raw={"data":{"createPost":{"__typename":"PostActionSuccess","post":{"id":"ok","status":"scheduled"}}}}
        with patch("buffer_api.send",return_value=raw) as req:
            b.schedule("example",datetime(2099,12,15,12,tzinfo=PARIS),files)
            obj=json.loads(req.call_args.args[2])["variables"]["input"]
            self.assertEqual((obj["mode"],obj["schedulingType"]),("customScheduled","automatic"))
            self.assertEqual(obj["assets"],files)


if __name__=="__main__":
    unittest.main()
