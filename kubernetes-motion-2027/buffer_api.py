"""Personal Buffer API. No LinkedIn session, browser automation or instant share mode."""
import base64
import hashlib
import json
import os
from datetime import datetime
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError
from calendar_plan import zulu, PARIS


class BlockRedirects(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def send(url, headers, data, timeout=100):
    req = Request(url, data=data, headers=headers, method="POST")
    try:
        with build_opener(BlockRedirects).open(req, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} from {req.host}. Check scopes, connection and limits.") from None


CHANNELS = """query Channels($org:OrganizationId!){
channels(input:{organizationId:$org}){
id service type displayName name isDisconnected isLocked isQueuePaused
}}"""
QUEUE = """query Queue($input:PostsInput!){
posts(input:$input,first:20){edges{node{id channelId dueAt text}} pageInfo{hasNextPage}}}"""
CREATE = """mutation Schedule($input:CreatePostInput!){
createPost(input:$input){__typename ... on PostActionSuccess{post{id dueAt status}}
... on MutationError{message}}}"""
REPORT = """query GetPost($id:PostId!){
post(input:{id:$id}){id channelId externalLink status dueAt metricsUpdatedAt
metrics{type value unit}}}"""


class Buffer:
    def __init__(self):
        self.org = os.getenv("BUFFER_ORG_ID", "").strip()
        self.channel = os.getenv("BUFFER_CHANNEL_ID", "").strip()
        self.name = os.getenv("BUFFER_PROFILE_NAME", "").strip()
        key = os.getenv("BUFFER_API_KEY","").strip()
        if not key:
            raise ValueError("Missing BUFFER_API_KEY")
        self.headers = {"Authorization":"Bearer " + key}

    def query(self, query, **variables):
        data = json.dumps(dict(query=query,variables=variables)).encode()
        res = send("https://api.buffer.com",dict(self.headers, **{"Content-Type":"application/json"}),data)
        if res.get("errors") or not res.get("data"):
            raise RuntimeError("GraphQL request failed. Check API schema, channel and key permissions.")
        return res["data"]

    def discover(self):
        orgs = self.query("query {account{organizations{id name}}}")["account"]["organizations"]
        for org in orgs:
            for c in self.query(CHANNELS,org=org["id"])["channels"]:
                if c["service"].lower()=="linkedin" and c["type"].lower()=="profile":
                    print("BUFFER_ORG_ID="+org["id"])
                    print("BUFFER_CHANNEL_ID="+c["id"])
                    print("BUFFER_PROFILE_NAME="+(c["displayName"] or c["name"]))

    def verify(self):
        if not all((self.org,self.name,self.channel)):
            raise ValueError("Run discover first and pin your organization, channel and name")
        items = self.query(CHANNELS,org=self.org)["channels"]
        for c in items:
            if c["id"] != self.channel:
                continue
            if (c["service"].lower(),c["type"].lower())!=("linkedin","profile"):
                raise RuntimeError("Not a personal LinkedIn channel")
            if (c["displayName"] or c["name"]).strip() != self.name:
                raise RuntimeError("Profile mismatch")
            if any(c[v] for v in ("isDisconnected","isLocked","isQueuePaused")):
                raise RuntimeError("Buffer channel unavailable or paused. Verify it in Buffer.")
            return
        raise RuntimeError("Channel outside selected organization")

    def queue(self):
        inp = {"organizationId":self.org,"filter":{"channelIds":[self.channel],"status":["scheduled"]}}
        page = self.query(QUEUE,input=inp)["posts"]
        if page["pageInfo"]["hasNextPage"]:
            raise RuntimeError("More than 20 pending posts. Inspect Buffer before adding more.")
        return [e["node"] for e in page["edges"] if e["node"]["channelId"] == self.channel]

    def upload(self, path, title, *, expected_digest):
        if not path:
            return []
        kind = {".mp4":"video",".pdf":"document"}[path.suffix]
        size = path.stat().st_size
        if not 0 < size <= 100*1024*1024:
            raise ValueError("Unexpected media size")
        def encode(t):
            return base64.b64encode(t.encode()).decode()
        headers = {**self.headers, "Content-Type":"application/offset+octet-stream",
                   "Tus-Resumable":"1.0.0","Upload-Length":str(size),
                   "Upload-Metadata":f"filename {encode(path.name)},organizationId {encode(self.org)}"}
        body = path.read_bytes()
        if hashlib.sha256(body).hexdigest()!=expected_digest:
            raise RuntimeError("File changed before upload. Inspect the local media.")
        asset = send("https://uploads.buffer.com/uploads",headers,body,180)
        if asset.get("status")!="ready" or asset.get("type")!=kind or not asset.get("id"):
            raise RuntimeError("Buffer did not return a ready asset")
        obj = {"id":asset["id"]}
        if kind=="document":
            obj["title"]=title[:90]
        return [{kind:obj}]

    def schedule(self, text, due, assets):
        if due <= datetime.now(PARIS):
            raise ValueError("Past slot. No immediate fallback.")
        obj=dict(text=text, channelId=self.channel, schedulingType="automatic",
                 mode="customScheduled",dueAt=zulu(due),aiAssisted=True,needsApproval=False)
        if assets:
            obj["assets"]=assets
        res=self.query(CREATE,input=obj)["createPost"]
        if res.get("__typename")!="PostActionSuccess" or not res.get("post",{}).get("id"):
            raise RuntimeError("Schedule result needs verification in Buffer. "+str(res.get("__typename")))
        return res["post"]

    def stats(self, post_id):
        row=self.query(REPORT,id=post_id)["post"]
        if row["channelId"]!=self.channel or row["id"]!=post_id:
            raise RuntimeError("Report channel mismatch")
        return row

