"""Generate the printable production book from the same ledger as the director."""
import sys,json,os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
os.chdir(Path(__file__).parent)
root=Path('/usr/share/fonts/truetype/artifacts')
for key,path,fallback in [('B','space-grotesk/SpaceGrotesk_700Bold.ttf','Helvetica-Bold'),('R','lato/Lato_400Regular.ttf','Helvetica'),('L','lato/Lato_700Bold.ttf','Helvetica-Bold')]:
    if (root/path).exists():fm.registerFont(TTFont(key,str(root/path)))
    else:fm.registerFont(fm.Font(key,fallback,'WinAnsiEncoding'))
W,H=720,960
out=Canvas('work/Cluster-City-Production-Book.pdf',pagesize=(W,H))
out.setTitle('The Kubernetes Adventures | The CrashLoopBackOff Mystery')
out.setAuthor('Mohamed Ali Ghouma')
dark='#101934';teal='#006c70';amber='#ffbf5b';paper='#fbfaf5';ink='#253855';muted='#556782';blue='#70f6e1'
def fill(v):out.setFillColor(HexColor(v))
def box(x,y,w,h,col):fill(col);out.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,s,size=15,font='R',col=ink,align='left',limit=None):
    if limit:
        while fm.stringWidth(s,font,size)>limit:size-=.3
    fill(col);out.setFont(font,size);fn={'left':out.drawString,'center':out.drawCentredString,'right':out.drawRightString}[align]
    fn(x,H-y,s)
def block(x,y,s,w=620,size=16,lead=21,font='R',col=ink):
    for part in simpleSplit(s,font,size,w):
        line(x,y,part,size,font,col)
        y+=lead
    return y
def pic(f,x,y,w,h):out.drawImage(str(f),x,H-y-h,w,h,mask='auto')
def page(num,sec,title):
    box(0,0,W,H,paper);box(0,0,W,8,teal);line(42,44,sec.upper(),12,'L',teal)
    line(678,44,'MOTION STUDIO    /    6.0',12,'L',muted,'right')
    line(42,96,title,37,'B',dark,limit=636)
    box(42,901,636,1,'#cfd7dc');line(42,930,'THE KUBERNETES ADVENTURES     /     MOHAMED ALI GHOUMA',10.8,'L',muted)
    line(678,930,str(num).zfill(2),14,'B',teal,'right')
def link(name):out.bookmarkPage(name);out.addOutlineEntry(name,name)
box(0,0,W,H,dark);pic('assets/Company.jpg',0,0,W,405);box(0,405,W,6,amber)
line(42,459,'SERIES BIBLE    /    SCREENPLAY    /    STORYBOARD',13,'L',blue)
line(40,538,'The Kubernetes',67,'B',paper)
line(40,604,'Adventures',67,'B',paper)
line(43,654,'Journey into the AI Cluster',30,'B',amber)
line(43,752,'PILOT    /    01',14,'L',blue)
line(43,794,'The CrashLoopBackOff Mystery',32,'B',paper)
line(43,879,'Created by Mohamed Ali Ghouma',18,'L',paper)
line(43,912,'ENGLISH     /     05:00     /     66 SHOTS     /     REVIEW CUT',12,'L',blue)
out.showPage()
page(2,'01    /    Series bible','Four ways to send a signal');link('Cast')
block(42,135,'A lamp keeper waves at the last ferry every night. Tonight the light fails. Someone on that ferry has been waiting for the wave.',632,19,24,'L')
for i,(who,role,copy) in enumerate([
('Rin','ENGINEER    /    KRISTIN','Rin asks one more question when everyone wants to hurry. Her coral headband and cheek mic frame the moment she spots the letter that fooled them all.'),
('Sol','PILOT AND ENGINEER    /    NORMAN','Behind the gold frames is a pilot who uses jokes to steady the crew. When his sister’s ferry comes too close to the rocks, let the smile disappear.'),
('Pip','LIGHTHOUSE KEEPER    /    LJSPEECH','An orange scarf and a small amber lamp mark the keeper Pod. Pip’s own light works throughout the outage. The failing application lives in a separate Pod.'),
('Luma','AI INVESTIGATOR    /    JOHN','A lavender kite with quick eyes and quicker conclusions. Luma reads evidence and offers a fix. Let the wings droop when the first theory falls apart.')]):
    y=205+i*169;box(42,y,636,1,'#cfd7dc')
    pic(f'assets/{who}.png',48,y+4,131,154)
    line(191,y+39,who,28,'B',dark)
    line(191,y+62,role,11,'L',teal)
    block(191,y+88,copy,470,15.2,19.5)
