"""Original portfolio-branded animated technical diagrams. Silent, 4:5 H.264."""
from pathlib import Path
from functools import lru_cache
import math, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=864,1080,24
INK,PAPER,MINT,AMBER,GREEN="#10273a","#f8f8f4","#8defcb","#ffb970","#00695d"
MUTED="#b4cbd7"; PANEL="#1a384b"; LINE="#54788d"
FONT_DIR=Path(os.getenv("DEVOPS_FONT_DIR","/usr/share/fonts/truetype/dejavu"))
@lru_cache(maxsize=128)
def font(size,kind="regular"):
    return ImageFont.truetype(str(FONT_DIR/{"regular":"Inter_400Regular.ttf","bold":"Inter_700Bold.ttf","mono":"DMMono_400Regular.ttf"}[kind]),size)
def wrap(d,txt,width,maxlines,size,minsize,kind="regular"):
    for n in range(size,minsize-1,-1):
        f=font(n,kind); rows=[]; line=""
        for word in txt.split():
            test=(line+" "+word).strip()
            if d.textlength(test,font=f)>width:
                if not line: break
                rows.append(line); line=word
            else: line=test
        else:
            if line: rows.append(line)
            if len(rows)<=maxlines and all(d.textlength(row,font=f)<=width for row in rows): return rows,f
    raise ValueError("Text overflow: "+txt)
def textblock(d,x,y,txt,width,maxlines,size,minsize,kind,color,spacing=1.19):
    rows,f=wrap(d,txt,width,maxlines,size,minsize,kind)
    for i,row in enumerate(rows): d.text((x,y+i*f.size*spacing),row,font=f,fill=color,anchor="lt")
    return y+len(rows)*f.size*spacing
def validate_visual(slide):
    nodes=slide["nodes"]; edges=slide["edges"]
    if len(nodes)!=4 or not 1<=len(edges)<=4: raise ValueError("Diagram requires 4 nodes, 1-4 edges")
    for n in nodes:
        if n["tone"] not in ("neutral","good","warn") or not 1<=len(n["label"])<=24 or not 1<=len(n["status"])<=30: raise ValueError("Invalid node")
    pairs=set()
    for e in edges:
        a,b=e["start"],e["end"]
        if type(a)!=int or type(b)!=int or not 0<=a<=3 or not 0<=b<=3 or a==b or (a,b) in pairs or e["state"] not in ("flow","blocked","link"): raise ValueError("Invalid edge")
        pairs.add((a,b))
    return slide
def clip(a,b,hw=158,hh=80):
    dx=b[0]-a[0];dy=b[1]-a[1]
    k=min(hw/abs(dx) if dx else 1e9,hh/abs(dy) if dy else 1e9)
    return (a[0]+dx*k,a[1]+dy*k)
def arrow(d,a,b,state,t):
    x,y=clip(a,b); X,Y=clip(b,a)
    dx,dy=X-x,Y-y; length=math.hypot(dx,dy); ux,uy=dx/length,dy/length
    color=AMBER if state=="blocked" else MINT if state=="flow" else LINE
    if state=="blocked":
        for z in range(0,int(length),18):
            end=min(length,z+10);d.line((x+ux*z,y+uy*z,x+ux*end,y+uy*end),fill=color,width=3)
        mx,my=(x+X)/2,(y+Y)/2
        d.ellipse((mx-14,my-14,mx+14,my+14),fill=INK,outline=AMBER,width=2)
        d.line((mx-6,my-6,mx+6,my+6),fill=AMBER,width=3);d.line((mx-6,my+6,mx+6,my-6),fill=AMBER,width=3)
    else:
        d.line((x,y,X,Y),fill=color,width=3)
        d.polygon([(X,Y),(X-13*ux+7*uy,Y-13*uy-7*ux),(X-13*ux-7*uy,Y-13*uy+7*ux)],fill=color)
        if state=="flow":
            for phase in (0,.5):
                p=(t*.8+phase)%1;cx=x+dx*p;cy=y+dy*p
                d.ellipse((cx-8,cy-8,cx+8,cy+8),fill=MINT,outline=INK,width=2)
