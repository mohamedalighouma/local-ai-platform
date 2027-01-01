'use strict';
// Run with Node in Studio. Publish one local, self-contained status snapshot.
const fs=require('node:fs'),path=require('node:path');
const root=path.dirname(__dirname);
const read=file=>JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
const fileSize=file=>{try{const st=fs.statSync(path.join(root,file));return st.isFile()?st.size:0}catch{return 0}};
const lessons=read(path.join(__dirname,'selection.json'));
const seen=new Set(),counts={total:0,en:0,fr:0,h:0,v:0};
const rows=lessons.map(rec=>{
  if(!/^M\d{4}$/.test(rec.id)||seen.has(rec.id))throw Error('Invalid or duplicate ID');
  seen.add(rec.id);
  const x={id:rec.id,type:rec.type,source:rec.source,ready:0};
  for(const lang of ['en','fr']){
    const item=rec[lang],name=rec.id+'-'+lang.toUpperCase();
    const srt='Output/Captions/'+name+'.srt';
    const z=x[lang]={title:item.title,chapters:item.beats.map(([start,end,heading,,line])=>[start,end,heading,line]),srt:fileSize(srt)?srt:null};
    for(const mode of ['h','v']){
      const mp4='Output/'+(mode==='h'?'YouTube':'Reels-TikTok')+'/'+name+'.mp4';
      const size=fileSize(mp4);
      z[mode]=null;
      if(!size)continue;
      try{
        const q=read(path.join(root,'QA',name+'-'+mode+'.ok'));
        if(q.id===name&&q.layout===mode&&q.seconds===300&&q.frames===9000&&q.bytes===size){
          z[mode]={url:mp4,bytes:size};
          x.ready++;counts.total++;counts[mode]++;counts[lang]++;
        }
      }catch{/* An absent or incomplete marker keeps this MP4 off the verified list. */}
    }
  }
  return x;
});
if(!rows.length)throw Error('Expected at least one selected tutorial.');
const snapshot=JSON.stringify({rows,counts,when:new Date().toISOString()}).replaceAll('<','\\u003c');
function screen(){
  'use strict';
  const $=id=>document.getElementById(id),put=(id,val)=>$(id).textContent=val;
  const {rows,counts,when}=JSON.parse($('catalog').textContent);
  const hash=location.hash.match(/^#(M\d{4})-(en|fr)-(h|v)$/);
  let lesson=(hash&&rows.find(x=>x.id===hash[1]))||rows.find(x=>x.ready>0)||rows[0];
  const pref=['enh','frh','env','frv'].find(p=>lesson[p.slice(0,2)][p[2]])||'enh';
  let lang=hash?hash[2]:pref.slice(0,2),mode=hash?hash[3]:pref[2],visible=[],current=-1;
  const T=(en,fr)=>lang==='en'?en:fr;
  const label=t=>({case:T('Case study','Cas pratique'),test:T('Challenge','Défi'),ai:T('AI workshop','Atelier IA')})[t];
  const fmt=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(Math.floor(s%60)).padStart(2,'0');
  const el=(tag,txt,cls)=>{const a=document.createElement(tag);if(txt!=null)a.textContent=txt;if(cls)a.className=cls;return a};
  const normalize=x=>String(x).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const player=$('film'),list=$('list'),cues=$('cues');
  const accepted=()=>lesson[lang][mode];
  const tag=(id,select)=>$(id).setAttribute('aria-pressed',select?'true':'false');
  function copy(){
    document.documentElement.lang=lang;
    put('header',T('Production review','Suivi de production'));
    put('progress',counts.total+' / '+(4*rows.length)+' MP4 '+T('verified','vérifiés'));
    $('meter').max=4*rows.length;$('meter').value=counts.total;
    put('snapshot',T('Updated ','Mis à jour ')+new Date(when).toLocaleString(T('en-GB','fr-FR'),{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',second:'2-digit'}));
    put('reload',T('Reload status','Actualiser'));
    put('library',T('Tutorials','Tutoriels'));
    put('clear',T('Clear','Effacer'));
    $('search').placeholder=T('Search by title or ID','Titre ou identifiant');
    $('search').setAttribute('aria-label',$('search').placeholder);
    put('prev',T('← Previous','← Précédent'));put('next',T('Next →','Suivant →'));
    put('choose',T('Audio and interface','Voix et interface'));
    put('format',T('Frame','Cadrage'));
    put('htext',T('YouTube','YouTube'));put('vtext',T('Reels + TikTok','Reels + TikTok'));
    put('statusnote',T('This page is a snapshot. Reload after a render to see newly verified files. Playback never refreshes automatically.','Cette page affiche un instantané. Actualisez après un rendu pour voir les fichiers vérifiés. Aucune actualisation automatique pendant la lecture.'));
    put('subtitles',T('Subtitles','Sous-titres'));
    put('open',T('Open MP4 ↗','Ouvrir MP4 ↗'));
    put('chapterTitle',T('Chapter guide','Guide des chapitres'));
    put('about',T('Each language has two exports. One vertical video serves Instagram Reels and TikTok.','Chaque langue dispose de deux versions. La même vidéo verticale sert à Instagram Reels et à TikTok.'));
    for(const k of ['en','fr','h','v'])put(k+'count',counts[k]+' / '+rows.length*2);
    tag('en',lang==='en');tag('fr',lang==='fr');tag('h',mode==='h');tag('v',mode==='v');
  }
  function queue(){
    const term=normalize($('search').value.trim());
    visible=rows.filter(x=>normalize([x.id,x.en.title,x.fr.title,x.source,label(x.type)].join(' ')).includes(term));
    list.replaceChildren();let selected;
    for(const x of visible){
      const b=el('button',null,'item'+(x===lesson?' chosen':''));
      const top=el('span',null,'itemtop');
      top.append(el('span',x.id,'mono'),el('span',x.ready+' / 4',x.ready===4?'done':''));
      b.append(top,el('span',x[lang].title,'itemtitle'));
      const strip=el('span',null,'strip');
      for(const l of ['en','fr']){
        strip.append(el('span',l.toUpperCase()));
        for(const m of ['h','v']){
          const tile=el('i',null,m+(x[l][m]?' ok':''));
          tile.title=l.toUpperCase()+' · '+(m==='h'?'YouTube':'Reels + TikTok')+' · '+(x[l][m]?T('Verified','Vérifié'):T('Waiting','En attente'));
          tile.setAttribute('aria-label',tile.title);strip.append(tile);
        }
      }
      b.append(strip);b.onclick=()=>{lesson=x;refresh();if(innerWidth<850)$('main').scrollIntoView({block:'start'})};
      if(x===lesson){selected=b;b.setAttribute('aria-current','true')}
      list.append(b);
    }
    if(!visible.length)list.append(el('p',T('No titles found. Try another ID.','Aucun résultat. Essayez un autre identifiant.'),'empty'));
    put('matches',visible.length+' / '+rows.length);
    const idx=visible.indexOf(lesson);
    $('prev').disabled=idx<=0;$('next').disabled=!visible.length||idx===visible.length-1;
    if(selected){
      const top=selected.offsetTop,height=selected.offsetHeight;
      if(top<list.scrollTop)list.scrollTop=top;
      else if(top+height>list.scrollTop+list.clientHeight)list.scrollTop=top+height-list.clientHeight;
    }
  }
  function selectCue(t){
    const c=lesson[lang].chapters;
    let i=c.findIndex(a=>a[1]>t);if(i<0)i=c.length-1;
    if(current===i)return;
    current=i;
    [...cues.children].forEach((b,j)=>b.classList.toggle('now',j===i));
    put('spoken',c[i][3]);put('cuehead',fmt(c[i][0])+'   /   '+c[i][2]);
  }
  function link(id,url){
    const a=$(id);
    if(url){a.href=url;a.removeAttribute('aria-disabled')}
    else {a.removeAttribute('href');a.setAttribute('aria-disabled','true')}
  }
  function refresh(){
    copy();queue();
    const text=lesson[lang],file=accepted();
    try{history.replaceState(null,'','#'+lesson.id+'-'+lang+'-'+mode)}catch{}
    put('lesson',text.title);
    put('context',[lesson.id,label(lesson.type),lang.toUpperCase(),mode==='h'?'16:9':'9:16','05:00'].join('   /   '));
    $('stage').classList.toggle('portrait',mode==='v');
    player.pause();player.removeAttribute('src');player.hidden=!file;
    $('pending').hidden=!!file;
    if(file){player.setAttribute('src',file.url);player.setAttribute('aria-label',text.title)}
    player.load();
    put('status',file?T('Verified','Vérifié'):T('Awaiting verification','En attente de vérification'));
    $('status').classList.toggle('done',!!file);
    put('size',file?'9 000 '+T('frames','images')+'  ·  '+(file.bytes/1000000).toLocaleString(T('en-GB','fr-FR'),{maximumFractionDigits:1})+' '+T('MB','Mo'):'');
    put('waitHead',T('Waiting for this export','En attente du fichier'));
    put('waitName',lesson.id+'-'+lang.toUpperCase()+'.mp4');
    put('waitText',T('After rendering and verification, reload this page to play the video.','Après le rendu et la vérification, actualisez la page pour lire la vidéo.'));
    link('open',file?.url);$('open').hidden=!file;
    for(const l of ['en','fr']){
      const a=$(l+'sub'),url=lesson[l].srt;
      link(l+'sub',url);
      a.textContent=l.toUpperCase()+' · SRT'+(url?' ↓':T(' pending',' à venir'));
      if(url)a.download=lesson.id+'-'+l.toUpperCase()+'.srt';
    }
    $('variants').replaceChildren();
    for(const l of ['en','fr'])for(const m of ['h','v']){
      const b=el('button',null,'variant'+(lesson[l][m]?' verified':''));
      b.setAttribute('aria-pressed',l===lang&&m===mode?'true':'false');
      b.append(el('strong',l.toUpperCase()+'  ·  '+(m==='h'?'16:9':'9:16')),el('span',lesson[l][m]?T('Verified','Vérifié'):T('Waiting','En attente')));
      b.onclick=()=>{if(l!==lang||m!==mode){lang=l;mode=m;refresh()}};
      $('variants').append(b);
    }
    current=-1;cues.replaceChildren();
    for(const [a,,heading] of text.chapters){
      const b=el('button',null,'cue');b.append(el('span',fmt(a),'mono'),el('span',heading));
      b.onclick=()=>{if(file)player.currentTime=a;selectCue(a)};
      cues.append(b);
    }
    selectCue(0);
  }
  player.ontimeupdate=()=>{if(accepted()&&player.readyState)selectCue(player.currentTime)};
  player.onerror=()=>{if(accepted()&&player.hasAttribute('src'))put('size',T('Cannot play here. Open the MP4 directly.','Lecture impossible ici. Ouvrez le fichier MP4.'))};
  $('reload').onclick=()=>location.reload();
  $('prev').onclick=()=>{const i=visible.indexOf(lesson);if(i>0){lesson=visible[i-1];refresh()}};
  $('next').onclick=()=>{const i=visible.indexOf(lesson);if(visible[i+1]){lesson=visible[i+1];refresh()}};
  for(const l of ['en','fr'])$(l).onclick=()=>{if(lang!==l){lang=l;refresh()}};
  for(const m of ['h','v'])$(m).onclick=()=>{if(mode!==m){mode=m;refresh()}};
  $('search').oninput=queue;
  $('clear').onclick=()=>{$('search').value='';queue();$('search').focus()};
  refresh();
}
const html=`<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline';style-src 'unsafe-inline';media-src 'self' file:;connect-src 'none';base-uri 'none'">
<title>On-Call Lab • Mohamed Ali Ghouma • 051–200</title>
<style>
*{box-sizing:border-box}html{color-scheme:dark;--base:#081525;--panel:#102238;--ink:#f3f8ff;--dim:#b3c9df;--line:#2b4662;--mint:#70e7c7;--gold:#ffcb78;--blue:#8fcaff;--hilite:#183450}
body{margin:0;color:var(--ink);background:var(--base);font:15px/1.45 'Segoe UI',system-ui,sans-serif}
h1,h2,p{margin:0}button,input,a{font:inherit;color:inherit}button,a,input{border-radius:8px;min-width:0}button,a{cursor:pointer;border:1px solid var(--line);background:#152c46;padding:9px 13px;font-size:14px;font-weight:600;text-decoration:none}
button:hover,a[href]:hover{border-color:var(--mint);background:var(--hilite)}
a[aria-disabled],button:disabled{opacity:.55;cursor:default}button:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
[hidden]{display:none!important}.inner{margin:auto;max-width:1640px;padding-inline:clamp(16px,3vw,54px)}
header{border-bottom:1px solid var(--line);background:#0d1d30}
.head,.row,.bar,.flow,.itemtop,.strip,.toggle{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.head,.bar,.itemtop{justify-content:space-between}.head{padding-block:19px;gap:18px}
.brand{font-size:23px;font-weight:750;letter-spacing:-.7px}.brand strong{color:var(--mint)}.mark{display:inline-block;width:33px;height:20px;transform:skew(-22deg);background:linear-gradient(90deg,var(--mint) 23%,transparent 23% 38%,var(--blue) 38% 61%,transparent 61% 76%,white 76%);margin:0 12px 0 3px;vertical-align:-2px}
.mono,.kicker,.strip{font:600 12px/1.45 Consolas,'Courier New',monospace;letter-spacing:.045em}
.kicker{text-transform:uppercase;color:var(--blue)}.progress{min-width:min(100%,290px);flex:1;max-width:460px}#progress{font-size:17px;font-weight:650}#snapshot,#about,#statusnote,.sub,.itemtop{color:var(--dim);font-size:13px}
progress{display:block;width:100%;height:7px;accent-color:var(--mint);border:0;border-radius:4px;overflow:hidden;background:var(--line);margin-top:7px}
progress::-webkit-progress-bar{background:var(--line)}progress::-webkit-progress-value{background:var(--mint)}
.grid{display:grid;grid-template-columns:clamp(290px,25vw,365px) minmax(0,1fr);gap:clamp(20px,2.4vw,36px);padding-block:24px}
aside{min-width:0;position:sticky;top:15px;align-self:start;border-radius:16px;border:1px solid var(--line);background:#0d1c30}
.side{padding:18px 16px 13px}h2{font-size:18px;letter-spacing:-.3px}.searchbar{margin-top:14px;display:flex;gap:8px}input{width:100%;padding:10px 12px;background:var(--base);border:1px solid var(--line)}input::placeholder{color:var(--dim)}
#list{overflow:auto;position:relative;max-height:calc(100vh - 244px);min-height:155px;scrollbar-color:#476683 transparent;scrollbar-width:thin}
.item{border:0;border-top:1px solid #20354c;display:block;width:100%;background:transparent;text-align:left;border-radius:0;padding:13px 18px;font-weight:500;overflow-wrap:anywhere}
.item:hover{background:#102843}.item.chosen{box-shadow:inset 4px 0 0 var(--mint);background:#18334d}
.item.chosen .mono,.done{color:var(--mint)!important}.strip{gap:7px;color:var(--dim);font-size:11px}
.strip span:nth-of-type(2){margin-left:10px}.strip i{display:block;background:#3a5774;border-radius:2px}.strip .h{width:16px;height:9px}.strip .v{width:8px;height:13px}.strip .ok{background:var(--mint)}
.itemtitle{display:block;margin:4px 0 9px;font-weight:600;font-size:15px;line-height:1.35}.empty{padding:16px;color:var(--dim)}
#main{min-width:0;scroll-margin:12px}#context{color:var(--mint);text-transform:uppercase;white-space:pre-wrap}
h1{font-size:clamp(27px,2.55vw,43px);line-height:1.12;letter-spacing:-.04em;margin:10px 0 18px;overflow-wrap:anywhere;max-width:1100px}
.selector{display:flex;flex-wrap:wrap;gap:12px 22px;justify-content:space-between;margin-bottom:16px}
.toggle{gap:7px;margin-top:5px}.toggle button{display:inline-flex;align-items:center;gap:10px}.toggle button span.mono{font-size:11px;color:var(--dim)}
.toggle button[aria-pressed=true]{background:var(--mint);color:#082a32;border-color:var(--mint)}.toggle button[aria-pressed=true] span.mono{color:#144850}
.stage{display:grid;place-items:center;position:relative;border-radius:15px;overflow:hidden;background:#050d16;border:1px solid var(--line)}
video{width:100%;display:block;max-height:69vh;aspect-ratio:16/9;background:#040910}
.portrait video{aspect-ratio:9/16;width:auto;max-width:100%;height:min(68vh,750px)}
#pending{position:relative;display:grid;align-content:center;justify-items:center;gap:13px;text-align:center;padding:clamp(15px,4.5vw,70px) 25px;min-height:clamp(255px,29vw,425px);width:100%;background:radial-gradient(ellipse at 50% 35%,#143551 0%,transparent 70%),repeating-linear-gradient(0deg,#1d3c592b 0 1px,transparent 1px 40px),repeating-linear-gradient(90deg,#1d3c592b 0 1px,transparent 1px 40px),#091728}
.portrait #pending{max-width:345px;min-height:440px;padding:24px}
#wave{width:112px;color:var(--mint)}#waitHead{font-size:clamp(19px,2.2vw,29px);line-height:1.18;letter-spacing:-.4px}#waitName{color:var(--blue)}#waitText{max-width:430px;color:var(--dim)}
.below{margin:15px 0}#status{color:var(--gold);font-size:14px;font-weight:700}#status::before,.variant span::before{content:'';margin-right:7px;display:inline-block;width:7px;height:7px;border-radius:50%;background:currentColor;vertical-align:1px}
#open{display:inline-block;color:var(--mint)}#variants{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.variant{display:grid;text-align:left;gap:4px;padding:12px 14px;background:#0f2237}.variant span{font-size:13px;color:var(--dim);font-weight:500}.variant.verified span{color:var(--mint)}.variant[aria-pressed=true]{border-color:var(--mint);background:#173449}
.captions{margin:18px 0}.captions a{font-size:13px;padding:7px 10px}.notes{border-top:1px solid var(--line);padding-top:18px;margin:17px 0}
#cues{display:flex;gap:8px;flex-wrap:wrap;margin-block:12px}.cue{display:flex;gap:8px;padding:7px 10px;align-items:center;text-align:left;background:transparent;font-size:13px}
.cue .mono{color:var(--blue)}.cue.now{color:var(--mint);border-color:#539b97;background:#102e3d}
.transcript{padding:16px;background:var(--panel);border-radius:12px;margin:15px 0}
#cuehead{color:var(--mint);margin-bottom:5px}#spoken{font-size:16px;line-height:1.6;overflow-wrap:anywhere}
#about,#statusnote{max-width:860px;margin-top:7px}
@media(max-width:1080px){.grid{grid-template-columns:265px minmax(0,1fr)}.toggle button{gap:7px;padding:8px 10px}.variant{padding:9px 10px}}
@media(max-width:849px){.grid{grid-template-columns:minmax(0,1fr)}aside{position:static;order:2}#list{max-height:42vh}.head{gap:12px}.progress{order:3;max-width:none;flex-basis:100%}.inner{padding-inline:16px}#main{order:1}.grid{padding-top:16px}.notes{margin-bottom:0}#variants{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.head{padding-block:14px}.brand{font-size:19px}.mark{width:25px;height:16px}.kicker{font-size:11px}.row{gap:7px}button,a{padding:8px 10px;font-size:13px}.toggle{gap:7px}.toggle button{font-size:13px;padding:8px;gap:6px}#snapshot{font-size:12px}#progress{font-size:15px}#context{font-size:11px}h1{font-size:26px;margin-block:14px}.selector{gap:9px}.grid{gap:16px}.portrait #pending{min-height:330px}.cue{font-size:12px;padding:6px 8px}#pending{padding:22px 18px}}
</style></head>
<body>
<header><div class="inner head">
<div><div class="brand"><i class="mark"></i>On-Call <strong>Lab</strong></div><div class="kicker">Motion Studio V5.0</div></div>
<div class="progress"><div class="bar"><span id="progress"></span><span id="snapshot"></span></div><progress id="meter" aria-label="MP4"></progress></div>
<button id="reload"></button></div></header>
<div class="inner grid">
<aside><div class="side"><div class="bar"><h2 id="library"></h2><span id="matches" class="mono"></span></div><div class="searchbar"><input id="search" type="search"><button id="clear"></button></div></div><div id="list"></div></aside>
<main id="main">
<div class="bar"><span class="kicker" id="header"></span><div class="row"><button id="prev"></button><button id="next"></button></div></div>
<div id="context" class="mono"></div><h1 id="lesson"></h1>
<div class="selector">
<div><div class="kicker" id="choose"></div><div class="toggle"><button id="en">EN <span id="encount" class="mono"></span></button><button id="fr">FR <span id="frcount" class="mono"></span></button></div></div>
<div><div class="kicker" id="format"></div><div class="toggle"><button id="h"><span id="htext"></span><span id="hcount" class="mono"></span></button><button id="v"><span id="vtext"></span><span id="vcount" class="mono"></span></button></div></div>
</div>
<div id="stage" class="stage">
<video id="film" controls playsinline preload="metadata" hidden></video>
<div id="pending">
<svg id="wave" viewBox="0 0 112 46" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" aria-hidden="true"><path d="M4 20v6 M17 15v16 M30 9v28 M43 15v16 M56 4v38 M69 10v26 M82 17v12 M95 11v24 M108 20v6"/></svg>
<h2 id="waitHead"></h2><div class="mono" id="waitName"></div><p id="waitText"></p>
</div></div>
<div class="bar below"><div class="row"><span id="status"></span><span class="sub" id="size"></span></div><a id="open" target="_blank" rel="noopener" hidden></a></div>
<div id="variants"></div>
<div class="captions row"><span id="subtitles"></span><a id="ensub"></a><a id="frsub"></a></div>
<p id="statusnote"></p>
<section class="notes"><h2 id="chapterTitle"></h2><div class="transcript"><div id="cuehead" class="mono"></div><p id="spoken"></p></div><div id="cues"></div></section>
<p id="about"></p></main>
</div>
<script id="catalog" type="application/json">${snapshot}</script>
<script>(${screen.toString()})();</script>
</body></html>`;
const dest=path.join(root,'Review.html'),tmp=dest+'.'+process.pid+'.tmp';
fs.writeFileSync(tmp,html,{encoding:'utf8',flag:'wx'});
fs.renameSync(tmp,dest);
console.log('Review.html',counts.total+'/'+4*rows.length,'verified MP4 files');

try{require('./collection.cjs')}catch(e){console.error(e.message)}
