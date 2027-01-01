"""Generate Episode 011's bilingual, offline lesson player.
Run in the completed episode directory or pass that directory as an argument.
Keep the MP4 and both M4A tracks next to Watch.html. Text assets are embedded.
"""
import json
from pathlib import Path
import re
import sys

# Scene IDs are one-based; choice indices below are zero-based. The answers must
# agree with the course before a player can be issued. Keep feedback short.
PROMPTS = {
    4: (1, "Que décidez-vous à cinq secondes ?", ["Valider tout de suite", "Attendre des preuves", "Redémarrer le Pod"],
        "Running describes the Pod phase. This destination still reports that it is unready.",
        "Running indique la phase du Pod. La destination signale encore qu’elle n’est pas prête."),
    23: (2, "Pourquoi le contrôle a-t-il réussi ?", ["Quinze secondes se sont écoulées", "Le Pod est en marche", "Destination prête et aperçu conforme"],
         "The later sample combines a ready target with a matching response. The clock alone cannot demonstrate either.",
         "Le second instantané associe une destination prête et une réponse conforme. Le temps écoulé ne prouve ni l’un ni l’autre."),
    30: (1, "Quel contrôle choisissez-vous ?", ["Attendre une minute", "Vérifier à nouveau la disponibilité", "Réutiliser le ticket précédent"],
         "Collect a fresh observation. A previous receipt can outlive the condition that made it useful.",
         "Recueillez un nouvel instantané. Le ticket précédent peut rester disponible alors que la situation a changé."),
    38: (2, "Que faut-il comparer ?", ["Le seul statut HTTP", "Tout prix positif", "Le panier, la réponse entière et le statut"],
         "A 200 response can still quote the wrong price. This exercise checks the status and the complete expected body.",
         "Le prix peut être erroné malgré le statut 200. L’exercice vérifie le statut et le contenu complet de la réponse."),
    44: (0, "Deux erreurs dans la même réponse", ["La mauvaise version en premier", "Le total erroné en premier", "Les deux erreurs ensemble"],
         "After the Pod matches, the revision check runs before the price check. The first failure ends this run.",
         "Une fois le Pod identifié, le programme vérifie la version avant le montant. Il s’arrête au premier échec."),
    54: (1, "Quelle affirmation est défendable ?", ["Les deux Pods fonctionnent", "Les identifiants diffèrent", "Le routeur est en panne"],
         "The destination points to pod-7 and the receipt names pod-2. The cause of this discrepancy is unknown.",
         "La destination indique pod-7 et le ticket mentionne pod-2. La cause de cet écart reste inconnue."),
    61: (1, "Quel résultat dans la copie modifiée ?", ["Feu vert, montant identique", "Blocage, devise différente", "Blocage, Pod indisponible"],
         "The expected price is in euros. Switching to dollars changes the response body despite identical digits.",
         "Le prix attendu est en euros. Le passage au dollar modifie la réponse même si les chiffres restent identiques."),
    67: (1, "Sept blocages et quatre tests réussis ?", ["Les tests ont ignoré les échecs", "Ces blocages étaient attendus", "Toutes les versions sont sûres"],
         "A test passes when the checker makes the expected decision. In a bad scenario that means refusing promotion.",
         "Un test réussit quand le programme prend la décision attendue. Face à un scénario défectueux, il doit bloquer la promotion.")
}


def subtitles(path):
    def seconds(timestamp):
        h,m,s,ms = map(int,re.split(r'[:,.]',timestamp))
        return 3600*h+60*m+s+.001*ms
    rows = []
    for block in re.split(r'\n[ \t]*\n',path.read_text(encoding="utf-8-sig").strip()):
        _, times, lines = block.split("\n",2)
        start, stop = map(seconds, times.split(" --> "))
        if not (start < stop and (not rows or start >= rows[-1][0])):
            raise ValueError(f"Bad cue in {path.name} at {times}")
        rows.append([round(start,3),round(stop,3)," ".join(lines.split())])
    if not rows:
        raise ValueError(path.name)
    return rows


