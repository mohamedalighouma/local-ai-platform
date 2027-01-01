from pathlib import Path
import json
chapters=[]
for filename in ('m1.txt','m2.txt'):
 for raw in Path(filename).read_text().splitlines():
    if not raw.strip():continue
    a=[s.strip() for s in raw.strip().split('|')]
    if raw.startswith('#'):
        title,topic,question,correct,other,why=a
        chapters.append(dict(title=title[1:],topic=topic,question=question,correct=correct,other=other,why=why,lines=[]))
    else:
        assert len(a) in (3,4),a
        who,mood,line=a[:3]
        assert who in ('Pip','Luma','Sol','Rin') and mood in 'joy sad angry neutral fear think shock'.split()
        chapters[-1]['lines'].append(dict(id=who,mood=mood,text=line,clue=a[3] if len(a)==4 else ''))
for c in chapters:
 print(c['title'],len(c['lines']),sum(len(q['text'].split()) for q in c['lines']))
 assert len(c['lines'])==24 and sum(q['clue']=='QUIZ' for q in c['lines'])==1
assert len(chapters)==8
Path('script.json').write_text(json.dumps(chapters,indent=1))
