"""Build the first ten EN/FR briefs from frozen inputs. No network or production integration."""
from datetime import date,timedelta
from pathlib import Path
from html import escape as h
import csv,hashlib,io,json,sys,tempfile
ROOT=Path(__file__).resolve().parent
CAL='7c50cd992385f1666d4dfb95b83286242bd34c731261077d6e7afcc8b951245e'
TOP='25deaa95194d7ba5dd00a3e0899f165b9d9c350869a193ddbe47a05db0bb73c4'
ANS='f82f4626e4fd6ba670cca5d4e543bc00dfc1611905b1d822e3c0f16b003c0e3f'
def check(ok,message):
    if not ok: raise ValueError(message)
def frozen(p,digest):
    raw=Path(p).read_bytes()
    check(hashlib.sha256(raw).hexdigest()==digest,'Unreviewed input '+str(p))
    return raw.decode('utf-8-sig')
def calendar(rows):
    check(len(rows)==365,'Calendar count')
    for day,r in enumerate(rows):
        d=(date(2027,1,1)+timedelta(days=day)).isoformat()
        check(r['slot']=='class-'+d and r['date']==d,'Calendar mismatch')
        check(0<=int(r['credit_ms'])<=7200000 and int(r['credit_ms'])+int(r['remaining_ms'])==int(r['target_ms'])==7200000,'Duration mismatch')
        check(r['status']=='production brief only','Status mismatch')
def assemble(rows,src,answers):
    calendar(rows)
    beats=src['beats']
    check(len(beats)==len(answers)==10 and len(src['references'])==7,'Coverage')
    for i in range(1,8):
        check(len({b[i].strip().casefold() for b in beats})==10,'Repeated draft or layout')
    items=[]
    for r,b,a in zip(rows,beats,answers):
        ref,layout,*text=b
        check(len(text)==6 and len(a)==3 and all(isinstance(s,str) and s.strip() for s in text+a),'Missing content')
        check(ref in src['references'],'Unrecognized reference')
        url,locator,note=src['references'][ref]
        check(url.startswith(('https://kubernetes.io/docs/','https://docs.python.org/3/library/')),'Unknown publisher')
        item={k:r[k] for k in ('date','slot','track','format','hook','demonstration','challenge','output')}
        item.update(layout=layout,reference={'url':url,'section':locator,'scope_en':note},
                    lab_required=a[2],status='draft',added_credit_ms=0,renderable=False)
        for j,lang in enumerate(('en','fr')):
            item[lang]=dict(open=text[j],demo=text[2+j],question=text[4+j],reveal=a[j])
        items.append(item)
    return dict(schema='studio4.outline.v1',calendar_sha256=CAL,topics_sha256=TOP,answers_sha256=ANS,
                calendar_days=len(rows),calendar_hours=sum(int(i['target_ms']) for i in rows)//3600000,
                scope='One opening segment per date. References cover only the named concept. Each full lesson needs independent review and a recorded demonstration.',briefs=items)
def read_plan(filename,topics=ROOT/'topics.json',answers=ROOT/'answers.json'):
    rows=list(csv.DictReader(io.StringIO(frozen(filename,CAL))))
    return assemble(rows,json.loads(frozen(topics,TOP)),json.loads(frozen(answers,ANS)))