def generate(folder):
    def read(name):
        return json.loads((folder/(name+".json")).read_text(encoding="utf-8-sig"))
    c,s,t = map(read,("course","lesson","timing"))
    byid = {int(r["scene"]): r for r in t}
    if len(s)!=75 or len(t)!=len(s) or set(byid)!=set(range(1,76)):
        raise ValueError("Check Episode 011 timing table and scene IDs.")
    quizzes = []
    for n,raw in sorted((int(k),v) for k,v in c["quiz"].items()):
        idx,fr,choices,why,whyfr = PROMPTS[n]
        r=byid[n]
        a=s[n-1]
        if (raw[0] if isinstance(raw,list) else raw)!=idx or len(a["items"])!=3:
            raise ValueError(f"Check scene {n} choices against the translated exercise.")
        reveal = [float(r['answer_'+lng]) for lng in ('en','fr')]
        if not all(0<x<r["end"]-r["begin"] for x in reveal):
            raise ValueError(f"Check scene {n} reveal timing.")
        # Stop just before the earlier of the two answers so a mid-question
        # switch cannot leak the solution from the other language.
        stop = round(float(r['begin'])+max(.1,min(reveal)-.55),3)
        options = [re.sub(r'^[ABC](?:\s*·\s*|\s{2,})','',x).strip() for x in a['items']]
        quizzes.append(dict(scene=n,start=r["begin"],end=r["end"],stop=stop,
                            label=[a['title'],fr],options=[options,choices],answer=idx,why=[why,whyfr]))
    captions=[subtitles(folder/(lng+'.srt')) for lng in ('en','fr')]
    chapters = [[byid[int(n)]["begin"],en,fr] for n,en,fr in c['chapters']]
    data = dict(chapters=chapters,quiz=quizzes,cues=captions)
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    out=folder/'Watch.html'
    out.write_text(PAGE.replace('@@DATA@@',payload), encoding='utf-8')
    print(out.name,len(quizzes),'checkpoints,',len(chapters),'chapters,',list(map(len,captions)),'cues')


