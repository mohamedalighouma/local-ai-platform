"""Read movie header durations for planning only. No re-approval or publication."""
import sys,sqlite3,json,hashlib,struct
from pathlib import Path
from datetime import datetime,timezone
def walk(f,end,t):
    while f.tell()+8<=end:
        start=f.tell();n,kind=struct.unpack('>I4s',f.read(8))
        if n==1:n=int.from_bytes(f.read(8),'big')
        if not n:n=end-start
        if n<8 or start+n>end:raise ValueError("Malformed media")
        if kind==t:return start+n
        f.seek(start+n)
    raise ValueError('Missing movie header')
def duration(p):
    with p.open('rb') as f:
        end=walk(f,p.stat().st_size,b'moov')
        walk(f,end,b'mvhd')
        v=f.read(1)[0]
        if v not in (0,1):raise ValueError('Check version')
        f.read(3+(16 if v else 8))
        hz=int.from_bytes(f.read(4),'big');ticks=int.from_bytes(f.read(8 if v else 4),'big')
        if not hz or not 1<=ticks/hz<=10800:raise ValueError('Check length')
        return round(ticks*1000/hz)
def main():
 s=Path('/ytstate')
 with sqlite3.connect('file:/ytstate/youtube.sqlite3?mode=ro',uri=True) as db:
    receipts={x:h for x,h in db.execute('select slot,hash from jobs')}
 slots=json.loads((s/'rhythm-calendar.json').read_bytes())
 if len(slots)!=417:raise ValueError('Calendar changed')
 durations=[];prior=[];same=[];total=0
 for i,r in enumerate(slots):
    key=r['id'];p=s/'rhythm-media'/(key+'.mp4');h=receipts.get(key)
    if h and hashlib.sha256(p.read_bytes()).hexdigest()!=h:
        p=s/'media'/(key+'.mp4')
        if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Reconcile receipt-bound file')
        prior.append(i)
    total+=p.stat().st_size
    durations.append(duration(p))
 print(json.dumps(dict(ms=durations,legacy=prior,bytes=total,receipt_count=len(receipts),at=datetime.now(timezone.utc).isoformat(timespec='seconds')),separators=(',',':')))
if __name__=='__main__':main()
