"""Generate localized stage plates using the installed Motion Studio 5.0 graphics."""
import os,sys,math,json,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import picture as V
def design(out,kind,vert):
 w,h=(1080,1920) if vert else (1920,1080)
 key={'case':V.M,'test':V.A,'ai':V.V}[kind]
 sky={'case':'sea','test':'rose','ai':'purple'}[kind]
 im=V.back(key).resize((w,h),Image.Resampling.BICUBIC)
 city=Image.open(V.R/'art'/(sky+'.webp')).convert('RGB')
 mask=Image.new('L',(w,h),0);d=ImageDraw.Draw(mask)
 dh=820 if vert else 570
 city=city.resize((int(dh*1.78),dh),Image.Resampling.LANCZOS)
 left=round(w-city.width)
 night=Image.new('RGB',(w,h));night.paste(city,(left,0))
 for y in range(dh):
  k=(1-y/dh)**.7
  d.line((max(0,left),y,w,y),int(132*k))
 if left>0:
  for j in range(260):
   for cut in range(0,dh,5):
    val=(1-cut/dh)**.7*j/260
    d.line((left+j,cut,left+j,cut+5),int(132*val))
 im=Image.composite(night,im,mask.filter(ImageFilter.GaussianBlur(14)))
 d=ImageDraw.Draw(im,'RGBA')
 for sy in range(0,h,60):
  for sx in range(0,w,60):
   if 220<sy<h-180:V.disk(d,sx,sy,1,(134,196,230,30))
 x=72 if vert else 98;y=181 if vert else 76
 for i in range(3):d.polygon([(x+i*16,y+14),(x+i*16+12,y-14),(x+i*16+23,y-14),(x+i*16+11,y+14)],fill=[key,V.B,V.WHT][i])
 # Author credit is embedded in the base plate for every frame.
 if vert:
  V.tx(d,146,179,'Mohamed Ali Ghouma',49,V.WHT,'b',fit=565)
 else:
  V.tx(d,173,75,'Mohamed Ali Ghouma',42,V.WHT,'b',fit=445)
 cx,cy,r=((855,269,126) if vert else (1686,177,128))
 for k in range(3):
  radius=r-8*k
  d.arc((cx-radius,cy-radius,cx+radius,cy+radius),22+k*31,278+k*36,fill=(*V.co(key),100-25*k),width=3)
 for i in range(9):
  t=2*math.pi*i/9
  V.disk(d,cx+math.cos(t)*r,cy+math.sin(t)*r,4,(*V.co(key),160))
 V.byte(im,cx,cy,214,0,{'case':'sus','test':'ask','ai':'joy'}[kind])
 d=ImageDraw.Draw(im,'RGBA')
 if vert:
  V.box(d,53,1299,929,243,'#081524','#254057',34,2)
  V.tx(d,69,1660,'ON-CALL LAB   /   MOTION STUDIO 5.0',22,'#7896AA','m')
  d.line((72,1574,964,1574),fill='#395367',width=5)
 else:
  V.box(d,90,790,1740,167,'#081524','#254057',26,2)
  V.tx(d,99,1022,'ON-CALL LAB   /   V5.0',23,V.SOFT,'m')
  d.line((455,1022,1530,1022),fill='#385468',width=5)
 im.save(out/((kind+'-v' if vert else kind+'-h')+'.png'),compress_level=2)
if __name__=='__main__':
 path=Path(sys.argv[1] if len(sys.argv)>1 else 'build');path.mkdir(exist_ok=True)
 for k in ['case','test','ai']:
  for v in [0,1]:design(path,k,v)
