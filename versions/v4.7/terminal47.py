"""Replay actual standard output. The cursor and mascot are drawn for the lesson."""
from premium import *
from stage46 import footer,outline
spec={
 12:('summary','LOCAL LAB','6 cases','Two experiments','The gateway keeps a separate count.','calm',BLUE),
 27:('baseline','BASELINE','200','First green light','Match the status and the body before moving on.','joy',MINT),
 34:('wrong-port','DESTINATION','8081','Wrong door.','One attempt. No HTTP status or body came back.','panic',ORANGE),
 41:('repair','RETEST','200','Welcome back.','The same cart answered when the target returned to 8080.','joy',MINT),
 51:('wrong-namespace','LOOKUP','shops','One extra s.','This local check stops before the network call.','sus',Y),
 61:('no-listener','MISSING INPUT','HOLD','Ask first.','The listener still exists. Its value was hidden from the helper.','ask',Y),
 67:('wrong-path','HTTP','404','Wrong aisle.','The handler answered. Compare that with a refused connection.','sus',ORANGE),
 70:('ledger','HANDLER','3 visits','One wrong turn.','The last hit reached the application and still returned 404.','calm',BLUE)}
def paint(im,z,t):
    n=z.j+1
    key,tag,result,slogan,conclusion,pose,ink=spec[n]
    output=z.capture[key]
    p=t/z.d
    cmd='python -I -B lab.py '+key
    write(im,88,189,z.row['title'],66,WHITE,'b',1680,'lm')
    outline(im,88,275,1168,526,EDGE)
    rb(im,104,354,1136,429,22,'#06101a')
    for i,co in enumerate([ORANGE,Y,MINT]):disc(im,137+36*i,316,10,co)
    write(im,254,316,'CAPTURED OUTPUT   /   PYTHON',28,MUTE,'m',636,'lm')
    write(im,1210,316,'127.0.0.1',27,MINT,'m',260,'rm')
    count=int(len(cmd)*ease(t/1.85))
    write(im,146,397,'$ '+cmd[:count],39,WHITE,'m',1064,'lm')
    if t<1.85:
        x=146+int((count+2)*23.5)
        rb(im,min(1186,x),380,8,35,3,MINT)
    # The final field arrives before the side note draws attention to it.
    hi={12:0,27:5,34:4,41:4,51:0,61:4,67:4,70:2}[n]
    for k,line in enumerate(output):
        at=2.0+(z.d*.52-2.0)*(k/(len(output)-1))
        if t<at:continue
        y=453+k*46
        hot=k==hi and p>=.53
        if hot:
            rb(im,129,y-21,round(1050*ease((p-.53)/.038)),43,7,'#1c3446')
            rb(im,131,y-21,6,43,3,ink)
        write(im,155+round(22*(1-ease((t-at)/.34))),y,line,37,ink if hot else '#d3e2ef','m',1000,'lm')
    f=ease((p-.55)/.055)
    outline(im,1294,275,538,526,ink if f else EDGE)
    write(im,1563,336,tag if f else 'YOUR PREDICTION',28,ink if f else MUTE,'m',453)
    mood=pose if f else 'ask'
    if .6<(t%5.45)<.76:mood='blink'
    dy=round(8*math.sin(1.74*t)-22*math.sin(f*math.pi))
    paste(im,byte(mood,228),1449,367+dy)
    write(im,1563,653,result if f else '?',76 if f else 88,ink if f else WHITE,'b',470)
    write(im,1563,742,slogan if f else 'What will change?',39,WHITE,'b',453)
    footer(im,conclusion if p>.65 else 'Read the highlighted field when the output settles.',ink if p>.65 else MUTE)