out.showPage()
page(3,'01    /    Series bible','A city above the clouds');link('World')
pic('assets/city.jpg',42,127,310,174);pic('assets/harbor.jpg',368,127,310,174)
line(42,330,'Cluster City',23,'B',dark);line(368,330,'The night harbor',23,'B',dark)
block(42,356,'Nodes are districts. Pods take up residence there and run specialist containers. The scheduler finds a berth for each new Pod.',303,15.3,20)
block(368,356,'Three flashes mean help. Later they mean home. The same three flashes, coming from below the city, open the next mystery.',306,15.3,20)
box(42,458,636,189,dark);pic('assets/Kestrel.png',39,468,309,172)
line(353,500,'Kestrel',26,'B',amber)
block(354,526,'A crescent skiff with three turbine lamps and folding copper fins. The onboard system warns of tight clearances. Sol flies while Luma plots the route.',296,15,20,'R',paper)
line(42,694,'Who gets to change the city?',24,'B',dark)
for i,(a,b) in enumerate([('API Server','Headquarters checks who can read evidence or change resources.'),('Prometheus','The watchtower measures restarts. A spike starts the investigation.'),('AI investigators','Luma interprets a limited view and can get the answer wrong.'),('GitOps','A separate controller applies the desired state from a reviewed merge.')]):
    y=739+40*i;line(42,y,a,15,'L',teal);line(178,y,b,14.4,'R',ink,limit=493)
out.showPage()
page(4,'02    /    Incident guide','What made the light go out?');link('Investigation')
block(42,137,'Kubernetes accepts a string in an environment variable. The beacon expects a decimal number. Give the audience time to see the last character.',633,17.4,22,'L')
for i,(val,desc,col) in enumerate([('808O','REJECTED   /   LETTER O','#ff927d'),('8080','LAST GOOD   /   DIGIT ZERO',blue)]):
    x=42+i*324;box(x,201,312,130,dark);line(x+156,270,val,52,'B',col,'center');line(x+156,304,desc,12,'L',paper,'center')
for i,(a,b) in enumerate([
('Observe the pattern','Prometheus flags a rising restart count. The kubelet spaces out attempts to restart the failing container. CrashLoopBackOff describes the wait.'),
('Read the last failure','The BackOff event gives the symptom. The previous container log shows an invalid port. The beacon exits with code 1 before it can serve traffic.'),
('Check the proposed edit','Restore PORT to the string “8080” in the Deployment’s Pod template. Keep the image fixed and test startup plus a health request on port 8080 in isolation.'),
('Separate approval from execution','Luma has read access. Rin reviews the one-character edit and approves the merge. A GitOps controller reconciles the Deployment, triggering a rollout.'),
('Confirm a working service','A new Pod becomes ready. The beacon responds and five story minutes pass without another restart. A new counter that starts at zero alone proves little.')]):
    y=384+i*103;line(42,y,'0'+str(i+1),21,'B',teal);line(104,y,a,20,'B',dark);block(104,y+25,b,570,15.3,18.3)
out.showPage()
page(5,'03    /    Development','The unanswered signal');link('Roadmap')
pic('assets/bridge.jpg',42,125,636,295)
line(42,462,'The pilot ends at Node Zero.',25,'B',dark)
block(42,492,'The crew sees the address. Luma believes the district was never built. Leave the sender and motive open. Each future rescue should earn a clue.',628,16,21)
for i,(a,b) in enumerate([('01    The unsent reply','Follow the lights through scheduling, readiness and service discovery. Show the consequence for one resident before naming the mechanism.'),('02    Who gets a key?','Introduce Tally, a patient metrics investigator, and Quill, an archivist who questions the timeline. Let them disagree about the same incident.'),('03    Beyond the ring','Another city reads the same signals differently. Explore cross-cluster reliability, containment and accountability through the crew’s choices.')]):
    y=571+88*i;line(42,y,a,18,'B',teal);block(42,y+23,b,633,15,18.5)
box(42,821,636,64,dark)
block(57,846,'Review gate   /   These are development ideas. Further episodes require Mohamed Ali Ghouma’s approval of the pilot.',599,14,18,'L',paper)
out.showPage()
data=json.loads(Path('docs/episode.json').read_text(encoding='utf8'))
def stamp(t):return f'{int(t//60):02d}:{t%60:04.1f}'
for ix in range(0,len(data),3):
    page(6+ix//3,'04    /    Screenplay and storyboard',f"Shots {ix+1:02d}–{ix+3:02d}")
    if ix==0:link('Screenplay and storyboard')
    for j,s in enumerate(data[ix:ix+3]):
        y=128+258*j;box(42,y,636,1,'#cfd7dc')
        line(42,y+25,f"{s['shot']:02d}    /    {stamp(s['t'])} – {stamp(s['end'])}",13,'B',teal)
        line(678,y+25,s['set'].upper()+'    /    '+s['camera'].upper(),12,'L',muted,'right')
        pic(s['panel'],42,y+45,316,177.75)
        z=block(377,y+59,s['action'],295,15.2,18.2,'L',dark)+4
        for q in s['dialogue']:
            line(377,z,q['speaker'].upper()+'    /    '+q['expression'].upper(),11.4,'L',teal)
            z=block(377,z+19,q['line'],296,14.9,17.7,'R',ink)+6
        if not s['dialogue']:line(377,z+6,'VISUAL BEAT',11.4,'L',muted)
        if z>y+252:raise ValueError((s['beat'],z-y))
    out.showPage()
out.save()