PAGE=r"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>11 · Release gate · Mohamed Ali Ghouma</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--bg:#081321;--plate:#102337;--hi:#4df1cc;--soft:#acbed2;--white:#f5f8ff;--line:#294258;--warn:#ffb364;--red:#ff9087;--mono:ui-monospace,Consolas,monospace}
body{margin:0;color:var(--white);font:16px/1.53 system-ui,-apple-system,Segoe UI,sans-serif;background:radial-gradient(ellipse at 10% 12%,#123146 0%,transparent 42%),var(--bg);min-height:100vh}
main{width:min(1520px,94%);margin:auto;padding:21px 0 30px}
button,input,select{cursor:pointer;accent-color:var(--hi);font:inherit;color:inherit;min-width:0}
button,select{border:1px solid var(--line);border-radius:9px;padding:8px 12px;background:#102338;font-size:14px;font-weight:600;line-height:1.35}
button:hover,select:hover{border-color:var(--hi);color:var(--hi)}
button[aria-pressed=true],.solid{background:var(--hi);border-color:var(--hi);color:#08202a}
.solid:hover,button[aria-pressed=true]:hover{color:#08202a;background:#8bffe3}
button:focus-visible,select:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid var(--warn);outline-offset:3px}
a{color:var(--hi);text-underline-offset:4px}small,.tag,.mono{font:600 12px/1.4 var(--mono);letter-spacing:.07em;color:var(--hi);text-transform:uppercase}
h1,h2,p{margin:0;line-height:1.3}h1{font-size:clamp(23px,2.4vw,36px);letter-spacing:-.04em;font-weight:680;line-height:1.12;text-wrap:balance}h2{font-size:20px;letter-spacing:-.025em}
p{color:var(--soft);font-size:15px;line-height:1.53}
.flex,header,.identity,footer,.clock,.controls,.group{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.between,header,footer{justify-content:space-between}header{padding-bottom:18px;border-bottom:1px solid var(--line)}.identity{font-size:16px;font-weight:700;letter-spacing:-.025em}.identity span{font-size:13px;font-weight:450;color:var(--soft);letter-spacing:0}
.heading{display:grid;grid-template-columns:1fr auto;gap:12px;align-items:center;padding:22px 0}.heading .tag{margin-bottom:6px;display:block}.heading a{font-size:14px}
.group{gap:4px;background:#071827;border:1px solid var(--line);border-radius:12px;padding:3px}.group button{border:0;background:transparent}.group button[aria-pressed=true]{background:var(--hi)}
.grid{display:grid;grid-template-columns:minmax(0,2.45fr) minmax(325px,1fr);gap:20px;align-items:start}
.grid>*,aside>*,section{min-width:0}
aside{display:grid;gap:14px}
.box{padding:18px;border-radius:17px;border:1px solid var(--line);background:linear-gradient(165deg,#163048cf,#0f2235de);box-shadow:0 12px 30px #02060e29}
#stage{border:1px solid #335469;border-radius:17px;overflow:hidden;background:#030d16}
#stage:fullscreen{border:0;border-radius:0;display:grid;grid-template-rows:minmax(0,1fr) auto auto}
#stage:fullscreen video{height:100%;object-fit:contain}
video{display:block;width:100%;aspect-ratio:16/9;background:#050913}
#caption{display:grid;place-items:center;min-height:3.85em;font-size:clamp(16px,1.35vw,23px);line-height:1.32;padding:6px 18px;text-align:center;text-wrap:balance;color:#f5f8ff}
#caption[hidden], [hidden]{display:none!important}
#deck{padding:0 15px 13px;background:#091b2b}.clock{gap:10px;font:13px var(--mono);padding:7px 0 10px}.clock input{flex:1;margin:0;height:22px}
.controls{gap:7px;justify-content:space-between}.controls button,.controls select{padding:7px 10px;min-height:36px;font-size:14px}
.controls .flex{gap:6px}.controls label{font-size:13px;color:#c5d5e5}
#volume{width:74px}#play{min-width:95px}#hint{color:var(--warn);font-size:14px;margin-top:8px}
#guided{margin-top:14px;gap:14px;font-size:14px;justify-content:space-between;line-height:1.35;color:#cbdbeb}
#guided input{height:18px;width:18px;margin:0}#guided label{display:flex;align-items:center;gap:8px}
#quiz .tag,#lab .tag{color:var(--warn)}#quiz h2{margin:11px 0 13px;font-size:20px}
#score{font:13px var(--mono);color:var(--hi)}#answers{display:grid;gap:8px}
#answers button{display:flex;align-items:center;gap:10px;text-align:left;background:#0a1c30;font-weight:500;min-height:45px;padding:9px 10px}
#answers button span{font:600 13px var(--mono);color:var(--soft);display:grid;place-items:center;width:25px;height:25px;flex:none;border-radius:6px;background:#19334c}
#answers button[aria-pressed=true]{background:#163b39;color:var(--hi)}#answers button[aria-pressed=true].wrong{background:#412530;color:#ffaca8;border-color:#ff9087}
#feedback{margin-top:12px;font-size:14px;color:var(--soft)}#feedback.win{color:var(--hi)}#feedback.lose{color:var(--warn)}
#quiz .tools{margin-top:13px;gap:7px}.tools button{padding:7px 10px;font-size:13px}.tools .pager{margin-left:auto;display:flex;gap:4px}.pager button{font-size:15px;min-width:35px}
#chapters{margin-top:12px;display:grid;gap:4px;max-height:368px;overflow:auto;scrollbar-width:thin}#chapters button{display:grid;grid-template-columns:auto 1fr;gap:12px;text-align:left;font-weight:500;padding:10px 8px;border-color:transparent;background:transparent;align-items:center}
#chapters button[aria-current=true]{background:#173f46;color:#b1ffed}#chapters button span{font:13px var(--mono);color:#aac9df}
#chapters button[aria-current=true] span{color:var(--hi)}
#lab{margin:19px 0 0;padding:20px;scroll-margin-top:14px}#lab h2{margin:5px 0 8px;font-size:24px}#labTop{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
#labHelp{max-width:76ch}#inputs{display:grid;grid-template-columns:1.35fr 1fr .8fr .8fr 1fr;gap:10px;padding:18px 0}
#inputs label{display:grid;gap:5px;font-size:13px;color:#b6cadd}#inputs select{padding-inline:7px;width:100%;color:#eaf5ff;background:#0b1b2c;min-height:42px}
#labResult{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:8px}
#labResult div{position:relative;text-align:center;padding:13px 5px;background:#081727;border-radius:10px;border:1px solid var(--line);font-size:14px}
#labResult strong{display:block;color:#abc1d4;font:600 14px/1.5 var(--mono);margin-top:3px}
#labResult div.ok{border-color:#399886}#labResult div.ok strong{color:var(--hi)}
#labResult div.block{border-color:#da8574}#labResult div.block strong{color:var(--red)}
#labResult div.skip{opacity:.68}
#reason{margin:11px 0 0;font-size:15px;color:#f3f5ff}
#task{padding:11px 14px;margin:12px 0;font-size:14px;border:1px solid #355165;border-radius:9px;background:#172d42;color:#ffce92}
#labScore{font:14px var(--mono);color:var(--hi)}
footer{margin-top:22px;border-top:1px solid var(--line);padding-top:18px}footer p{font-size:13px;max-width:76ch}
@media(max-width:1120px){#inputs{grid-template-columns:repeat(2,minmax(0,1fr))}#labResult{gap:6px}.grid{gap:14px}}
@media(max-width:910px){.grid{grid-template-columns:1fr}#chapters{max-height:unset}.heading{padding:16px 0}main{width:94%;padding-top:12px}aside{grid-row:2}.grid>article{display:contents}#lesson{grid-row:1}#lab{grid-row:3;margin-top:0}#quiz{scroll-margin:12px}}
@media(max-width:590px){.box,#lab{padding:14px}.identity span,.smallhide{display:none}.group button{padding:8px 9px}.heading{grid-template-columns:1fr}.heading a{display:none}header{padding-bottom:10px}.clock{gap:5px;font-size:12px}.controls button,.controls select{padding:7px 8px;font-size:13px}#volume{width:55px}.controls .flex{gap:4px}.controls label{font-size:12px}#deck{padding:0 9px 10px}#caption{min-height:4.7em;font-size:16px;padding:5px 10px}#inputs,#labResult{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}#inputs label:last-child{grid-column:span 2}#labResult div{font-size:13px}#inputs select{font-size:13px;padding:9px 6px}#play{min-width:80px}}
@media(prefers-reduced-motion:no-preference){button{transition:background .15s,border-color .15s}#labResult .ok,#labResult .block{animation:appear .24s ease-out both}@keyframes appear{from{transform:translateY(3px);opacity:.5}to{transform:none;opacity:1}}}
</style></head>
<body><main>
<header>
<div class="identity"><svg width="39" height="34" viewBox="0 0 45 38" aria-hidden="true"><path stroke="#4df1cc" stroke-width="2.5" d="M22 9V4"/><circle cx="22" cy="3" r="2.8" fill="#ffb364"/><rect x="1" y="16" width="43" height="11" rx="3" fill="#4df1cc"/><rect x="6" y="9" width="33" height="25" rx="7" stroke="#4df1cc" fill="#0c2534" stroke-width="2"/><path d="M13 21l4-3-4-3m9 6h7" stroke="#4df1cc" stroke-width="2.3" stroke-linecap="round" fill="none"/><path stroke="#ffb364" stroke-width="2" d="M17 27h10"/></svg> Mohamed Ali Ghouma <span>DevOps Engineer</span></div>
<div class="group"><button id="en" lang="en">English</button><button id="fr" lang="fr">Français</button></div>
</header>
<div class="heading"><div><span class="tag">On-Call Lab &nbsp; / &nbsp; 011 &nbsp; / &nbsp; 30 min</span><h1 id="title"></h1></div><a id="labLink" href="#lab"></a></div>
<div class="grid"><article><div id="lesson">
<div id="stage">
<video id="film" muted playsinline preload="auto" disablepictureinpicture src="11-EN-FR.mp4"></video>
<audio id="sound" preload="auto" src="en.m4a"></audio>
<div id="caption"></div>
<div id="deck">
<div class="clock"><span id="position">00:00</span><input id="seek" type="range" min="0" max="1800" value="0" step="0.05"><span>30:00</span></div>
<div class="controls">
<div class="flex"><button id="play" class="solid"></button><button id="back">−10 s</button><button id="forward">+10 s</button></div>
<div class="flex"><button id="mute"></button><input id="volume" type="range" min="0" max="1" step=".01" value="1"></div>
<div class="flex">
<label><span id="ccLabel">CC</span> <select id="cc"><option value="auto">Auto</option><option value="en">EN</option><option value="fr">FR</option><option value="off">Off</option></select></label>
<select id="speed"><option value="0.8">0.8×</option><option value="0.9">0.9×</option><option value="1" selected>1×</option><option value="1.1">1.1×</option><option value="1.25">1.25×</option><option value="1.5">1.5×</option></select>
<button id="full">⛶</button>
</div></div></div></div>
<p id="hint" role="status"></p>
<div id="guided" class="flex"><label><input id="hold" type="checkbox"><span id="holdText"></span></label><a id="toQuiz" href="#quiz"></a></div>
</div>
<section class="box" id="lab">
<div id="labTop"><span class="tag" id="labTag"></span><span id="labScore"></span></div>
<h2 id="labTitle"></h2><p id="labHelp"></p>
<p id="task"></p><div id="inputs"></div>
<div class="flex"><button id="run" class="solid"></button><button id="reset"></button></div>
<div id="labResult"></div><p id="reason" role="status"></p>
</section>
</article>
<aside>
<section class="box" id="quiz">
<div class="flex between"><span class="tag" id="count"></span><span id="score"></span></div>
<h2 id="question"></h2><div id="answers"></div>
<p id="feedback" role="status"></p>
<div class="flex tools"><button id="review"></button><button id="continue" class="solid" hidden></button><div class="pager"><button id="prev">←</button><button id="next">→</button></div></div>
</section>
<section class="box"><span class="tag" id="chapterTitle"></span><div id="chapters"></div></section>
</aside></div>
<footer><span class="tag">Motion Studio · 5.0</span><p id="about"></p><a href="11-EN-FR.mp4" id="fileLink"></a></footer>
</main>
<script type="application/json" id="sources">@@DATA@@</script>
<script>
'use strict';
const q=id=>document.getElementById(id), v=q('film'),a=q('sound'),data=JSON.parse(q('sources').textContent),qs=data.quiz;
const num=x=>String(x).padStart(2,'0'),stamp=t=>num(Math.floor(t/60))+':'+num(Math.floor(t%60));
let lang=0, selected=0, curChapter=-1, prevScene=-1, guesses=[], stopped=new Set(),session=0,lastTime=0;
const T=(en,fr)=>lang?fr:en,txt=(id,s)=>q(id).textContent=s;
const UI={
title:['Stop a Release Before the First Failed Request','Bloquer une mise en production avant la première requête en échec'],
labLink:['Open practice lab ↓','Ouvrir le laboratoire ↓'],holdText:['Pause before each answer','Pause avant chaque réponse'],toQuiz:['Try a prediction →','Faire un pronostic →'],
chapterTitle:['Chapters','Chapitres'],continue:['Resume','Reprendre'],review:['Replay the question','Revoir la question'],labTag:['Practice lab · offline','Exercice hors ligne'],labTitle:['Can you earn a safe pass?','Saurez-vous obtenir le feu vert ?'],
labHelp:['Simulate the recorded checkout for cart-17. The gate expects pod-7, revision r42, HTTP 200 and EUR 12.99. Only the first failure is reported.','Simulez l’aperçu enregistré du panier cart-17. Le contrôle attend pod-7, la version r42, HTTP 200 et 12,99 €. Seul le premier échec est signalé.'],
run:['Check release','Tester la version'],reset:['Reset lab','Réinitialiser'],
about:['Local teaching simulation. No live orders or deployments. Keep the movie and both audio files in this folder.','Simulation locale. Aucune commande ni mise en production réelle. Conservez la vidéo et les deux pistes audio dans ce dossier.'],
fileLink:['Open MP4 ↗︎','Ouvrir le MP4 ↗︎']};
function label(id,en,fr){q(id).setAttribute('aria-label',T(en,fr));q(id).title=T(en,fr)}
function showResume(){const row=qs[selected];q('continue').hidden=!(v.paused&&v.currentTime>=row.start&&v.currentTime<row.end)}
function controlText(){showResume();txt('play',v.paused?T('▶︎ Play','▶︎ Lire'):T('Ⅱ Pause','Ⅱ Pause'));txt('mute',a.muted||a.volume===0?T('Sound on','Activer'):T('Mute','Couper'))}
function status(){txt('hint',v.error?T('Keep 11-EN-FR.mp4 next to this page.','Placez 11-EN-FR.mp4 à côté de cette page.'):a.error?T('Audio file missing. Keep en.m4a and fr.m4a next to the player.','Audio introuvable. Placez en.m4a et fr.m4a à côté du lecteur.'):'')}
function sync(force=false){if(a.readyState>=1&&v.readyState>=1&&(force||Math.abs(a.currentTime-v.currentTime)>.13))a.currentTime=v.currentTime}
function pause(){session++;v.pause();a.pause();controlText()}
function rejected(n){if(n!==session||v.seeking||v.readyState<3)return;pause();status();if(!q('hint').textContent)txt('hint',T('Select Play to resume audio.','Sélectionnez Lire pour reprendre le son.'))}
function play(){
  if(v.ended||v.currentTime>=1799.99)move(0);
  status();if(v.error||a.error)return;
  sync(true);const n=++session;v.playbackRate=a.playbackRate=Number(q('speed').value);
  Promise.all([v.play(),a.play()]).catch(()=>rejected(n))
}
function move(t,playAfter=false){
 t=Math.max(0,Math.min(1800,t));lastTime=t;v.currentTime=t;if(a.readyState>=1)a.currentTime=t;
 refresh();if(playAfter)play()
}
function soundSwitch(index){
 if(index===lang)return;
 const resume=!v.paused;pause();lang=index;a.src=lang?'fr.m4a':'en.m4a';a.load();localize();
 if(resume)play()
}
function toggle(){if(v.paused)play();else pause()}
q('en').onclick=()=>soundSwitch(0);q('fr').onclick=()=>soundSwitch(1);
q('play').onclick=v.onclick=toggle;
q('back').onclick=()=>move(v.currentTime-10);q('forward').onclick=()=>move(v.currentTime+10);
q('mute').onclick=()=>{if(!a.volume){a.volume=1;q('volume').value=1;a.muted=false}else a.muted=!a.muted;controlText()};
q('volume').oninput=e=>{a.volume=+e.target.value;a.muted=false;controlText()};
q('speed').onchange=e=>{a.playbackRate=v.playbackRate=+e.target.value};
q('cc').onchange=()=>refresh();
q('seek').oninput=e=>move(+e.target.value);
if(!document.fullscreenEnabled)q('full').hidden=true;
q('full').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else q('stage').requestFullscreen()};
document.onkeydown=e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||!['BODY','VIDEO'].includes(e.target.tagName))return;
 if(e.code==='Space'){e.preventDefault();toggle()}
 if(e.code==='ArrowLeft'||e.code==='ArrowRight'){e.preventDefault();move(v.currentTime+(e.code==='ArrowLeft'?-10:10))}
};
a.onloadedmetadata=()=>{a.playbackRate=+q('speed').value;sync(true);status()};
a.onerror=v.onerror=()=>{pause();status()};
v.onplay=controlText;v.onpause=()=>{if(v.paused)a.pause();controlText()};
v.onended=()=>{pause();stopped.clear()};
v.onseeking=()=>{if(v.seeking)sync(true)};
v.onwaiting=()=>{if(v.readyState<3&&v.currentTime>0&&!v.seeking)a.pause()};
function resumeAudio(){if(!v.paused&&!v.seeking&&v.readyState>=3){sync(true);const n=session;if(a.paused)a.play().catch(()=>rejected(n))}}
v.onplaying=resumeAudio;v.onseeked=resumeAudio;
function caption(t){
 const cc=q('cc').value;q('caption').hidden=cc==='off';if(cc==='off')return;
 const ix=cc==='auto'?lang:Number(cc==='fr'),r=data.cues[ix];let l=0,h=r.length;
 while(l<h){const mid=(l+h)>>1;if(r[mid][0]<=t)l=mid+1;else h=mid}
 const found=r[l-1],s=found&&t<found[1]?found[2]:'';
 if(q('caption').textContent!==s)txt('caption',s);q('caption').lang=ix?'fr':'en'
}
function reveal(i){
 selected=i;stopped.add(i);pause();question();
 if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 if(innerWidth<=910)q('quiz').scrollIntoView({block:'center'});
}
function refresh(){
 const t=v.currentTime;
 txt('position',stamp(t));q('seek').value=t;caption(t);
 const idx=data.chapters.reduce((acc,c,i)=>c[0]<=t?i:acc,0);
 if(idx!==curChapter){curChapter=idx;[...q('chapters').children].forEach((b,i)=>b.setAttribute('aria-current',i===idx?'true':'false'));
 const l=q('chapters'),active=l.children[idx];if(active){const offset=active.getBoundingClientRect().top-l.getBoundingClientRect().top;if(offset<0||offset+active.offsetHeight>l.clientHeight)l.scrollTop+=offset-6}}
 const i=qs.findIndex(x=>x.start<=t&&t<x.end);
 if(i>=0&&i!==prevScene){selected=i;question()}prevScene=i;
 if(i>=0&&q('hold').checked&&!stopped.has(i)&&guesses[i]===undefined&&lastTime<qs[i].stop&&t>=qs[i].stop&&t-lastTime<1.5)reveal(i);
 lastTime=t;showResume()
}
v.ontimeupdate=refresh;
setInterval(()=>{if(!v.paused&&!v.seeking){if(!a.seeking&&!a.paused&&v.readyState>=3&&a.readyState>=3)sync();refresh()}},125);
function button(text,fn){const b=document.createElement('button');b.textContent=text;b.onclick=fn;return b}
function question(){
 showResume();const row=qs[selected], g=guesses[selected], correct=g===row.answer;
 txt('count',T('Prediction ','Pronostic ')+num(selected+1)+' / '+num(qs.length));
 txt('score',qs.filter((x,i)=>guesses[i]===x.answer).length+' / '+qs.length+' ✓');
 txt('question',row.label[lang]);q('answers').replaceChildren(...row.options[lang].map((s,i)=>{
 const b=button(s,()=>{guesses[selected]=i;question();q('answers').children[i].focus({preventScroll:true})}),letter=document.createElement('span');letter.textContent='ABC'[i];b.prepend(letter);
 b.setAttribute('aria-pressed',String(g===i));if(g===i&&!correct)b.className='wrong';return b}));
 q('feedback').className=g===undefined?'':correct?'win':'lose';
 txt('feedback',g===undefined?T('Make a prediction or jump to the question at ','Faites un pronostic ou rejoignez la question à ')+stamp(row.start)+'.':correct?T('Correct. ','Exact. ')+row.why[lang]:T('Try again. ','Réessayez. ')+row.why[lang]);
}
function jump(t){move(t,true);if(innerWidth<=910)q('lesson').scrollIntoView({block:'start'})}
q('prev').onclick=()=>{selected=(selected+qs.length-1)%qs.length;question()};
q('next').onclick=()=>{selected=(selected+1)%qs.length;question()};
q('continue').onclick=()=>{stopped.add(selected);play();if(innerWidth<=910)q('lesson').scrollIntoView({block:'start'})};
q('review').onclick=()=>{delete guesses[selected];stopped.delete(selected);question();jump(qs[selected].start)};
q('labLink').onclick=q('toQuiz').onclick=pause;
const fields=[
 [['Destination','Destination'],[['Ready','Prête'],['Warming up','Démarrage'],['Terminating','Arrêt en cours']]],
 [['Receipt','Ticket'],[['Current','À jour'],['Missing','Absent'],['Stale','Ancien']]],
 [['Pod','Pod'],[['pod-7','pod-7'],['pod-2','pod-2']]],
 [['Revision','Version'],[['r42','r42'],['r41','r41']]],
 [['Total','Total'],[['EUR 12.99','12,99 €'],['EUR 0.00','0,00 €'],['USD 12.99','12,99 $ US']]],
];
const tasks=[
 ['01   Switch only the destination to warming up. Keep all other values correct.','01   Placez la destination en phase de démarrage. Gardez toutes les autres valeurs correctes.'],
 ['02   Restore readiness and expose a receipt from an older sample.','02   Rétablissez la disponibilité et présentez un ancien ticket.'],
 ['03   Select a current receipt, r41 and dollars. Which error appears first?','03   Sélectionnez un ticket à jour, la version r41 et le montant en dollars. Quelle erreur apparaît en premier ?'],
 ['04   Correct only the version. Expose the dollar price.','04   Corrigez seulement la version. Faites apparaître le prix en dollars.'],
 ['05   Recover the expected euro price and pass every check.','05   Rétablissez le prix en euros et franchissez tous les contrôles.'],
 ['Complete. You isolated a second fault and recovered a clean preview. Try another combination.','Terminé. Vous avez isolé une seconde erreur et rétabli un aperçu conforme. Essayez une autre combinaison.']
];
let values=[0,0,0,0,0],level=0,trial=null,missed=false;
function setupLab(){
 q('inputs').replaceChildren(...fields.map(([name,opts],i)=>{
 const l=document.createElement('label'),sel=document.createElement('select');l.textContent=name[lang];sel.id='evidence'+i;
 opts.forEach((v,j)=>sel.add(new Option(v[lang],j)));sel.value=values[i];
 sel.onchange=()=>{values[i]=+sel.value;trial=null;showLab()};l.append(sel);return l
 }));showLab()
}
function check(){
 const [ready,receipt,pod,rev,price]=values;
 if(ready)return [0,T('Hold. Establish readiness and rule out termination before using any receipt.','Blocage. Vérifiez la disponibilité et l’absence d’arrêt avant d’utiliser un ticket.')];
 if(receipt)return [1,receipt===1?T('Hold. The preview is missing.','Blocage. L’aperçu manque.'):T('Hold. The receipt belongs to a different sample.','Blocage. Le ticket provient d’un autre instantané.')];
 if(pod)return [2,T('Hold. The response mentions pod-2 but the destination is pod-7.','Blocage. La réponse mentionne pod-2 et la destination indique pod-7.')];
 if(rev)return [2,T('Hold. Revision r41 answered. The expected release is r42.','Blocage. La version r41 a répondu. La version attendue est r42.')];
 if(price)return [3,price===1?T('Hold. The total is zero.','Blocage. Le total est nul.'):T('Hold. The digits match but the currency is wrong.','Blocage. Les chiffres correspondent mais la devise est incorrecte.')];
 return [4,T('Pass. This simulated preview meets the stated conditions.','Feu vert. Cet aperçu simulé respecte les conditions indiquées.')]
}
function showLab(){
 txt('labScore',level+' / 5');txt('task',tasks[level][lang]);
 const names=[T('Destination','Destination'),T('Receipt','Ticket'),T('Pod + revision','Pod + version'),T('Checkout','Panier')];
 q('labResult').replaceChildren(...names.map((n,i)=>{
 const d=document.createElement('div'),mark=document.createElement('strong');d.textContent=n;
 d.className=trial===null?'':i<trial?'ok':i===trial?'block':'skip';
 mark.textContent=trial===null?'—':i<trial?'✓ OK':i===trial?T('HOLD','BLOCAGE'):T('SKIP','IGNORÉ');d.append(mark);return d
 }));txt('reason',trial===null?T('Change the evidence, then run the check.','Modifiez les indices puis lancez le test.'):check()[1]+(missed?T(' Match all conditions of the current task to advance.',' Respectez toutes les conditions de l’étape en cours pour avancer.'):''));

}
q('run').onclick=()=>{
 trial=check()[0];const goal=['10000','02000','00012','00002','00000'][level];missed=level<5&&goal!==values.join('');if(goal===values.join(''))level++;showLab()
};
q('reset').onclick=()=>{level=0;values=[0,0,0,0,0];trial=null;setupLab()};
function localize(){
 document.documentElement.lang=lang?'fr':'en';
 Object.entries(UI).forEach(([id,z])=>txt(id,z[lang]));
 q('cc').options[3].text=T('Off','Sans');
 label('seek','Seek','Position');label('volume','Volume','Volume');label('full','Full screen','Plein écran');label('speed','Playback speed','Vitesse de lecture');
 label('cc','Captions','Sous-titres');label('prev','Previous prediction','Pronostic précédent');label('next','Next prediction','Pronostic suivant');
 q('en').setAttribute('aria-pressed',String(!lang));q('fr').setAttribute('aria-pressed',String(!!lang));
 q('chapters').replaceChildren(...data.chapters.map(r=>{const b=button(r[lang+1],()=>jump(r[0])),t=document.createElement('span');t.textContent=stamp(r[0]);b.prepend(t);return b}));
 curChapter=-1;question();setupLab();controlText();status();refresh()
}
localize()
</script></body></html>"""

if __name__=="__main__":
    generate(Path(sys.argv[1]) if len(sys.argv)>1 else Path.cwd())
