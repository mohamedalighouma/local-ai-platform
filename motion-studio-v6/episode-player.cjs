'use strict';
// Self-contained review page. All media and artwork resolve from the project root.
const fs = require('node:fs');

function local(path) {
  const clean = String(path || '').replaceAll('\\', '/');
  if (!clean || /^[/]|:|[\x00-\x1f]/.test(clean) || clean.split('/').includes('..')) {
    throw new Error('Review media must be a relative file inside the studio');
  }
  return clean.split('/').map(encodeURIComponent).join('/');
}

function player({dest, video, shots, captions, title, number, duration}) {
  if (!shots.length || !Number.isFinite(duration) || duration <= 0) throw new Error('Missing episode timeline');
  const data = {
    video: local(video), title, number: String(number).padStart(2, '0'), duration,
    shots: shots.map(s => ({ t:s.t, end:s.end, action:s.action || s.beat || 'Episode',
      set:s.set || 'Story', beat:s.beat, panel:s.panel ? local(s.panel) : '' })),
    captions: captions.map(({start, end, text}) => ({start, end, text}))
  };
  const safe = JSON.stringify(data).replaceAll('<','\\u003c').replaceAll('\u2028','\\u2028').replaceAll('\u2029','\\u2029');
  const page = String.raw`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; media-src 'self' file: blob:; img-src 'self' file:; font-src 'self' file:">
<title>Motion Studio • Episode review</title>
<style>
@font-face{font-family:Flight;font-weight:700;src:url('audio/SignalFlight/visual/Montserrat_700Bold.ttf')}
*{box-sizing:border-box}
:root{color-scheme:dark;--teal:#78f3e8;--gold:#ffce68;--soft:#b6c8e3;--line:#293e60;--ink:#09162d}
body{margin:0;color:#f2f7ff;background:radial-gradient(ellipse at 10% -30%,#1a3560,transparent 58%),#091327;font:16px/1.45 system-ui,sans-serif}
main{width:min(1480px,93%);margin:clamp(16px,3vw,48px) auto}
header,footer,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}
.brand,.tag,h2,b,.time{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.brand,.tag{color:var(--teal);display:flex;gap:10px;align-items:center}
.brand i{width:26px;height:26px;background:var(--gold);clip-path:polygon(50% 0,65% 35%,100% 50%,65% 65%,50% 100%,35% 65%,0 50%,35% 35%)}
.sub{color:var(--soft);border-left:1px solid #476384;padding-left:12px}
.tag{color:var(--gold)}
h1{font:700 clamp(24px,3vw,43px)/1.13 Flight,system-ui,sans-serif;margin:19px 0 8px;letter-spacing:-.04em;overflow-wrap:anywhere}
p,footer{margin:0;color:var(--soft);font-size:14px}
article{display:grid;grid-template-columns:minmax(0,2.4fr) minmax(310px,1fr);gap:clamp(16px,2.3vw,36px);margin-top:24px;align-items:start}
video{display:block;width:100%;aspect-ratio:16/9;background:#071022;border-radius:14px;box-shadow:0 10px 24px #02061350}
video::cue{color:#fff;background:#060f20e8;font-size:80%}
button,label{font:600 14px/1.35 system-ui,sans-serif;cursor:pointer;color:inherit;background:#142848;border:1px solid #334f79;border-radius:9px;padding:10px 14px}
button:hover,label:hover,button[aria-current=true]{background:#24426a}
button:focus-visible,label:focus-within{outline:2px solid var(--teal);outline-offset:2px}
button:disabled{opacity:.55;cursor:default}
#actions{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 23px}
#theme{background:var(--teal);color:var(--ink);border-color:transparent}
#theme:hover{background:#b4fffb}
#details{font-size:17px;font-weight:550;margin-top:5px}
h2{display:flex;justify-content:space-between;color:var(--soft);margin:1px 5px 13px}
nav{height:clamp(305px,37vw,665px);overflow-y:auto;scrollbar-width:thin;scrollbar-color:#496285 #14233a;padding:3px 8px 3px 3px}
nav button{display:flex;width:100%;align-items:center;gap:12px;padding:10px 8px;background:transparent;font-size:14px;font-weight:450;text-align:left;border:none;border-bottom:1px solid var(--line);border-radius:8px;overflow-wrap:anywhere}
nav button[aria-current=true]{box-shadow:inset 3px 0 var(--teal)}
.thumb{display:grid;place-items:center;flex:0 0 32%;aspect-ratio:16/9;min-width:0;background:linear-gradient(130deg,#193c67,#10223c);border-radius:5px;color:var(--teal);font-weight:bold;overflow:hidden}
.thumb img{width:100%;height:100%;object-fit:cover}
b{display:block;color:var(--gold);font-variant-numeric:tabular-nums;margin-bottom:4px;letter-spacing:.03em}
footer{border-top:1px solid var(--line);padding-top:18px;margin-top:24px}
input{position:absolute;width:1px;height:1px;opacity:0}
.time{color:var(--teal);font-variant-numeric:tabular-nums}
[hidden]{display:none}
@media(max-width:850px){.brand{font-size:11px}.brand .sub{display:none}article{display:block;margin-top:18px}aside{margin-top:26px}nav{height:47vh}.thumb{max-width:145px}#actions{margin:13px 0 16px;gap:6px}#actions button{font-size:13px;padding:10px}#details{font-size:15px}}
</style></head>
<body><main>
<header><div class="brand"><i aria-hidden="true"></i>The Kubernetes Adventures <span class="sub">Journey into the AI Cluster</span></div><div class="tag" id="episode"></div></header>
<h1 id="title"></h1><p id="credit"></p>
<article><section>
<video id="film" aria-label="Episode player" controls playsinline preload="metadata" poster="assets/Company.jpg"></video>
<div id="actions"><button id="restart">First shot</button><button id="theme">Play opening</button><button id="skip">Skip opening</button></div>
<div class="time" id="time"></div><div id="details"></div>
</section>
<aside><h2>Shot index <span id="count"></span></h2><nav aria-label="Storyboard"></nav></aside></article>
<footer><span id="note" role="status">Select a shot to review it. English captions are available in the player.</span>
<label>Open a local MP4<input id="file" type="file" accept="video/mp4,.mp4"></label></footer>
</main><script>
'use strict';
const data=${safe};
const {shots, captions}=data;
const el=id=>document.getElementById(id);
const v=el('film'),nav=document.querySelector('nav'),note=el('note'),standard=note.textContent;
const pad=n=>String(n).padStart(2,'0');
const stamp=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60));
const intro=shots.find(q=>q.beat==='opening');
let selected=-1, objectURL, fallback, compatible=true;
document.title=data.title+' • Mohamed Ali Ghouma';
el('title').textContent=data.title;
el('episode').textContent='Episode '+data.number;
el('credit').textContent='Created by Mohamed Ali Ghouma   ·   English   ·   '+stamp(Math.round(data.duration));
el('count').textContent=shots.length+' shots';
function jump(t){
  if(v.readyState<1||!compatible)return;
  v.currentTime=t;
  v.play().catch(()=>{});
}
el('restart').onclick=()=>jump(shots[0].t);
el('theme').hidden=el('skip').hidden=!intro;
if(intro){el('theme').onclick=()=>jump(intro.t);el('skip').onclick=()=>jump(intro.end)}
for(const [i,s] of shots.entries()){
  const b=document.createElement('button'),th=document.createElement('span'),txt=document.createElement('span'),head=document.createElement('b');
  th.className='thumb';th.setAttribute('aria-hidden','true');
  const placeholder=()=>{th.textContent=s.beat==='opening'?'★':pad(i+1)};
  if(s.panel){
    const im=new Image();im.alt='';im.loading='lazy';im.onerror=placeholder;
    im.src=s.panel;th.append(im);
  }else placeholder();
  head.textContent=stamp(s.t)+'   /   '+(s.beat==='opening'?'Opening':s.set);
  txt.append(head,document.createTextNode(s.action));b.append(th,txt);
  b.onclick=()=>jump(s.t);nav.append(b);
}
function display(){
  const t=v.currentTime||0;
  let i=shots.findIndex(q=>q.end>t);
  if(i<0)i=shots.length-1;
  el('time').textContent='Shot '+pad(i+1)+'   /   '+stamp(t)+' of '+stamp(Math.round(data.duration));
  if(selected===i)return;
  if(selected>=0)nav.children[selected].removeAttribute('aria-current');
  selected=i;
  const item=nav.children[i];
  item.setAttribute('aria-current','true');
  el('details').textContent=shots[i].action;
  if(!nav.matches(':hover')&&!nav.contains(document.activeElement)){
    const pos=item.getBoundingClientRect(),box=nav.getBoundingClientRect();
    if(pos.top<box.top||pos.bottom>box.bottom)nav.scrollTop+=pos.top-box.top-10;
  }
}
function controls(enabled){
  compatible=enabled;
  for(const b of document.querySelectorAll('button'))b.disabled=!enabled;
}
function load(src){
  controls(false);
  if(fallback)fallback.mode='disabled';
  v.src=src;v.load();
}
v.onerror=()=>{controls(false);note.textContent='Choose this episode with Open a local MP4. The video stays on this device.'};
v.onloadedmetadata=()=>{
  const matches=Math.abs(v.duration-data.duration)<0.09;
  controls(matches);
  if(!matches){note.textContent='This file has a different runtime. The shot index and fallback captions are disabled.';return}
  note.textContent=standard;
  const tracks=Array.from(v.textTracks);
  const native=tracks.some(x=>x!==fallback&&['subtitles','captions'].includes(x.kind));
  if(!native&&captions.length&&typeof VTTCue!=='undefined'){
    if(!tracks.includes(fallback))fallback=v.addTextTrack('captions','English','en');
    fallback.mode='showing';
    if(!fallback.cues.length){
      for(const c of captions){
        const text=c.text.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
        fallback.addCue(new VTTCue(c.start/1000,c.end/1000,text));
      }
    }
  }
  display();
};
v.ontimeupdate=v.onseeked=()=>{if(compatible)display()};
v.onplaying=()=>{if(compatible)display()};
el('file').onchange=e=>{
  const f=e.target.files[0];if(!f)return;
  if(objectURL)URL.revokeObjectURL(objectURL);
  objectURL=URL.createObjectURL(f);load(objectURL);
};
display();load(data.video);
</script></body></html>`;
  fs.writeFileSync(dest, page, 'utf8');
}
module.exports={player};
