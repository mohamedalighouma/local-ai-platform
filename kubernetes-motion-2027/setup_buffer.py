"""Interactive Buffer OAuth API-key configuration. Secret never printed."""
import getpass,json,os,re,sys
from pathlib import Path
from datetime import date
from buffer_api import Buffer,CHANNELS
root=Path("/config")
env=root/".env"
def write(values):
    if any(re.search(r"[\r\n'\x00]",str(v)) for v in values.values()):raise ValueError("Invalid configuration value")
    tmp=root/".env.new"
    if tmp.exists():raise RuntimeError("Previous temporary config exists. Inspect locally.")
    with tmp.open("x",encoding="utf-8") as f:
        for k,v in values.items():f.write(f"{k}='{v}'\n")
    tmp.replace(env)
def read():
    out={}
    if env.exists():
        for l in env.read_text(encoding="utf-8-sig").splitlines():
            if l and not l.startswith("#") and "=" in l:
                k,v=l.split("=",1);out[k]=v.strip().strip("'")
    return out
if sys.argv[1:]==["activate"]:
    result=json.loads((root/"state/probe-confirmation.json").read_text())
    if result.get("status")!="sent" or not result.get("url"):raise SystemExit("No confirmed publication. No activation.")
    cfg=read()
    cfg.update(MODE="live",AI_REVIEW_REQUIRED="true",OLLAMA_MODEL="qwen3:8b")
    write(cfg); print("Live configuration saved; credentials not displayed.")
    raise SystemExit(0)
cfg=read()
key=(sys.stdin.readline().strip() if sys.argv[1:]==["stdin"] else (cfg.get("BUFFER_API_KEY","") or getpass.getpass("Buffer API key (hidden; local only): ").strip()))
if not key or re.search(r"[\s'\x00]",key):raise SystemExit("No valid key supplied.")
os.environ["BUFFER_API_KEY"]=key
c=Buffer()
matches=[]
for org in c.query("query {account{organizations{id name}}}")["account"]["organizations"]:
    for ch in c.query(CHANNELS,org=org["id"])["channels"]:
        name=ch.get("displayName") or ch.get("name") or ""
        if ch["service"].lower()=="linkedin" and ch["type"].lower()=="profile" and re.fullmatch(r"Mohamed\s+Ali\s+Gh?ouma",name.strip(),re.I):
            matches.append((org["id"],ch["id"],name.strip()))
if len(matches)!=1:raise SystemExit("Exactly one matching personal LinkedIn profile required; no posts sent.")
org,channel,name=matches[0]
cfg={"MODE":"preview","BUFFER_API_KEY":key,"BUFFER_ORG_ID":org,"BUFFER_CHANNEL_ID":channel,"BUFFER_PROFILE_NAME":name,"CONNECTED_ON":date.today().isoformat(),"AI_REVIEW_REQUIRED":"true","OLLAMA_MODEL":"qwen3:8b"}
os.environ.update(cfg);c=Buffer();c.verify();print("Verified personal profile:",name,"Queued posts:",len(c.queue()))
write(cfg)
print("Local configuration saved.")
