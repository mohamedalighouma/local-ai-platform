"""Local production entry. No remote writes or account access."""
import sys,json,re,subprocess,hashlib,os
from pathlib import Path
from score import step
from render import read,sha,load
from complete import finish
def strict(b,why):
    if not b:raise ValueError(why)
def main(job):
    strict(__debug__,'Optimized Python cannot run this suite')
    custom=job!='pilot'
    strict(re.fullmatch('[a-z][a-z0-9-]{0,40}',job),'Use a project slug')
    if custom:
        root=Path('projects')/job
        cfg=root/'course.json'
        dst=root/'mix';out=root/'output';stem=job
    else:
        cfg=Path('course.json');dst=Path('mix');out=Path('output');stem='Blue-Checkout'
    c=read(cfg);s=read(c['story'])
    if custom:
        strict(Path(c['story']).resolve().parent==root.resolve(),'story must be in the project directory')
        review=read(root/'editorial.json')
        strict(review['course']==sha(cfg) and review['story']==sha(c['story']) and review['reviewer'].strip() and review['checked_en'] is True and review['checked_fr'] is True and review['demonstration_tested'] is True and review['evidence'].strip(),'review changed inputs')
    else:
        strict(sha(cfg)=='f64ef780b8b1beeebf0ced687ff2e20a208a18990b0501052e77c5665b1c269c' and sha(c['story'])=='34a254f63ede9355322679944c1469523d52df15b125003eb60f2610db37997c','use projects for an edited lesson')
    strict(len(s)<=300 and len(s)*8<c['duration']<len(s)*38 and type(c['duration'])==int,'duration')
    strict(c['chapters'][0][0]==1 and all(len(z)==3 and type(z[0])==int and 1<=z[0]<=len(s) for z in c['chapters']) and all(a[0]<b[0] for a,b in zip(c['chapters'],c['chapters'][1:])),'chapter order')
    strict({str(i) for i,r in enumerate(s,1) if r['kind']=='quiz'}==set(c.get('quiz',{})),'missing quiz')
    for num,q in c.get('quiz',{}).items():
        strict(len(q)==3 and all(type(i)==int for i in q) and q[0] in range(3) and min(q[1:])>=1,'invalid quiz')
    step('check.py',c['story'],*([] if custom else ['--clinic']))
    if not custom:step('companion/test_practice.py')
    if not dst.exists():
        step('voice.py',c['story'])
        step('align.py',str(cfg),str(dst))
    load(cfg,dst)
    step('motion.py',str(cfg),str(dst),str(out))
    finish(cfg,dst,out,stem)
if __name__=='__main__':
    main(sys.argv[1] if len(sys.argv)>1 else 'pilot')
