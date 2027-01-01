"""Reproduce the 2027 season locally. No network or credentials used."""
from io import BytesIO
from pathlib import Path
import fitz, sys, json, os, time, subprocess, argparse, tempfile
from concurrent.futures import ProcessPoolExecutor
from features import *
def vector(post,frames):
    stream=BytesIO()
    canvas=Canvas(stream,pagesize=(W,H),pageCompression=0,invariant=1)
    canvas.setTitle(post['title']+' | Kubernetes')
    canvas.setAuthor('Mohamed Ali Ghouma')
    for t in frames:
        setup(canvas)
        if post['id'] in FEATURES and not post.get('force_annual'):FEATURES[post['id']](t)
        else:
            from season import annual
            annual(post,t)
        canvas.showPage()
    canvas.save()
    return fitz.open(stream=stream.getvalue(),filetype='pdf')
def poster(post,target,t=.15):
    with vector(post,[t]) as doc:
        pix=doc[0].get_pixmap(matrix=fitz.Matrix(.72,.72))
        pix.save(str(target))
def movie(task):
    p,root=task
    start=time.monotonic()
    target=root/(p['id']+'.mp4')
    part=target.with_suffix('.tmp.mp4')
    special=p['id'] in FEATURES and not p.get('force_annual')
    fps=24 if special else 15
    frames=fps*(12 if special else 9)
    options=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1350','-r',str(fps),'-i','-','-an','-filter_threads','1','-c:v','libx264','-threads','1','-preset','veryfast' if special else 'veryfast','-crf','16','-pix_fmt','yuv420p','-g',str(frames),'-movflags','+faststart','-metadata','title='+p['title'],'-metadata','artist=Mohamed Ali Ghouma',str(part)]
    with vector(p,[n/frames for n in range(frames)]) as doc,subprocess.Popen(options,stdin=subprocess.PIPE) as proc:
        for page0 in doc:
            pix=page0.get_pixmap()
            proc.stdin.write(pix.samples_mv)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('ffmpeg failed')
    part.replace(target)
    return (p['id'],round(time.monotonic()-start,1),target.stat().st_size)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--catalog',type=Path,default=ROOT.parent/'motion'/'copy.json')
    parser.add_argument('--output',type=Path,default=ROOT.parent/'motion')
    parser.add_argument('--jobs',type=int,default=2)
    parser.add_argument('--first',type=int,default=1)
    parser.add_argument('--last',type=int,default=260)
    parser.add_argument('--posters',action='store_true')
    parser.add_argument('--time',type=float,default=.157)
    parser.add_argument('--replace',action='store_true')
    args=parser.parse_args()
    posts=json.loads(args.catalog.read_text(encoding='utf-8'))
    args.output.mkdir(parents=True,exist_ok=True)
    buttons=[]
    for p in posts[args.first-1:args.last]:
        if not re.fullmatch(r'[a-z0-9_-]+',p['id']):raise ValueError('Unsafe media ID')
        if args.posters:poster(p,args.output/(p['id']+'.png'),args.time)
        elif args.replace or not (args.output/(p['id']+'.mp4')).exists():buttons.append((p,args.output))
    if buttons:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            for status in pool.map(movie,buttons):print(*status,flush=True)
if __name__=='__main__':main()
