"""Rebuild Watch.html for episode 013 from the local V5.0 Premiere player and finalized mix.

Run python -B build13player.py or specify --mix DIR --template FILE --output FILE.
No network, external libraries, video processing or model inference required.
"""
import argparse
import json
from pathlib import Path
import re
import sys
sys.dont_write_bytecode = True
import verify

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def sec(stamp):
    h, m, s, ms = map(int, re.split('[:,]', stamp))
    return h * 3600 + m * 60 + s + ms / 1000


def cues(path):
    result = []
    for block in path.read_text(encoding="utf-8-sig").strip().split("\n\n"):
        index, timing, *lines = block.splitlines()
        a, b = map(sec, timing.split(" --> "))
        if int(index) != len(result) + 1 or not 0 <= a < b <= 1800 or (result and a < result[-1][1]):
            raise ValueError(f"Bad cue in {path} at {timing}")
        result.append([round(a, 3), round(b, 3), ' '.join(lines)])
    return result


def sources(mix):
    story, course, timeline = read(ROOT/'lesson.json'), read(ROOT/'course.json'), read(mix/'timing.json')
    assert len(story) == len(timeline) == 75
    assert timeline[0]['begin'] == 0 and timeline[-1]['end'] == course['duration'] == 1800
    chapters = [[timeline[n-1]['begin'], en, fr] for n, en, fr in course['chapters']]
    quiz, shots = [], []
    for n, (r,t) in enumerate(zip(story,timeline),1):
        a,b = t['begin'],t['end']
        assert n == t['scene'] and t['type'] == r['kind'] and (n == 1 or a == timeline[n-2]['end'])
        shots.append([a,b,r['title'],r['titre']])
        if r['kind'] != 'quiz':
            continue
        answer, en_pause, fr_pause = course['quiz'][str(n)]
        assert answer == r['answer'] and 0 <= answer < 3 and en_pause == fr_pause == r['pause']
        # Leave time for the question in both languages and pause before either reveal.
        lower = max(t[k][r['pause']-1][1] for k in ('en','fr'))
        upper = min(t['answer_en'],t['answer_fr'])
        assert upper - lower > .6
        stop = round(a + (lower + upper) / 2, 3)
        quiz.append(dict(scene=n,start=a,end=b,stop=stop,label=[r['title'],r['titre']],
                         options=[r['items'],r['fr_items']],answer=answer,why=[r['take'],r['bilan']]))
    labs = []
    for key in verify.CASES:
        rows, reply, snapshot = verify.scenario(key)
        code, en = verify.report(key)
        other, fr = verify.report(key,True)
        reason = verify.check(rows,reply,snapshot)
        assert code == other == int(reason != 'ok')
        labs.append(dict(key=key,rows=rows,reply=reply,snapshot=snapshot,code=code,report=[en,fr]))
    assert len(chapters) == 15 and len(quiz) == 10 and len(labs) == 12
    return dict(chapters=chapters,quiz=quiz,shots=shots,cues=[cues(mix/f'{k}.srt') for k in ('en','fr')],
                cases=labs,plan=verify.PLAN,current=verify.CURRENT)


