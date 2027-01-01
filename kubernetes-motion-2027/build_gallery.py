"""Generate one portable gallery. Fonts, portrait and editorial copy are embedded."""
from pathlib import Path
from base64 import b64encode
from urllib.parse import urlsplit
from datetime import date, timedelta
from calendar_plan import agenda
import json
import html
import re

BASE = Path(__file__).resolve().parent
KIT = BASE
INVENTORY = KIT / "motion" / "copy.json"


def clean(posts):
    if not isinstance(posts, list) or len(posts) != 260:
        raise ValueError("The 2027 season requires exactly 260 episodes")
    slots = list(agenda(posts))
    seen = set()
    clean_posts = []
    for n, raw in enumerate(posts):
        key = raw["id"]
        if not isinstance(key, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", key) or key in seen:
            raise ValueError(f"Invalid or duplicate ID at position {n + 1}")
        seen.add(key)
        if raw["lang"] != "EN":
            raise ValueError(f"Expected an English caption for {key}")
        week, day = divmod(n, 5)
        when = date(2027, 1, 4) + timedelta(days=7 * week + day)
        if raw.get("date") and raw["date"][:10] != when.isoformat():
            raise ValueError(f"Date for {key} is different from the original editorial date {when}")
        due = slots[n]["due"]
        obj = {"id": key, "date": due.date().isoformat(), "time": due.strftime("%H:%M"),
               "section": str(raw.get("section") or "Kubernetes"), "kind": str(raw.get("kind") or "Video")}
        for field in ("caption", "alt", "title"):
            value = raw.get(field)
            if field == "title" and not value:
                value = raw["caption"].splitlines()[0]
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Missing {field} for {key}")
            obj[field] = value.strip()
        links = raw["sources"]
        if not isinstance(links, list) or not links:
            raise ValueError(f"Missing references for {key}")
        for url in links:
            parsed = urlsplit(url)
            if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
                    or any(ord(c) < 33 or c in '<>\\' for c in url)):
                raise ValueError(f"Invalid source URL for {key}")
        obj["sources"] = list(dict.fromkeys(links))
        clean_posts.append(obj)
    return clean_posts