def page(plan):
    cards=[]
    for i,b in enumerate(plan['briefs'],1):
        ref=b['reference']
        content=''
        for lang,demo,ask,show in (('en','Try it','Your prediction','Reveal the reasoning'),('fr','Expérience','Votre prédiction','Voir le raisonnement')):
            t=b[lang]
            content+=f"""<div lang="{lang}"><h2>{h(t['open'])}</h2><h3>{demo}</h3><p>{h(t['demo'])}</p>
            <h3>{ask}</h3><p>{h(t['question'])}</p><details><summary>{show}</summary><p>{h(t['reveal'])}</p></details></div>"""
        cards.append(f"""<article id="d{i}"><header><b>{i:02} / 10</b> <span>{b['date']} · {h(b['layout'])}</span></header>
        {content}<details class="proof"><summary>Production notes · EN</summary>
        <h3>Evidence to record</h3><p>{h(b['lab_required'])}</p><h3>Full calendar assignment</h3><p>{h(b['demonstration'])}</p>
        <h3>Reference scope</h3><p>{h(ref['scope_en'])}</p></details>
        <a href="{h(ref['url'])}" rel="noreferrer" target="_blank">{h(ref['section'])} ↗</a></article>""")
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>First ten labs · Mohamed Ali Ghouma</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:clamp(16px,4vw,48px);max-width:1180px;background:#0e1929;color:#eff4f9;font:17px/1.53 system-ui,sans-serif}
h1,h2{line-height:1.13;text-wrap:balance}h1{font-size:clamp(32px,5vw,62px);letter-spacing:-.04em;margin:.36em 0}h2{font-size:clamp(22px,3vw,31px);letter-spacing:-.025em;margin:.8em 0}p{margin:.4em 0 .85em}h3,small,header{font:bold 12px/1.4 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.07em;color:#a8bdd9}
small,b,a{color:#74e9cf}header{display:flex;justify-content:space-between;gap:8px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,405px),1fr));gap:20px;margin-top:24px}article{display:flex;flex-direction:column;background:#172941;padding:clamp(17px,3vw,30px);border:1px solid #334964;border-radius:20px}a{font-size:15px;margin-top:auto;text-underline-offset:4px}h3{margin:22px 0 0;color:#ffbe83}details{margin:16px 0;padding:13px;border-radius:10px;background:#0e1e32}summary{cursor:pointer;font-weight:650;color:#beceff}details p{margin:12px 0 3px}.proof{margin:0 0 18px;font-size:15px;background:#1f3651}label{cursor:pointer;border:1px solid #547297;border-radius:50px;padding:8px 18px;display:inline-block;margin:16px 10px 0 0}input{opacity:0;position:absolute}input:checked+label{background:#75e8cc;color:#10243a}input:focus-visible+label{outline:3px solid orange}#en:checked~main [lang=fr],#fr:checked~main [lang=en],#en:checked~section [lang=fr],#fr:checked~section [lang=en]{display:none}
section p{max-width:69ch;color:#bfcee2}@media print{body,article,details,.proof{background:white;color:black}article{break-inside:avoid}summary,h3,a,header,small,b,section p{color:#123}input,label{display:none}}
</style><body><small>Mohamed Ali Ghouma · DevOps Engineer &nbsp; / &nbsp; Motion Studio 04</small><br>
<input type="radio" name="lang" id="en" checked><label for="en">English</label><input type="radio" name="lang" id="fr"><label for="fr">Français</label>
<section><div lang="en"><h1>What would you test first?</h1><p>Ten opening scenes for January 2027. Predict the result before you reveal the explanation. These drafts need a recorded experiment and editorial review before production.</p></div>
<div lang="fr"><h1>Quel test feriez-vous en premier ?</h1><p>Dix scènes d’ouverture pour janvier 2027. Formulez une hypothèse avant d’afficher l’explication. Avant production, chaque ébauche exige une démonstration enregistrée et une relecture.</p></div></section><main>"""+''.join(cards)+'</main></body></html>'
def files(plan):
    return {'First-ten.html':page(plan).encode(),'research.json':(json.dumps(plan,ensure_ascii=False,indent=2)+'\n').encode()}
def create(plan,dst):
    dst=Path(dst)
    contents=files(plan)
    dst.mkdir(exist_ok=False)
    for k,data in contents.items():
        with (dst/k).open('xb') as f:f.write(data)
def verify(plan,folder):
    for k,data in files(plan).items():check((Path(folder)/k).read_bytes()==data,'Changed brief '+k)
if __name__=='__main__':
    if len(sys.argv)!=4 or sys.argv[1] not in ('build','verify'):sys.exit('planner.py build|verify CALENDAR.csv DIRECTORY')
    plan=read_plan(sys.argv[2])
    if sys.argv[1]=='build':create(plan,sys.argv[3])
    verify(plan,sys.argv[3])
    print('365 dates, 730 planned hours, 10 bilingual drafts verified, 0 hours added.')

