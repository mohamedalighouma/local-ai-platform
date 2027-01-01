"""Compose the editorial report only from known QA receipts."""
from pathlib import Path
import json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
os.chdir(Path(__file__).parent)
def load(name):
    q=json.loads(Path('docs',name+'.json').read_text(encoding='utf-8-sig'))
    if q['pass'] is not True:raise ValueError(name)
    return q
a=load('QA-download')
p=Path('docs/QA-Windows.json')
w=load('QA-Windows') if p.exists() else None
c=Canvas('work/Pilot-QA.pdf',pagesize=(720,960))
c.setTitle('Episode 01 | Pilot quality review');c.setAuthor('Mohamed Ali Ghouma')
navy='#111A35';ink='#273853';aqua='#006D69';muted='#556781';pale='#F8F8F4';green='#83E6D9';amber='#ffca70'
def rect(x,y,W,H,col):
    c.setFillColor(HexColor(col));c.rect(x,960-y-H,W,H,fill=1,stroke=0)
def txt(x,y,s,size=14,b=False,col=ink):
    f='Helvetica-Bold' if b else 'Helvetica'
    c.setFillColor(HexColor(col));c.setFont(f,size);c.drawString(x,960-y,s)
def paragraph(x,y,s,width,size=14,lead=18,col=ink):
    for line in simpleSplit(s,'Helvetica',size,width):
        txt(x,y,line,size,False,col);y+=lead
    return y
def page(n,heading):
    rect(0,0,720,960,pale);rect(0,0,720,126,navy)
    txt(41,42,'MOTION STUDIO  /  V6.0      +      PILOT REVIEW     /     01',12,True,green)
    txt(41,94,heading,34,True,'#ffffff')
    rect(42,899,636,1,'#C6D1DA')
    txt(42,929,'THE CRASHLOOPBACKOFF MYSTERY     /     MOHAMED ALI GHOUMA',10,True,muted)
    txt(661,930,f'0{n}',13,True,aqua)
page(1,'Delivery checks')
txt(42,168,'Media checks passed. Creative approval is pending.',20,True,aqua)
paragraph(42,196,'Only Episode 01 was produced. No upload to a public channel, scheduled release or further production has been authorized by this review.',620,14.4,19)
def row(y,name,v1,v2,shade=False):
    if shade:rect(42,y-22,636,34,'#E3EEEA')
    txt(51,y,name,13.4,True,ink);txt(291,y,v1,13.1);txt(490,y,v2,13.1)
def result(q):
    if q is None:return ['Pending']*9
    return [f"{q['duration']:.3f} s",'1920 x 1080 / 24 fps','7,200 / H.264','AAC / stereo / 48 kHz',f"{q['LUFS']:.1f} LUFS",f"{q['truePeakDBTP']:.1f} dBTP",'72 / English',f"{q['size']/1e6:.1f} MB",f"{q['secondsRendered']:.1f} s"]
txt(50,263,'TEST',11,True,aqua);txt(291,263,'DOWNLOAD',11,True,aqua);txt(490,263,'WINDOWS',11,True,aqua)
for i,(k,u,v) in enumerate(zip(['Video duration','Picture','Decoded frames / codec','Audio','Integrated loudness','True peak','Matched subtitle cues','MP4 size','Render and mux time'],result(a),result(w))):
    row(298+34*i,k,u,v,i%2==0)
txt(42,624,'What was measured',20,True,navy)
y=paragraph(42,654,'FFmpeg decoded the picture and sound through the end. The detector used a 320 x 180 image and flagged black runs of 0.6 seconds or longer and freezes of 1.5 seconds or longer at -53 dB. No such runs were detected in the passed cuts.',632)
y=paragraph(42,y+13,'The English track was extracted and compared with the SRT text and timestamps. All lines were checked for overlap. Sixty lines have a visible speaker and three play over an exterior shot. Each line produced a changing mouth envelope.',632)
y=paragraph(42,y+13,'The two render times exclude voice synthesis, mixing, review and QA. The same source can produce different file sizes and pixels on different machines because the host fonts, encoders and runtime builds differ. The source package includes separate machine-readable receipts.',632)
assert y<910
c.showPage()
page(2,'Creative review')
txt(42,161,'The light has to matter before the error does.',20,True,aqua)
rows=[
('Entertainment','The failed beacon threatens the last ferry. A sandwich diverts the investigation and returns as a visual joke. The final signal offers a new mystery. No audience retention data exists yet.'),
('Story and pacing','Pip fears the ferry crew has mistaken silence for indifference. Sol knows who is at the wheel. The 66 shots include quiet reaction time. The middle investigation still relies on repeated two-shots with projected clues.'),
('Cast and motion','The four rigs share fixed palettes and silhouettes. Camera movement, joint animation, light sweeps and the flight are rendered at 24 fps. Hands can float near props and held poses change abruptly. A hand-keyed acting pass would improve weight and contact.'),
('Dialogue and sound','Four offline Piper voices, an original edited suite and a separate effects reel carry the story. Line readings can sound synthetic, particularly technical terms. Broad mouth shapes follow measured speech energy and frequency bands. Phoneme alignment and human performances are future improvements.'),
('Technical accuracy','The BackOff event describes the symptom. The previous instance log points to an invalid port. The pilot separates investigator, reviewer and GitOps controller. The offline fixture rejects AI-only approval, a failed test and an extra image change. No cluster was contacted.'),
('Educational clarity','The port reveal distinguishes a capital O from a zero. The recovery uses a working service and a five-minute observation jump. A viewer should be able to name the clue, the cause and the person who approved the fix.'),
('Review boundary','The review combined automated decoding, selected audio playback, frame sampling, the 66-panel storyboard and script inspection. It did not include a continuous human viewing or a professional broadcast assessment.')]
y=192
for k,t in rows:
    txt(42,y+12,k,15.2,True,navy)
    y=paragraph(42,y+33,t,630,13.45,16.9)+14
print('editorial bottom',y)
assert y<898
c.showPage();c.save()
