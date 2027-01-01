"""Create a file-only bilingual player for this exact release. No external dependencies."""
from pathlib import Path
import json,re,sys
from runner import codecheck,existing,sha,FILM
base=Path(sys.argv[1])
codecheck();existing(base)
src=(base/FILM).read_bytes()
offsets=[m.start() for m in re.finditer(b'trak',src[:500000]) if src[m.start()+8:m.start()+12]==b'tkhd']
if len(offsets)!=6 or [int.from_bytes(src[x+24:x+28],'big') for x in offsets]!=list(range(1,7)):
    raise ValueError('Track layout changed')
def cues(l):
    def seconds(s):
        hh,mm,ss=s.split(':')
        return int(hh)*3600+int(mm)*60+float(ss.replace(',','.'))
    parts=(base/(l+'.srt')).read_text(encoding='utf-8-sig').strip().split('\n\n')
    out=[]
    for part in parts:
        i,t,*text=part.splitlines()
        out.append([*map(seconds,t.split(' --> ')),' '.join(text)])
    return out
info=dict(sha=sha(base/FILM),size=len(src),tracks=offsets,audio=['en','fr'],en=cues('en'),fr=cues('fr'))
page=(Path(__file__).parent/'watch.template.html').read_text(encoding='utf8')
with open(sys.argv[2],'x',encoding='utf8',newline='\n') as f:
    f.write(page.replace('/*RELEASE_DATA*/null',json.dumps(info,ensure_ascii=False).replace('<','\\u003c')))

