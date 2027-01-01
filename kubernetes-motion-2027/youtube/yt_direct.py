"""Official YouTube Data API only; local OAuth and resumable uploads."""
import base64,hashlib,hmac,http.server,json,os,secrets,urllib.parse,urllib.request,urllib.error,time
from pathlib import Path
from yt_common import *
SECRET=Path("/ytsecrets"); CLIENT=SECRET/"client_secret.json"; TOKEN=SECRET/"token.json"
CHANNEL=os.environ["YOUTUBE_CHANNEL_ID"]
SCOPES="https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"
API="https://youtube.googleapis.com/youtube/v3/"
def load_client():
    if not CLIENT.is_file():raise RuntimeError("YouTube OAuth desktop client not configured")
    c=json.loads(CLIENT.read_text(encoding="utf-8-sig"))
    c=c.get("installed")
    if not c:raise RuntimeError("A Google Desktop OAuth client is required")
    return c
class YouTubeHTTPError(RuntimeError):
    def __init__(self,status,reason):
        self.status=int(status);self.reason=reason
        super().__init__("YouTube API HTTP "+str(self.status)+" "+self.reason)

def safe_request(url,data=None,headers=None,method=None,timeout=120):
    req=urllib.request.Request(url,data=data,headers=headers or {},method=method)
    try:
        with urllib.request.urlopen(req,timeout=timeout) as response:
            return response.status,dict(response.headers),response.read()
    except urllib.error.HTTPError as e:
        if e.code==308:return 308,dict(e.headers),b""
        reason="other"
        try:
            body=json.loads(e.read(65536))
            reasons={x.get("reason") for x in body.get("error",{}).get("errors",[]) if isinstance(x,dict)}
            for known in ("uploadLimitExceeded","quotaExceeded","dailyLimitExceeded","dailyLimitExceededUnreg","rateLimitExceeded","userRateLimitExceeded","backendError","forbidden","insufficientPermissions","invalidPublishAt","invalidTitle","invalidDescription","invalidCategoryId","authError"):
                if known in reasons:
                    reason=known;break
        except Exception:
            pass
        raise YouTubeHTTPError(e.code,reason) from None
def token_exchange(payload):
    return json.loads(safe_request("https://oauth2.googleapis.com/token",urllib.parse.urlencode(payload).encode(),{"Content-Type":"application/x-www-form-urlencoded"})[2])
def auth():
    c=load_client();state=secrets.token_urlsafe(32);verifier=secrets.token_urlsafe(64)
    challenge=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    redirect="http://127.0.0.1:8765/"
    params={"client_id":c["client_id"],"redirect_uri":redirect,"response_type":"code","scope":SCOPES,"access_type":"offline","prompt":"consent","state":state,"code_challenge":challenge,"code_challenge_method":"S256"}
    result={}
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def do_GET(self):
            q=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if not hmac.compare_digest(q.get("state",[""])[0],state) or not q.get("code"):
                self.send_response(400);self.end_headers();self.wfile.write(b"Authorization not completed. Return to the Windows terminal.");return
            result["code"]=q["code"][0]
            self.send_response(200);self.end_headers();self.wfile.write(b"Authorization received. Return to the Windows terminal.")
    server=http.server.HTTPServer(("0.0.0.0",8765),Handler);server.timeout=2
    print("Open this Google authorization URL in your browser and choose the existing dali YouTube channel:\nhttps://accounts.google.com/o/oauth2/v2/auth?"+urllib.parse.urlencode(params),flush=True)
    until=time.monotonic()+300
    while not result and time.monotonic()<until:server.handle_request()
    server.server_close()
    if not result:raise RuntimeError("Authorization timed out")
    ts=token_exchange({"client_id":c["client_id"],"client_secret":c.get("client_secret",""),"code":result["code"],"code_verifier":verifier,"grant_type":"authorization_code","redirect_uri":redirect})
    if not ts.get("refresh_token"):raise RuntimeError("Google did not issue offline authorization")
    ts["expires_at"]=time.time()+ts.get("expires_in",3600)
    verify(ts["access_token"])
    write(TOKEN,ts)
    print("Verified authorized YouTube channel dali. Offline token saved locally.")