LAB = """
<div id="inputs"><label><span id="caseLabel"></span><select id="labCase"></select></label>
<div><div class="tag" id="sampleLabel"></div><code id="sample"></code></div></div>
<div class="labGrid"><section><h3 id="inventoryTitle"></h3><div id="inventory"></div></section>
<section><h3 id="proposalTitle"></h3><pre id="proposal"></pre></section></div>
<p id="task"></p>
<div class="flex">
<button id="pass" data-guess="0" aria-pressed="false"></button>
<button id="holdCase" data-guess="1" aria-pressed="false"></button>
<button id="run" class="solid"></button><button id="nextCase"></button><button id="reset"></button>
</div>
<p id="reason" role="status"></p><pre id="result" hidden></pre><p id="replayNote"></p>
</section>
<div id="program"><a href="LAB.md" id="readme"></a><a href="verify.py" download>verify.py ↓</a><a href="test_verify.py" download>test_verify.py ↓</a></div>
"""
CSS = """
#inputs{display:flex;align-items:end;gap:26px;flex-wrap:wrap}
#inputs label{min-width:145px}
#sample{font:600 24px/1.6 var(--mono);color:var(--hi)}
#lab h3{margin:0 0 10px;font-size:15px}
.labGrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.labGrid section,#result{padding:14px;background:#081727;border-radius:10px;border:1px solid var(--line);min-width:0}
.labGrid section:first-child{color:#8ccaff}
.labGrid section:last-child{color:#c6abff}
#proposal,#inventory,#result{margin:0;color:#e8f4ff;white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.7 var(--mono)}
#result{margin:10px 0}
#replayNote{font-size:13px;margin-top:8px}
#run:disabled{opacity:.55;cursor:default}
#reason.good{color:var(--hi)}
#reason.review{color:var(--warn)}
@media(max-width:680px){.labGrid{grid-template-columns:1fr}#inputs{gap:12px}#inputs label{min-width:130px}#inputs select{font-size:15px}}
"""
UI = """title:['Valid JSON, Wrong Release','Du JSON valide, mais la mauvaise version'],
labLink:['Open practice lab ↓','Ouvrir le TP ↓'],holdText:['Pause before each answer','Pause avant chaque réponse'],toQuiz:['Try a prediction →','Faire un pronostic →'],
chapterTitle:['Chapters','Chapitres'],continue:['Resume','Reprendre'],review:['Replay the question','Revoir la question'],
labTag:['Offline lab · 12 cases','TP hors ligne · 12 cas'],labTitle:['Which archive would you approve?','Quelle archive approuveriez-vous ?'],
labHelp:['The plan requires exactly one match for run '+data.plan[0]+' and '+data.plan[1]+' in snapshot '+data.current+'. The reply needs only an integer run_id and a nonempty file string. Both values must match the plan.','Le plan exige une seule ligne pour l’exécution '+data.plan[0]+' et '+data.plan[1]+' dans le relevé '+data.current+'. La réponse doit contenir uniquement un entier run_id et un nom file non vide. Les deux valeurs doivent correspondre au plan.'],
caseLabel:['Case','Cas'],sampleLabel:['Snapshot','Relevé'],inventoryTitle:['Available builds','Versions disponibles'],proposalTitle:['Assistant reply','Réponse de l’assistant'],
task:['Predict the decision before revealing the Python result.','Prévoyez la décision avant de consulter le résultat Python.'],
pass:['Pass','Feu vert'],holdCase:['Hold','Bloquer'],run:['Reveal result','Voir le résultat'],nextCase:['Next case →','Cas suivant →'],reset:['Reset lab','Réinitialiser'],
replayNote:['These fictional examples replay results computed by verify.py. Run the command in this folder to check your answer independently.','Ces exemples fictifs reprennent les résultats calculés par verify.py. Lancez la commande dans ce dossier pour vérifier votre réponse.'],
about:['Local simulation. Keep both MP4s together. Changing language switches the picture and voice.','Simulation locale. Conservez les deux MP4 ensemble. Le choix de langue change l’image et la voix.'],
"""
JS = """
let labIndex=0, trial=[], submitted=[];
const cases=data.cases;
function setupLab(){
 const select=q('labCase');
 select.replaceChildren(...cases.map((c,i)=>new Option(num(i+1)+(submitted[i]!==undefined?(submitted[i]===c.code?'  ✓':'  ×'):''),String(i))));
 select.value=String(labIndex);
 const c=cases[labIndex],guess=trial[labIndex],done=submitted[labIndex]!==undefined;
 txt('labScore',cases.filter((c,i)=>submitted[i]===c.code).length+' / '+cases.length+' ✓');
 txt('sample',c.snapshot);
 txt('inventory',c.rows.map(r=>r.run_id+'   '+r.file+'   '+r.finished).join('\\n'));
 txt('proposal',c.reply);
 for(const id of ['pass','holdCase'])q(id).setAttribute('aria-pressed',String(guess===+q(id).dataset.guess));
 q('run').disabled=guess===undefined;
 q('result').hidden=!done;
 txt('result',done?'python verify.py '+c.key+(lang?' --fr':'')+'\\n'+c.report[lang]+'\\n'+T('Exit code ','Code de sortie ')+c.code:'');
 q('reason').className=done?(submitted[labIndex]===c.code?'good':'review'):'';
 txt('reason',!done?'':submitted[labIndex]===c.code?T('Correct. Compare the output with your reasoning.','Exact. Comparez le résultat avec votre raisonnement.'):T('Check the evidence again. You can revise your choice.','Relisez les données. Vous pouvez modifier votre choix.'));
}
q('labCase').onchange=e=>{labIndex=+e.target.value;setupLab()};
for(const id of ['pass','holdCase'])q(id).onclick=e=>{trial[labIndex]=+e.currentTarget.dataset.guess;delete submitted[labIndex];setupLab()};
q('run').onclick=()=>{if(trial[labIndex]!==undefined)submitted[labIndex]=trial[labIndex];setupLab()};
q('nextCase').onclick=()=>{labIndex=(labIndex+1)%cases.length;setupLab()};
q('reset').onclick=()=>{labIndex=0;trial=[];submitted=[];setupLab()};
"""