def frame(post,index,t,duration):
    slide=validate_visual(post["slides"][index]); im=Image.new("RGB",(W,H),INK);d=ImageDraw.Draw(im)
    for x in range(0,W,28):
        for y in range(0,H,28): d.ellipse((x,y,x+1,y+1),fill="#29475a")
    d.rounded_rectangle((36,30,828,1048),radius=29,fill=INK,outline="#39586a",width=2)
    d.text((66,65),"KUBERNETES / FIELD NOTES",font=font(22,"mono"),fill=MINT,anchor="lt")
    d.text((798,65),f"{index+1:02}/04",font=font(22,"mono"),fill=MUTED,anchor="rt")
    for j in range(4):
        x=66+j*186;d.rounded_rectangle((x,112,x+174,120),radius=4,fill="#29475a")
        p=1 if j<index else min(1,max(.02,t/duration)) if j==index else 0
        if p: d.rounded_rectangle((x,112,x+174*p,120),radius=4,fill=MINT)
    d.text((66,150),post["topic"].upper(),font=font(20,"mono"),fill=AMBER,anchor="lt")
    for title_size in range(61,37,-3):
        title_rows,tf=wrap(d,slide["title"],732,2,title_size,35,"bold")
        y=194+len(title_rows)*tf.size*1.19
        body_rows,bf=wrap(d,slide["text"],732,3,33,23)
        if y+18+len(body_rows)*bf.size*1.19<=445: break
    else: raise ValueError("Heading and body overflow")
    for k,row in enumerate(title_rows): d.text((66,194+k*tf.size*1.19),row,font=tf,fill=PAPER,anchor="lt")
    for k,row in enumerate(body_rows): d.text((66,y+18+k*bf.size*1.19),row,font=bf,fill=MUTED,anchor="lt")
    d.rounded_rectangle((56,455,808,917),radius=18,fill="#142f43",outline="#426276",width=2)
    centers=[(243,575),(621,575),(243,799),(621,799)]
    for e in slide["edges"]: arrow(d,centers[e["start"]],centers[e["end"]],e["state"],t)
    for (cx,cy),node in zip(centers,slide["nodes"]):
        tone=node["tone"]; col={"neutral":LINE,"good":MINT,"warn":AMBER}[tone]
        d.rounded_rectangle((cx-158,cy-80,cx+158,cy+80),radius=15,fill=PANEL,outline=col,width=3)
        d.rounded_rectangle((cx-140,cy-62,cx-124,cy-46),radius=4,fill=col)
        rows,f=wrap(d,node["label"],264,2,33,24,"bold")
        label_y=cy-40
        for i,row in enumerate(rows):d.text((cx,label_y+i*f.size*1.12),row,font=f,fill=PAPER,anchor="mt")
        rows,f=wrap(d,node["status"],280,2,25,20,"mono")
        status_y=cy+15
        for i,row in enumerate(rows):d.text((cx,status_y+i*f.size*1.1),row,font=f,fill=col if tone!="neutral" else MUTED,anchor="mt")
    d.line((66,947,798,947),fill="#45677a",width=2)
    d.text((66,975),"Mohamed Ali Ghouma",font=font(25,"bold"),fill=PAPER,anchor="lt")
    d.text((66,1009),"mohamedalighouma.github.io",font=font(19,"mono"),fill=MINT,anchor="lt")
    d.text((798,980),"kubernetes.io",font=font(20,"mono"),fill=MUTED,anchor="rt")
    return im
def render(post,output):
    if post["lang"]!="en" or len(post["slides"])!=4: raise ValueError("English, four scenes required")
    dest=Path(output).resolve();dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.suffix!=".mp4": raise ValueError("MP4 only")
    for i in range(4): frame(post,i,0,5)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        target=Path(tmp)/"video.mp4"
        cmd=["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","pipe:0","-an","-c:v","libx264","-preset","veryfast","-crf","20","-threads","3","-pix_fmt","yuv420p","-movflags","+faststart","-y",str(target)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for i,s in enumerate(post["slides"]):
                duration=max(5.5,min(8,.8+.32*len((s["title"]+" "+s["text"]).split())))
                # Static frame drawn once, animate only moving packet paths by rendering at 12 fps and duplicating.
                for k in range(math.ceil(duration*FPS/2)):
                    pixels=frame(post,i,2*k/FPS,duration).tobytes()
                    proc.stdin.write(pixels);proc.stdin.write(pixels)
            proc.stdin.close()
            if proc.wait(): raise RuntimeError("FFmpeg failed")
            target.replace(dest)
        finally:
            if proc.poll() is None: proc.kill();proc.wait()
