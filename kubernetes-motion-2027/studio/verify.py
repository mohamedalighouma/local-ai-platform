"""Offline decoding and motion test. Only run on your own rendered files."""
from pathlib import Path
import json, csv, os, re, subprocess, hashlib, concurrent.futures, collections, statistics
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
def inspect(post):
    key=post['id']
    if not re.fullmatch('[a-z0-9_-]+',key): raise ValueError('Unsafe file name')
    path=ROOT/'motion'/(key+'.mp4')
    # Ignore all motion in the header and footer. Only compare the educational diagram.
    cmd=['ffmpeg','-nostdin','-xerror','-v','info','-threads','1','-i',str(path),'-an','-filter_threads','1',
         '-vf','fps=3,crop=1080:828:0:250,scale=180:138:flags=area,format=gray','-f','rawvideo','-']
    res=subprocess.run(cmd,capture_output=True,check=True)
    stream=next(l for l in res.stderr.decode(errors='replace').splitlines() if 'Video: h264' in l)
    if '1080x1350' not in stream or 'yuv420p' not in stream:raise RuntimeError('Unexpected video variant: '+key)
    n=180*138
    frames=[res.stdout[i:i+n] for i in range(0,len(res.stdout),n)]
    seconds=12 if post['number']<=4 else 9
    if len(frames)!=seconds*3 or len(frames[-1])!=n: raise RuntimeError('Unexpected frame count: '+key)
    # Differences must exceed 24/255 in a changing region of the figure.
    changes=[sum(abs(x-y)>24 for x,y in zip(prev,now)) for prev,now in zip(frames,frames[1:])]
    peak=max(changes)
    if peak<8 or len(set(frames))<5:raise RuntimeError('No material movement: '+key)
    return [post['number'],post['date'],key,'H.264',1080,1350,seconds,len(frames),peak,hashlib.sha256(path.read_bytes()).hexdigest()]
if __name__=='__main__':
    a=json.loads((ROOT/'motion'/'copy.json').read_text(encoding='utf-8'))
    assert len(a)==260
    assert all(p['lang']=='EN' and p['number']==i+1 and date.fromisoformat(p['date']).weekday()==i%5 for i,p in enumerate(a))
    for k in ('id','title','date','caption','alt'):assert len({p[k] for p in a})==260,k
    weeks=collections.Counter(date.fromisoformat(p['date']).isocalendar()[:2] for p in a)
    assert len(weeks)==52 and set(weeks.values())=={5}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        report=list(pool.map(inspect,a))
    assert len(set(q[-1] for q in report))==260
    (ROOT/'state').mkdir(exist_ok=True)
    with (ROOT/'state'/'video-qa.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['No','Date','ID','Codec','Width','Height','Seconds','Samples','Peak changed pixels in sampled diagram','SHA256'])
        out.writerows(report)
    print('All 260 unique MP4s decoded. All 52 weeks verified. All 260 diagrams contain motion.')