def embedded(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return b64encode(path.read_bytes()).decode("ascii")


def build(posts, studio):
    encoded = json.dumps(clean(posts), ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    # Prevent any caption, including a literal HTML closing tag, from ending the JSON block.
    for ch in ("<", ">", "&", chr(8232), chr(8233)):
        encoded = encoded.replace(ch, "\\u%04x" % ord(ch))
    doc = TEMPLATE
    assets = {"@PORTRAIT@": "author.jpg", "@SANS@": "fonts/Inter_400Regular.ttf",
              "@DISPLAY@": "fonts/SpaceGrotesk_700Bold.ttf", "@MONO@": "fonts/DMMono_400Regular.ttf"}
    for token, name in assets.items():
        doc = doc.replace(token, embedded(studio / name))
    # Accompany embedded fonts with their local OFL license notices.
    licenses = []
    for name in ("inter", "space-grotesk", "dm-mono"):
        path = studio / "fonts" / (name + "-OFL.txt")
        if path.is_file():
            licenses.append(path.read_text(encoding="utf-8-sig"))
    doc = doc.replace("@LICENSES@", html.escape("\n".join(licenses)))
    return doc.replace("@DATA@", encoded)


TEMPLATE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="x-dns-prefetch-control" content="off">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; img-src data:; media-src file: 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>Kubernetes in Motion · 2027 · Mohamed Ali Ghouma</title>
<style>
@font-face{font-family:Display;src:url(data:font/ttf;base64,@DISPLAY@) format('truetype');font-style:normal;font-weight:700;font-display:swap}
@font-face{font-family:Inter;src:url(data:font/ttf;base64,@SANS@) format('truetype');font-style:normal;font-weight:400;font-display:swap}
@font-face{font-family:Mono;src:url(data:font/ttf;base64,@MONO@) format('truetype');font-style:normal;font-weight:400;font-display:swap}
:root{--ink:#10273a;--paper:#f8f8f4;--green:#00695d;--mint:#8defcb;--amber:#ffb970;--rule:#c8d9d5;--soft:#e3f5ef;--sub:#40586b;--display:Display,Arial,sans-serif;--mono:Mono,Consolas,monospace;--body:Inter,Arial,sans-serif;--side:clamp(18px,3.8vw,72px);color-scheme:light}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.53 var(--body);-webkit-font-smoothing:antialiased}
[hidden]{display:none!important}h1,h2,p,figure{margin:0}button,input,select{font:inherit;color:inherit}button,select,summary{cursor:pointer}button{background:none;border:0;padding:0;text-align:left}select,input{min-width:0}a{color:var(--green);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}button:disabled,select:disabled{opacity:.38;cursor:default}
button:focus-visible,select:focus-visible,input:focus-visible,video:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid #d87c22;outline-offset:3px}::selection{background:var(--mint);color:var(--ink)}
.shell{width:100%;max-width:1640px;padding-inline:var(--side);margin:auto}
header{background:var(--ink);color:#fff}.mast,.series,.author,.between,.pair,.source,.keyline,.navrow,.detailTop{display:flex;align-items:center}
.mast,.between,.detailTop{justify-content:space-between}.mast{gap:20px;min-height:96px;padding-block:16px}
.series{gap:18px}.mark{width:62px;height:53px;flex-shrink:0}.series h1{font:700 clamp(25px,2.4vw,36px)/1.07 var(--display);letter-spacing:-.05em}.series h1 span{color:var(--mint)}
.mini{font:12px/1.4 var(--mono);letter-spacing:.085em;text-transform:uppercase}.series .mini{color:#c6ddd9;margin-top:6px;letter-spacing:.075em;font-size:11px}
.author{gap:13px;font:700 17px/1.24 var(--display);letter-spacing:-.025em}.author img{width:49px;aspect-ratio:1;border:2px solid var(--mint);border-radius:50%;object-fit:cover}.author small{display:block;color:var(--mint);font:13px/1.6 var(--body);letter-spacing:0}
main{padding-block:36px 32px}.layout{display:grid;grid-template-columns:minmax(230px, .75fr) minmax(335px,1.22fr) minmax(330px,1.18fr);gap:clamp(20px,2.6vw,48px);align-items:start}
.layout>*{min-width:0}.index{padding-right:clamp(14px,1.9vw,29px);border-right:1px solid var(--rule)}
.index h2,.detailTop h2{font:700 23px/1.2 var(--display);letter-spacing:-.045em}.index .between{gap:.5em;flex-wrap:wrap}
.count{font:12px/1.4 var(--mono);color:var(--green)}
.searchbar{position:relative;margin:18px 0 16px}.searchbar svg{position:absolute;left:13px;top:13px;pointer-events:none;color:var(--sub)}
#search{display:block;width:100%;height:45px;padding:8px 10px 8px 39px;background:#fff;border:1px solid #b7c9c7;border-radius:8px;font-size:14px}
#search::placeholder{color:#57717b}#search:focus{border-color:var(--green)}
.navrow{justify-content:space-between;gap:6px}.navrow select,#pick{background-color:transparent;border:0;font:700 16px var(--display);letter-spacing:-.024em;text-align:center;min-height:40px;width:100%}.navrow select{flex:1}
.arrow{width:38px;height:38px;border:1px solid var(--rule);border-radius:50%;display:grid;place-items:center;flex:0 0 38px}.arrow:not(:disabled):hover{background:var(--mint);border-color:var(--mint)}.arrow svg{width:19px;height:19px}
#list{margin-top:13px;display:grid;gap:2px}
.episode{display:block;width:100%;padding:12px 12px 14px;border:1px solid transparent;border-top:1px solid var(--rule);position:relative}
.episode .date{display:block;color:var(--sub);font:11.5px var(--mono);letter-spacing:.065em;text-transform:uppercase;margin-bottom:6px}
.episode .rowtitle{display:block;font:700 16px/1.22 var(--display);letter-spacing:-.024em;overflow-wrap:anywhere}
.episode[aria-current=true]{background:var(--soft);border:1px solid #baded3;border-radius:8px}.episode[aria-current=true] .date{color:var(--green)}
.episode[aria-current=true]::after{content:'';position:absolute;top:13px;right:13px;background:var(--green);border-radius:50%;width:7px;height:7px}
.episode:not([aria-current=true]):hover{background:#edf1ed;border-radius:8px}
.mobilePick{display:none}.stage{width:100%;max-width:540px;justify-self:center}
.media{aspect-ratio:4/5;width:100%;background:var(--ink);position:relative;overflow:hidden;border-radius:11px;box-shadow:0 9px 24px #10273a10,0 1px 3px #10273a13}
video{display:block;width:100%;height:100%;object-fit:contain;background:var(--ink)}
.missing{position:absolute;inset:0;padding:8%;color:white;display:flex;flex-direction:column;justify-content:center;align-items:start;background:radial-gradient(#294459 1px, transparent 1px) 0 0/19px 19px,var(--ink)}
.missing .mini{color:var(--amber)}.missing h2{font:700 clamp(24px,2.4vw,35px)/1.12 var(--display);letter-spacing:-.045em;margin:19px 0;overflow-wrap:anywhere}.missing p{color:#dbe7e9;overflow-wrap:anywhere;font-size:14px}
.missing code{display:block;margin:10px 0;font:14px var(--mono);color:var(--mint);overflow-wrap:anywhere}.missing button{font:700 15px var(--display);padding:11px 16px;border:1px solid var(--mint);border-radius:7px;margin-top:16px;color:var(--mint)}
.missing button:hover{background:var(--green)}
.playnav{margin:17px 0 11px;gap:15px}.playnav .pair{gap:9px}
.track{background:var(--rule);height:3px;flex:1;border-radius:8px;overflow:hidden}.track span{display:block;background:var(--green);height:100%;width:0}
#position{color:var(--green);white-space:nowrap;letter-spacing:.025em}.captioninfo{display:flex;align-items:baseline;justify-content:space-between;gap:10px;border-top:1px solid var(--rule);padding-top:12px;font-size:13px}
details{flex:1;min-width:0}summary{color:var(--sub);list-style:none}summary::-webkit-details-marker{display:none}summary:before{content:'+';font:16px var(--mono);margin-right:7px;color:var(--green)}details[open] summary:before{content:'−'}details p{margin:9px 0;color:var(--sub);font-size:14px;overflow-wrap:anywhere}
#filelink{white-space:nowrap}
.keyline{gap:9px;color:var(--green);font:12px/1.65 var(--mono);text-transform:uppercase;letter-spacing:.085em;overflow-wrap:anywhere}
.keyline:before{content:'';width:24px;height:4px;flex:0 0 24px;border-radius:4px;background:var(--amber)}
#title{font:700 clamp(30px,2.55vw,43px)/1.08 var(--display);letter-spacing:-.052em;overflow-wrap:anywhere;margin:11px 0 13px;text-wrap:balance}
#when{display:block;color:var(--sub);font-size:14px;line-height:1.55}.detailTop{border-top:1px solid var(--rule);padding-top:20px;margin-top:21px;gap:12px}
.detailTop h2{font-size:19px}.copy{display:flex;align-items:center;justify-content:center;gap:9px;background:var(--green);color:white;padding:11px 15px;border-radius:7px;font:700 15px/1.35 var(--display);letter-spacing:-.015em;white-space:nowrap}.copy:hover{background:var(--ink)}.copy svg{width:17px;height:17px}.copy:active{transform:translateY(1px)}
#caption{white-space:pre-wrap;overflow-wrap:anywhere;font-size:clamp(15px,1.08vw,17px);line-height:1.57;margin-top:18px;user-select:text}
.refs{margin-top:22px;border-top:1px solid var(--rule);padding-top:15px}
.refs .mini{color:var(--sub);margin-bottom:7px}.source{font-size:14px;line-height:1.4;gap:10px;padding-block:4px;justify-content:space-between;overflow-wrap:anywhere}.source svg{flex:0 0 15px}
#empty{padding:40px 0}.emptyTitle{font:700 27px/1.15 var(--display);letter-spacing:-.035em;margin-bottom:10px}#clear{font-weight:bold;text-decoration:underline;text-underline-offset:4px;color:var(--green)}
#toast{position:fixed;left:50%;transform:translateX(-50%);bottom:20px;background:var(--ink);color:white;padding:13px 22px;z-index:10;max-width:calc(100% - 32px);width:max-content;border-radius:8px;font-size:14px}#toast:empty{display:none}
footer{padding-bottom:18px}.foot{border-top:1px solid var(--rule);padding-top:17px;gap:16px;font-size:12px;color:var(--sub)}.foot span{font:11px var(--mono);letter-spacing:.045em}
@media(min-width:1051px) and (max-height:850px){.mast{min-height:77px;padding-block:12px}main{padding-top:24px}.stage{max-width:clamp(330px,calc(80vh - 163px),490px)}.episode{padding-block:10px}#caption{font-size:15px}.detailTop{margin-top:16px;padding-top:16px}}
@media(max-width:1050px){
.layout{grid-template-columns:minmax(0,1.03fr) minmax(0,1fr);gap:28px}.index{grid-column:1/-1;border:0;padding:0;display:grid;grid-template-columns:1fr .95fr 1.15fr;align-items:center;gap:16px;border-bottom:1px solid var(--rule);padding-bottom:18px}.index>.between{display:none}
#list{display:none}.mobilePick{display:block;min-width:0}#pick{padding:0 8px;border:1px solid var(--rule);height:44px;background:white;text-align:left;text-overflow:ellipsis;border-radius:8px;font-size:15px}
.searchbar{margin:0}.mast{min-height:82px}.stage{max-width:480px}main{padding-top:22px}.layout.noMatch #empty{grid-column:1/-1}.navrow{gap:5px}.navrow select{font-size:15px}
}
@media(max-width:735px){
:root{--side:18px}.mast{min-height:76px;padding-block:15px;gap:10px}.mark{width:38px;height:38px}.series{gap:10px}.series h1{font-size:24px}.series .mini{font-size:10px;margin-top:4px;letter-spacing:.04em}
.author img{width:39px}.author>div,.foot span{display:none}
main{padding-block:16px 21px}.layout{display:flex;flex-direction:column;align-items:center;gap:22px}.index{width:100%;max-width:540px;grid-template-columns:minmax(0,1fr) minmax(170px,1fr);gap:11px 12px;padding-bottom:0;border-bottom:0}.mobilePick{grid-column:1/-1}
.navrow .arrow{width:32px;height:36px;flex-basis:32px;border-color:transparent}.navrow{gap:0}.navrow select{font-size:14px}.searchbar input#search{height:42px;font-size:16px;border-radius:7px}.searchbar svg{top:12px}
#pick{font-size:16px;height:42px;padding:0 10px}.stage,.detail{width:100%;max-width:540px}.media{border-radius:8px}
.playnav{margin:12px 0}.captioninfo{padding-top:10px}
#title{font-size:31px}.detailTop{margin-top:16px;padding-top:15px}.detailTop h2{font-size:18px}#caption{font-size:16px}
.foot{justify-content:center;text-align:center;font-size:12px}.missing h2{font-size:28px}.keyline{font-size:11px}
}
@media(max-width:400px){:root{--side:13px}.series h1{font-size:21px}.series .mini{font-size:9px}.author img{width:33px}.index{column-gap:4px;grid-template-columns:minmax(0,1fr) 155px}.navrow .arrow{width:28px;flex-basis:28px}.navrow select{font-size:13px}#search{padding-left:33px}.searchbar svg{left:9px}.copy{font-size:14px;padding:10px}.detailTop h2{font-size:17px}.missing p{font-size:13px}.missing h2{font-size:23px;margin:12px 0}}
</style>
</head>
<body>
<header>
 <div class="shell mast">
  <div class="series">
   <svg class="mark" viewBox="0 0 64 54" aria-hidden="true">
     <path stroke="#b8d3d8" stroke-width="1.5" d="M12 30 32 41 52 30M12 30 32 18 52 30" fill="none"/>
     <g stroke="#10273a" stroke-width="1.6" stroke-linejoin="round"><path fill="#8defcb" d="M2 25 12 19 22 25 22 37 12 43 2 37Z"/><path fill="#339e89" d="M12 31 22 25v12l-10 6Z"/><path fill="none" d="M2 25 12 31V43"/>
     <path fill="#ffce96" d="M22 10 32 4 42 10 42 22 32 28 22 22Z"/><path fill="#f0994c" d="M32 16 42 10v12l-10 6Z"/><path fill="none" d="M22 10 32 16V28"/>
     <path fill="#fff" d="M42 25 52 19 62 25 62 37 52 43 42 37Z"/><path fill="#88b8b2" d="M52 31 62 25v12l-10 6Z"/><path fill="none" d="M42 25 52 31V43"/></g>
   </svg>
   <div><h1>Kubernetes <span>in Motion</span></h1><p class="mini">2027 collection &nbsp;·&nbsp; 260 episodes</p></div>
  </div>
  <div class="author"><img src="data:image/jpeg;base64,@PORTRAIT@" alt="Mohamed Ali Ghouma"><div>Mohamed Ali Ghouma<small>DevOps Engineer</small></div></div>
 </div>
</header>
<main class="shell">
<noscript>Open this local file in a browser with JavaScript enabled to browse the episodes.</noscript>
<div class="layout" id="layout">
 <aside class="index" aria-label="Episode selection">
  <div class="between"><h2>Episodes</h2><span class="count" id="count" aria-live="polite"></span></div>
  <div class="searchbar">
   <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/></svg>
   <input type="search" id="search" placeholder="Search" aria-label="Search all episodes" autocomplete="off" spellcheck="false">
  </div>
  <div class="navrow">
   <button id="weekPrev" class="arrow" aria-label="Previous matching week" title="Previous matching week"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 6-6 6 6 6"/></svg></button>
   <select id="week" aria-label="Select a week"></select>
   <button id="weekNext" class="arrow" aria-label="Next matching week" title="Next matching week"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 6 6 6-6 6"/></svg></button>
  </div>
  <div id="list"></div>
  <div class="mobilePick"><select id="pick" aria-label="Select an episode in this week"></select></div>
 </aside>
 <div id="empty" hidden><h2 class="emptyTitle">No matching episodes</h2><p>Try a shorter query or <button id="clear">clear the search</button>.</p></div>
 <figure class="stage" id="stage">
  <div class="media">
   <video id="player" controls muted loop playsinline preload="metadata" aria-describedby="description"></video>
   <div id="missing" class="missing" hidden>
    <div class="mini">Video unavailable</div><h2 id="missingTitle"></h2>
    <p>Check that this MP4 is extracted into the local motion folder.</p><code id="fileName"></code>
    <button id="reload">Retry video</button>
   </div>
  </div>
  <figcaption>
   <div class="between playnav">
    <span class="mini" id="position"></span><div class="track" aria-hidden="true"><span id="bar"></span></div>
    <div class="pair">
     <button id="prev" class="arrow" aria-label="Previous episode" title="Previous episode (left arrow)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12H4m7-7-7 7 7 7"/></svg></button>
     <button id="next" class="arrow" aria-label="Next episode" title="Next episode (right arrow)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16m-7-7 7 7-7 7"/></svg></button>
    </div>
   </div>
   <div class="captioninfo">
    <details><summary>Video description</summary><p id="description"></p></details>
    <a id="filelink" target="_blank" rel="noopener noreferrer">Open MP4 ↗</a>
   </div>
  </figcaption>
 </figure>
 <article class="detail" id="detail">
  <div id="section" class="keyline"></div>
  <h2 id="title" aria-live="polite"></h2>
  <time id="when"></time>
  <div class="detailTop">
   <h2>LinkedIn caption</h2>
   <button class="copy" id="copy"><svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></svg><span>Copy caption</span></button>
  </div>
  <div id="caption" dir="ltr"></div>
  <div class="refs"><p id="sourceTitle" class="mini">Official documentation</p><div id="sources"></div></div>
 </article>
</div>
</main>
<footer class="shell"><div class="between foot"><p>Local preview · Paris time · <a href="GROWTH.html">50K growth plan</a> · <a href="state/calendar.csv">Calendar CSV</a></p><span>← &nbsp; → &nbsp; Browse episodes</span></div></footer>
<div id="toast" role="status" aria-live="polite"></div>
<script id="data" type="application/json">@DATA@</script>
<script>
'use strict';
const byId=id=>document.getElementById(id);
const data=JSON.parse(byId('data').textContent);
const pad=(n,k=2)=>String(n).padStart(k,'0');
const player=byId('player');
const reducedMotion=window.matchMedia('(prefers-reduced-motion: reduce)');
const fmt=(iso,options)=>new Date(iso+'T12:00:00Z').toLocaleDateString('en-US',{timeZone:'UTC',...options});
const dayLabel=iso=>fmt(iso,{weekday:'short',month:'short',day:'numeric'});
const longLabel=iso=>fmt(iso,{weekday:'long',month:'long',day:'numeric',year:'numeric'});
const texts=data.map((p,i)=>[p.id,p.title,p.caption,p.section,p.kind,p.date,p.alt,dayLabel(p.date),longLabel(p.date),...p.sources,pad(i+1,3)].join(' ').toLowerCase());
const order=data.map((p,i)=>i);
const weeks=Array.from({length:52},(_,n)=>n);
const weekOf=i=>Math.floor(i/5);

let current=Math.max(0,data.findIndex(p=>p.id===location.hash.slice(1))),filtered=order,supported=weeks,loaded=-1;
let noticeTimer;
function notify(msg){
 clearTimeout(noticeTimer);
 byId('toast').textContent=msg;
 noticeTimer=setTimeout(()=>byId('toast').textContent='',2900);
}
function options(){
 byId('week').replaceChildren(...weeks.map(w=>{
  const label='Week '+pad(w+1);
  const opt=new Option(label,String(w));
  opt.disabled=!supported.includes(w);
  opt.title=dayLabel(data[w*5].date)+' – '+dayLabel(data[w*5+4].date);
  return opt;
 }));
 byId('week').disabled=!filtered.length;
}
function showWeek(){
 const week=weekOf(current),visible=filtered.filter(i=>weekOf(i)===week);
 byId('week').value=String(week);
 byId('weekPrev').disabled=supported.indexOf(week)<=0;
 byId('weekNext').disabled=supported.indexOf(week)>=supported.length-1;
 byId('list').replaceChildren(...visible.map(i=>{
  const p=data[i],btn=document.createElement('button'),date=document.createElement('span'),txt=document.createElement('span');
  btn.className='episode';
  date.className='date';date.textContent=dayLabel(p.date)+'  /  '+p.time;
  txt.className='rowtitle';txt.textContent=p.title;
  btn.append(date,txt);
  btn.setAttribute('aria-current',String(i===current));
  btn.addEventListener('click',()=>select(i));
  return btn;
 }));
 byId('pick').replaceChildren(...visible.map(i=>new Option(dayLabel(data[i].date)+' · '+data[i].title,String(i))));
 byId('pick').value=String(current);
}
function showVideo(i){
 const p=data[i],file='./motion/'+p.id+'.mp4';
 loaded=i;
 byId('filelink').href=file;
 byId('fileName').textContent=file;
 byId('missingTitle').textContent=p.title;
 byId('missing').hidden=true;
 byId('filelink').hidden=false;
 player.setAttribute('aria-label',p.title);
 player.pause();
 player.muted=true;
 player.src=file;
 player.load();
 if(!reducedMotion.matches)player.play().catch(()=>{});
}
player.addEventListener('error',()=>{
 if(!player.error||loaded<0)return;
 byId('missing').hidden=false;
 byId('filelink').hidden=true;
});
function sourceLink(link){
 const dest=new URL(link),a=document.createElement('a');
 if(dest.protocol!=='https:')throw Error('Rejected source');
 a.href=link;
 a.className='source';
 a.rel='noopener noreferrer';
 a.target='_blank';
 const item=dest.pathname.split('/').filter(Boolean).pop()||dest.hostname;
 const label=document.createElement('span');
 label.textContent=item.replace(/\.html?$/i,'').replace(/[-_]+/g,' ')+' · '+dest.hostname;
 const icon=document.createElement('span');icon.textContent='↗';icon.setAttribute('aria-hidden','true');
 a.append(label,icon);
 a.title=link;
 return a;
}
function select(i){
 if(!filtered.includes(i))return;
 current=i;
 const p=data[i];
 showWeek();
 byId('prev').disabled=i===filtered[0];
 byId('next').disabled=i===filtered[filtered.length-1];
 byId('position').textContent='Episode '+pad(i+1,3)+' / 260';
 byId('bar').style.width=((i+1)/260*100)+'%';
 byId('title').textContent=p.title;
 byId('section').textContent=p.section;
 byId('when').textContent=longLabel(p.date)+' · '+p.time+' Paris';
 byId('when').dateTime=p.date+'T'+p.time;
 byId('description').textContent=p.alt;
 byId('caption').textContent=p.caption;
 byId('sources').replaceChildren(...p.sources.map(sourceLink));
 if(loaded!==i)showVideo(i);
 try{history.replaceState(null,'','#'+p.id)}catch(_){}
}
function search(){
 const words=byId('search').value.toLowerCase().trim().split(/\s+/).filter(Boolean);
 filtered=order.filter(i=>words.every(w=>texts[i].includes(w)));
 supported=Array.from(new Set(filtered.map(weekOf)));
 const none=filtered.length===0;
 byId('count').textContent=words.length?filtered.length+' found':'52 weeks';
 byId('stage').hidden=byId('detail').hidden=none;
 byId('empty').hidden=!none;
 byId('layout').classList.toggle('noMatch',none);
 byId('pick').disabled=none;
 options();
 if(none){
  byId('weekPrev').disabled=byId('weekNext').disabled=true;
  byId('list').replaceChildren();
  byId('pick').replaceChildren(new Option('No episodes',''));
  loaded=-1;
  player.pause();
  return;
 }
 select(filtered.includes(current)?current:filtered[0]);
}
function step(n){
 const i=filtered.indexOf(current);
 if(i>=0&&filtered[i+n]!==undefined)select(filtered[i+n]);
}
function weekJump(w){
 const i=filtered.find(i=>weekOf(i)===w);
 if(i!==undefined)select(i);
}
byId('search').addEventListener('input',search);
byId('clear').addEventListener('click',()=>{byId('search').value='';search();byId('search').focus()});
byId('week').addEventListener('change',e=>weekJump(Number(e.target.value)));
byId('pick').addEventListener('change',e=>select(Number(e.target.value)));
byId('weekPrev').addEventListener('click',()=>weekJump(supported[supported.indexOf(weekOf(current))-1]));
byId('weekNext').addEventListener('click',()=>weekJump(supported[supported.indexOf(weekOf(current))+1]));
byId('prev').addEventListener('click',()=>step(-1));
byId('next').addEventListener('click',()=>step(1));
byId('reload').addEventListener('click',()=>showVideo(current));
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||e.target.matches('input, select, video, textarea, [contenteditable]'))return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1)}
});
byId('copy').addEventListener('click',async()=>{
 const node=byId('caption'),text=node.textContent;
 try{
  await navigator.clipboard.writeText(text);
  notify('Caption copied.');
  return;
 }catch(_){}
 if(node.textContent!==text){notify('Select the episode and copy again.');return}
 const range=document.createRange(),selection=window.getSelection();
 range.selectNodeContents(node);
 selection.removeAllRanges();
 selection.addRange(range);
 try{
  if(document.execCommand('copy')){selection.removeAllRanges();notify('Caption copied.');return}
 }catch(_){}
 notify('Caption selected. Press Ctrl+C or choose Copy.');
});
search();
</script>
<template id="font-licenses"><pre>@LICENSES@</pre></template>
</body>
</html>'''


def main():
    posts = json.loads(INVENTORY.read_text(encoding="utf-8-sig"))
    studio = KIT / "studio"
    if not (studio / "author.jpg").is_file():
        studio = BASE / "studio"
    output = KIT / "START-HERE.html"
    output.write_text(build(posts, studio), encoding="utf-8")
    print(f"Generated offline gallery with {len(posts)} episodes at {output}")


if __name__ == "__main__":
    main()
