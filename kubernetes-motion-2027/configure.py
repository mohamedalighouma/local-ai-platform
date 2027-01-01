"""Local setup helper. Uses the user's Docker Compose, never sends a secret on a command line."""
import getpass
import datetime as dt
import os
from pathlib import Path
import subprocess
import shutil

HERE=Path(__file__).resolve().parent
ENV=HERE/".env"
os.chdir(HERE)


def run(*args, capture=False):
    return subprocess.run(["docker","compose",*args],check=True,text=True,
                          stdout=subprocess.PIPE if capture else None).stdout


def write(settings):
    for k,v in settings.items():
        if any(c in str(v) for c in "\r\n'\0"):
            raise ValueError(f"Unexpected character in {k}. Edit .env manually.")
    tmp=HERE/".config.tmp"
    fd=os.open(str(tmp),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,"w",encoding="utf-8",newline="\n") as f:
        for k,v in settings.items():
            f.write(f"{k}='{v}'\n")
    tmp.replace(ENV)


def configure():
    if ENV.exists():
        print(".env already exists. Your settings were preserved. See README.md for updates.")
        return
    if not shutil.which("docker"):
        raise SystemExit("Install and start Docker Desktop first.")
    run("version")
    print("Link your personal LinkedIn profile in Buffer. Create a personal API key in Settings > API.")
    print("Scopes: account:read, posts:read, posts:write, assets:write. Keep the key private.")
    key=getpass.getpass("Buffer API key (hidden): ").strip()
    if not key:
        raise SystemExit("No key supplied. Nothing written.")
    raw=input("Actual date LinkedIn was connected to Buffer YYYY-MM-DD [today]: ").strip()
    connected=dt.date.fromisoformat(raw) if raw else dt.date.today()
    settings=dict(MODE="preview",BUFFER_API_KEY=key,CONNECTED_ON=connected.isoformat())
    write(settings)
    run("build","writer")
    run("run","--rm","--entrypoint","python","writer","-m","unittest","-v")
    text=run("run","--rm","-T","writer","discover",capture=True)
    profiles=[]
    for line in text.splitlines():
        k,_,v=line.partition("=")
        if k=="BUFFER_ORG_ID": profiles.append({})
        if k in ["BUFFER_ORG_ID","BUFFER_CHANNEL_ID","BUFFER_PROFILE_NAME"] and profiles:
            profiles[-1][k]=v
    if not profiles:
        raise SystemExit("No personal LinkedIn profile available. Check connection. Preview mode retained.")
    for i,p in enumerate(profiles,1):
        print(i, p.get("BUFFER_PROFILE_NAME"),p.get("BUFFER_CHANNEL_ID"))
    choice=input("Choose your own profile number, or press Enter to stop: ").strip()
    if not choice.isdigit() or not 1<=int(choice)<=len(profiles):
        return
    settings.update(profiles[int(choice)-1])
    write(settings)
    run("run","--rm","writer","verify")
    run("run","--rm","writer","preview")
    print("Review state/calendar.csv, state/preview.json and motion/ before enabling publishing.")
    print("LIVE enables automatic posting to",settings["BUFFER_PROFILE_NAME"],"for the 2027 season.")
    print("Each missing episode is held until its file appears or the slot closes.")
    if input("Type LIVE to publish automatically via Buffer, or Enter to stay in preview: ").strip()=="LIVE":
        settings["MODE"]="live"
        write(settings)
        run("up","-d","writer")
        print("Writer started. Check Buffer's scheduled queue and docker compose logs writer.")


if __name__=="__main__":
    configure()