def access():
    if not TOKEN.is_file():raise RuntimeError("YouTube OAuth authorization required")
    c=load_client();t=json.loads(TOKEN.read_text())
    if time.time()>t.get("expires_at",0)-120:
        u=token_exchange({"client_id":c["client_id"],"client_secret":c.get("client_secret",""),"refresh_token":t["refresh_token"],"grant_type":"refresh_token"})
        t.update(u);t["expires_at"]=time.time()+u.get("expires_in",3600);write(TOKEN,t)
    return t["access_token"]
def api(token,path,params):
    return json.loads(safe_request(API+path+"?"+urllib.parse.urlencode(params),headers={"Authorization":"Bearer "+token})[2])
def verify(token):
    response=api(token,"channels",{"part":"id,snippet","mine":"true"})
    if CHANNEL not in {x["id"] for x in response.get("items",[])}:
        raise RuntimeError("Wrong YouTube channel; expected dali")
def insert_session(token,s,m,file):
    body={"snippet":{"title":s["title"],"description":m["description"],"categoryId":"27","defaultLanguage":"en","defaultAudioLanguage":"en","tags":["Kubernetes","DevOps","Kubernetes tutorial"]},"status":{"privacyStatus":"private","publishAt":s["due"],"selfDeclaredMadeForKids":False,"containsSyntheticMedia":True,"license":"youtube","embeddable":True}}
    url="https://youtube.googleapis.com/upload/youtube/v3/videos?"+urllib.parse.urlencode({"uploadType":"resumable","part":"snippet,status","notifySubscribers":"true"})
    _,headers,_=safe_request(url,json.dumps(body).encode(),{"Authorization":"Bearer "+token,"Content-Type":"application/json; charset=UTF-8","X-Upload-Content-Length":str(file.stat().st_size),"X-Upload-Content-Type":"video/mp4"})
    loc=next((v for k,v in headers.items() if k.lower()=="location"),None)
    if not loc or urllib.parse.urlsplit(loc).hostname not in ("youtube.googleapis.com","www.googleapis.com","upload.youtube.com"):raise RuntimeError("Unexpected YouTube upload session")
    return loc
def upload(token,url,file):
    # A saved resumable URL is a sensitive token; never printed or included in reports.
    total=file.stat().st_size
    status,headers,body=safe_request(url,b"",{"Authorization":"Bearer "+token,"Content-Length":"0","Content-Range":f"bytes */{total}"},"PUT",timeout=120)
    if status in (200,201):return json.loads(body)
    if status!=308:raise RuntimeError("Unexpected upload status")
    rng=next((v for k,v in headers.items() if k.lower()=="range"),"")
    offset=int(rng.rsplit("-",1)[1])+1 if rng else 0
    with file.open("rb") as f:
        f.seek(offset)
        while offset<total:
            data=f.read(8*1024*1024);end=offset+len(data)-1
            status,headers,body=safe_request(url,data,{"Authorization":"Bearer "+token,"Content-Type":"video/mp4","Content-Length":str(len(data)),"Content-Range":f"bytes {offset}-{end}/{total}"},"PUT",timeout=180)
            if status in (200,201):return json.loads(body)
            if status!=308:raise RuntimeError("Unexpected resumable response")
            rng=next((v for k,v in headers.items() if k.lower()=="range"),"")
            offset=int(rng.rsplit("-",1)[1])+1 if rng else 0
            f.seek(offset)
    raise RuntimeError("Upload outcome requires verification")
def stats(token,id):return api(token,"videos",{"part":"snippet,status,statistics","id":id}).get("items",[])
if __name__=="__main__":auth()