def build(template,mix,output):
    data = sources(mix)
    html = template.read_text(encoding='utf-8-sig')
    def substitute(a,b,text):
        nonlocal html
        i = html.index(a)
        j = html.index(b,i)
        html = html[:i]+text+html[j:]
    substitute('<title>', '</title>', '<title>013 · Valid JSON, Wrong Release · Mohamed Ali Ghouma')
    html = html.replace(' 011 &nbsp;', ' 013 &nbsp;')
    html = html.replace('Episode-11-V5.0-EN-FR.mp4','13-Master-EN.mp4').replace('Episode-11-V5.0-FR.mp4','13-Master-FR.mp4')
    html = html.replace('</style>',CSS+'</style>')
    substitute('<p id="task">','</article>',LAB)
    prefix = '<script type="application/json" id="sources">'
    payload = json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    substitute(prefix,'</script>',prefix+payload)
    substitute('const UI={','fileLink:[','const UI={\n'+UI)
    substitute('const fields=[','const normalize=',JS)
    substitute(" txt('compare',"," q('query').placeholder=", '')
    html = html.replace("document.documentElement.lang=lang?'fr':'en';","document.documentElement.lang=lang?'fr':'en';document.title='013 · '+UI.title[lang]+' · Mohamed Ali Ghouma';")
    html = html.replace('if(i>=0&&q(\'hold\').checked', "if(!v.seeking&&i>=0&&q('hold').checked")
    for marker in ('Episode-11',' 011 &nbsp;', 'Release gate','cart-17','Compare-4.7','V4.7','pod-7','12.99 €','5.0-EN-FR','lab/README.md'):
        assert marker not in html,marker
    output.write_text(html,encoding='utf-8')
    print(output,len(data['quiz']),'quizzes',len(data['chapters']),'chapters',len(data['cases']),'cases', [len(x) for x in data['cues']], 'caption cues')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mix',type=Path,default=next((x for x in (ROOT/'work/mix',ROOT.parent/'mix',ROOT/'mix') if (x/'timing.json').exists()),ROOT/'mix'))
    parser.add_argument('--template',type=Path,default=ROOT.parent/'Premiere/Watch.html')
    parser.add_argument('--output',type=Path,default=ROOT/'Watch.html')
    args=parser.parse_args()
    build(args.template,args.mix,args.output)
