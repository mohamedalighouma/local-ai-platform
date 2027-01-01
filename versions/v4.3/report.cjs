'use strict';
// Run next to a finished collection.cjs report. Read metadata only.
// This view never launches production or accesses any service.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const file = (...names) => path.join(__dirname, ...names);
const load = (...names) => JSON.parse(fs.readFileSync(file(...names), 'utf8'));
const sum = (list, fn = x => x) => list.reduce((v, x) => v + fn(x), 0);
const duration = s => {
  const x = Math.round(s), m = Math.floor(x/60);
  return [m >= 60 ? Math.floor(m/60) : null, m%60, x%60]
    .filter(n => n !== null).map(n => String(n).padStart(2, '0')).join(':');
};
const num = (v, p = 0) => v.toLocaleString('en-US', {minimumFractionDigits:p, maximumFractionDigits:p});
const fmtSize = n => n >= 1e9 ? num(n/1e9,2)+' GB' : num(n/1e6,1)+' MB';
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const median = data => {
  const a = [...data].sort((a,b) => a-b), n = a.length;
  return (a[Math.floor(n/2)] + a[Math.floor((n-1)/2)]) / 2;
};
const absDate = new Intl.DateTimeFormat('en-GB', {
  timeZone:'Europe/Paris', year:'numeric', month:'short', day:'numeric', hour:'2-digit',
  minute:'2-digit', second:'2-digit', hourCycle:'h23'
});
const at = utc => absDate.format(new Date(utc));
const valid = n => Number.isFinite(n) && n >= 0;
const labels = ['Animation', 'EN + FR speech', 'Audio alignment', 'Master & decode', 'Final checks', 'Preflight', 'Other host time'];
const data = load('Production.json'), logs = fs.readdirSync(file('logs'));
assert(data.films >= 1 && data.films <= 10 && data.entries.length === data.films);
const ids = new Set(), hashes = new Set();
const films = data.entries.map(r => {
  const id = r.id;
  assert(/^(0[1-9]|10)$/.test(id) && !ids.has(id), 'Duplicate or unknown ID');
  assert(/^[a-f0-9]{64}$/.test(r.sha256) && !hashes.has(r.sha256), 'Duplicate or invalid video hash');
  ids.add(id); hashes.add(r.sha256);
  const bench = load('exports', id, 'benchmark.json'), qa = load('exports', id, 'qa.json');
  assert.equal(bench.slot, r.slot); assert.equal(bench.name, r.name);
  assert.equal(bench.duration_s, 1800); assert.equal(bench.fps, 12);
  assert.equal(bench.bytes.master, r.size); assert.equal(r.frames,21600);
  assert.equal(bench.scenes.length,80); assert.equal(qa.motion_sample_delta.length,80);
  assert.equal(r.chapters.length,10);
  assert.deepEqual(bench.stages_s,r.stages);
  assert.deepEqual(qa.captions,r.reading);
  assert.deepEqual(qa.audio,r.narration);
  for (const key of ['decode','captions','evidence','signal','motion_samples','hashes'])
    assert.equal(bench.checks[key],true,'Unconfirmed check '+key+' for '+id);
  for (const l of ['en','fr']) {
    assert.equal(qa.captions[l].cues,r.captions[l]);
    assert(qa.audio[l].sentences>0 && valid(qa.captions[l].over_20_cps));
  }
  const receipts = logs.filter(f => f.startsWith(id+'-') && f.endsWith('.json'))
    .map(f => load('logs',f)).filter(x => ['build','recover','finish'].includes(x.action));
  const ok = receipts.find(x => x.exit===0 && x.id===id && x.movie===r.sha256 &&
    x.started===r.start && x.finished===r.finish && x.host_seconds===r.seconds);
  assert(ok && valid(r.seconds) && r.seconds>0, 'No matching completion record for '+id);
  const failed = receipts.filter(x => x.exit!==0 && x.started<ok.started);
  assert(failed.every(x => valid(x.host_seconds) && x.id===id));
  const failedSeconds = sum(failed, x=>x.host_seconds);
  const total = r.seconds + failedSeconds;
  const s = bench.stages_s;
  const stages = [s.render+s.recovery_trial,s.speech,s.align,s.master,s.verification,s.preflight];
  assert(stages.every(valid) && valid(s.recovery_trial));
  assert(total >= sum(stages)-0.02, 'Incomplete attempt history for '+id);
  stages.push(Math.max(0, total-sum(stages)));
  return {...r, total, parts:stages, before:failed.length, failedSeconds, workspace:bench.bytes.workspace,
    earliest:Math.min(...[ok,...failed].map(t=>Date.parse(t.started)))};
});
const n = films.length, total = fn => sum(films,fn);
assert(Math.abs(total(r => r.seconds)-data.seconds)<.01);
assert.equal(total(r=>r.size),data.bytes); assert.equal(n/2,data.media_hours);
const slow = films.reduce((a,b) => a.total>=b.total ? a : b);
const fastest = Math.min(...films.map(r=>r.total));
const active = total(r=>r.total), mean=active/n, mid=median(films.map(r=>r.total));
const maxSize = Math.max(...films.map(r=>r.size));
const begin = Math.min(...films.map(r=>r.earliest));
const finish = Math.max(...films.map(r=>Date.parse(r.finish)));
const elapsed = (finish-begin)/1e3, entries=1460;
const langTotal = f => ['en','fr'].map(l=>num(total(r=>f(r,l))));
const [cuesEN,cuesFR] = langTotal((r,l)=>r.captions[l]);
const [sentEN,sentFR] = langTotal((r,l)=>r.narration[l].sentences);
const above = total(r=>r.reading.en.over_20_cps+r.reading.fr.over_20_cps);
const stageTime = labels.map((_,j)=>total(r=>r.parts[j]));
const rangeTop = Math.ceil(slow.total/60)*60;
const trial = films.find(r=>r.stages.recovery_trial>0);
const failureCount = total(r=>r.before);
const stageList = labels.map((label,j)=>`<li>
  <span><i class="c${j}"></i>${label}</span>
  <b>${duration(stageTime[j])}</b><span>${num(100*stageTime[j]/active,1)}%</span>
  <div class="track" aria-hidden="true"><i class="c${j}" style="width:${100*stageTime[j]/active}%"></i></div></li>`).join('');
const plot = films.map(r => `<details class="film">
 <summary>
  <b class="id">${r.id}</b><span class="title">${esc(r.name)}</span>
  <span class="bar" aria-hidden="true">${r.parts.map((v,j)=>`<i class="c${j}" style="width:${v/rangeTop*100}%"></i>`).join('')}</span>
  <b class="value">${duration(r.total)}</b><span class="symbol" aria-hidden="true"></span>
 </summary>
 <div class="facts">
 <div><p><strong>${num(r.total,3)} s</strong> on Windows · ${fmtSize(r.size)} MP4</p>
  <p>${at(r.earliest)} – ${at(r.finish)} Paris</p>
  <p>${num(r.captions.en)} English and ${num(r.captions.fr)} French captions · ${num(r.workspace/1e6,1)} MB working files at export</p>
  ${r.stages.recovery_trial ? `<p>Animation includes ${num(r.stages.recovery_trial,3)} s for the deliberate interruption. The renderer reused chapter ${r.reused.join(', ')}.</p>`:''}
  ${r.before ? `<p>Includes ${r.before} earlier failed attempt${r.before>1?'s':''} totalling ${num(r.failedSeconds,3)} s. The successful launch took ${num(r.seconds,3)} s.</p>` : ''}
  <p><a href="exports/${r.id}/benchmark.json">Timing record</a> · <a href="exports/${r.id}/qa.json">QA record</a></p>
  <p class="hash">SHA-256 <code>${r.sha256}</code></p>
 </div>
 <dl>${labels.map((v,i)=>`<div><dt><i class="c${i}"></i>${v}</dt><dd>${num(r.parts[i],3)} s</dd></div>`).join('')}</dl>
 </div></details>`).join('');
const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Motion Studio 4.3 · Generation times · Mohamed Ali Ghouma</title>
<style>
*{box-sizing:border-box}html{background:#0d1523;color:#f5f8ff;font:16px/1.48 system-ui,sans-serif;font-variant-numeric:tabular-nums}
body{max-width:1370px;margin:auto;padding:20px clamp(14px,4vw,54px) 40px}
a{color:#92dcff;text-underline-offset:.2em}a:focus-visible,summary:focus-visible{outline:3px solid #ffc775;outline-offset:3px;border-radius:4px}
p{color:#c2d0e5;margin:6px 0 12px}strong,dt{color:#f5f9ff}
header,footer,.line,nav{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{border-bottom:1px solid #34445a;padding-bottom:18px}header b{font-size:18px;letter-spacing:-.03em}
header b span{color:#7eead9}nav{gap:20px;font-size:14px}nav a:last-child{padding:9px 16px;border-radius:30px;font-weight:700;color:#0c1a28;background:#7debd6;text-decoration:none}
.tag,.id,.mono,.side li b,dd{font:600 13px/1.4 ui-monospace,Consolas,monospace}
.tag,.id{color:#84eed9;letter-spacing:.08em;text-transform:uppercase}
h1,h2,h3{letter-spacing:-.04em;line-height:1.13;margin:0;text-wrap:balance}
h1{font-size:clamp(34px,4.25vw,59px);margin:7px 0 10px}h2{font-size:24px}h3{font-size:20px}
.hero{margin:30px 0 22px}.hero p{font-size:17px}
.metrics,.summary,.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.metric,section{border:1px solid #2a405a;border-radius:18px;background:#142236;padding:clamp(14px,1.7vw,23px)}
.metric{display:flex;flex-direction:column;justify-content:space-between}
.metric:first-child{border-color:#396962;background:#15373c}
.metric b,.stats b{font-size:clamp(24px,2.4vw,34px);line-height:1.24;letter-spacing:-.04em;margin:4px 0;display:block}
.metric:first-child b,.stats b,.value{color:#8bf2da}
small,.line span,.metric span,.stats span{color:#c2d0e5;font-size:14px}
.metric span,.stats span{font-weight:600}
.grid{display:grid;grid-template-columns:minmax(0,2.25fr) minmax(295px,1fr);gap:14px;margin:14px 0}
.grid p,section p,footer{font-size:14px}
.line{gap:7px}.line span{font-family:ui-monospace,Consolas,monospace;font-size:12px}
.film{border-top:1px solid #34445a}
summary{display:grid;grid-template-columns:26px minmax(136px,1fr) minmax(98px,1.2fr) 55px 11px;gap:9px;align-items:center;padding:11px 0;cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
summary:hover,.film[open] summary{color:#86efd8}
.symbol::before{content:'+'}.film[open] .symbol::before{content:'−'}.symbol{font-weight:bold;font-size:17px;color:#b1c2d6}
.title{font-size:14px;line-height:1.26;font-weight:600}.value{font-size:15px;text-align:right}
.bar,.track{display:flex;white-space:nowrap;overflow:hidden;height:13px;border-radius:4px;background:#263a54}
.bar i,.track i{display:block;height:100%}
.c0{background:#74e3ca}.c1{background:#859dfa}.c2{background:#f9c372}.c3{background:#e793c4}.c4{background:#85cdfd}.c5{background:#d7e99d}.c6{background:#93a5b7}
.facts{background:#0f1b2c;padding:14px 16px;border-radius:13px;margin:0 0 12px;display:grid;gap:20px;grid-template-columns:minmax(0,1.4fr) minmax(200px,1fr)}
.facts p{margin:0 0 6px;font-size:13px}.hash{overflow-wrap:anywhere}code{font-size:11px}
dl,dd,ul{margin:0;padding:0}
dl div{display:flex;align-items:baseline;justify-content:space-between;gap:4px;padding:2px 0;font-size:13px}
dt i,.side span i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:8px}
.side ul{list-style:none;margin:17px 0 18px}.side li{display:grid;grid-template-columns:minmax(0,1fr) auto 47px;gap:6px;font-size:13px;align-items:center;margin-bottom:12px}
.side li span:nth-child(3){text-align:right;color:#c2d0e5}.side li b{font-size:13px}.track{height:4px;grid-column:1/-1}
.note{border-top:1px solid #34445a;padding-top:12px;margin:8px 0 0}
.stats{grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin:18px 0;border-top:1px solid #34445a;padding-top:16px}
.stats b{font-size:29px}section :last-child{margin-bottom:0}
.summary{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:14px}
footer{padding-top:18px;color:#b4c6de}
@media(max-width:980px){.grid{grid-template-columns:1fr}.side ul{display:grid;grid-template-columns:1fr 1fr;gap:4px 22px}}
@media(max-width:730px){.metrics{grid-template-columns:1fr 1fr}.summary,.facts,.stats,.side ul{grid-template-columns:1fr}.stats{gap:12px}.stats b{font-size:25px}summary{grid-template-columns:23px 1fr 48px 11px;gap:7px}.bar{grid-area:2/2/3/4;height:8px}.hero{margin:21px 0 14px}.metric{padding:12px}.metric b{font-size:24px}.metric span,small{font-size:13px}header b{font-size:16px}.metric b{overflow-wrap:anywhere}}
@media print{html{print-color-adjust:exact;-webkit-print-color-adjust:exact}body{padding:0}.grid{grid-template-columns:1fr}section,.film{break-inside:avoid}nav{display:none}}
</style></head>
<body><header><b>Mohamed Ali Ghouma <span> | </span> DevOps Engineer</b>
<nav aria-label="Collection"><a href="Generation-times.csv">Timing CSV</a><a href="Watch.html">Open player →</a></nav></header>
<main><div class="hero"><span class="tag">Motion Studio 4.3 &nbsp; / &nbsp; Windows benchmark</span>
<h1>How long did each film take?</h1>
<p>One worker built ${n} bilingual ${n===1?'tutorial':'tutorials'} in sequence. Each 30-minute film has English and French narration and captions.</p></div>
<div class="metrics">
 <div class="metric"><span>Windows run time</span><b>${duration(active)}</b><small>${num(active,3)} seconds</small></div>
 <div class="metric"><span>Median per film</span><b>${duration(mid)}</b><small>Mean · ${duration(mean)}</small></div>
 <div class="metric"><span>Finished video</span><b>${num(data.media_hours,data.media_hours%1?1:0)} h</b><small>${num(data.media_hours*3600/active,2)}× playback speed</small></div>
 <div class="metric"><span>Bilingual MP4s</span><b>${fmtSize(data.bytes)}</b><small>${fmtSize(data.bytes/n)} on average</small></div>
</div>
<div class="grid">
 <section><div class="line"><h2>Episode times</h2><span>0 – ${duration(rangeTop)} · min:sec</span></div>
 <p>Expand a row to see exact seconds, both caption counts and the file hash.</p>${plot}
 <p class="note"><strong>Slowest</strong> &nbsp;${slow.id} · ${esc(slow.name)} · ${duration(slow.total)}${n>1?` &nbsp; / &nbsp; <strong>Fastest</strong> &nbsp;${duration(fastest)}`:''}</p></section>
 <section class="side"><h2>Where time went</h2><p>Total Windows time by stage. Clocks show minutes and seconds, with hours for longer steps.</p>
 <ul>${stageList}</ul>
 <p class="note">${trial ? `<strong>Recovery test · ${trial.id}</strong> &nbsp;The renderer saved a chapter, stopped and reused it after restart. The first chapter took ${num(trial.stages.recovery_trial,2)} seconds, included in animation time.`:'Animation includes drawing and encoding each chapter.'}</p>
 <p>Preflight runs the lesson test and checks layouts. Other host time covers startup, file checks, copying and any time outside the measured stages.</p></section>
</div>
<section><span class="tag">Planning scenario</span><h2>What would 730 hours require?</h2>
<p>1,460 half-hour films, with two languages per MP4, on the same PC and settings. The sample covers ${n} ${n===1?'film':'films'}.</p>
<div class="stats">
 <div><span>At the median pace</span><b>${num(mid*entries/3600,1)} hours</b><small>${num(Math.ceil(mid*entries/(3600*8)))} days at 8 machine hours a day</small></div>
 <div><span>At the slowest observed pace</span><b>${num(slow.total*entries/3600,1)} hours</b><small>${num(Math.ceil(slow.total*entries/(3600*8)))} days at 8 machine hours a day</small></div>
 <div><span>MP4 storage at the mean size</span><b>${num(data.bytes/n*entries/1e9,1)} GB</b><small>${num(maxSize*entries/1e9,1)} GB if each matched the largest file</small></div>
</div>
<p class="note">These estimates assume ready scripts, similar scenes and a single worker. New workloads can take longer. Working files, backups and free-space reserves need separate capacity. The largest working folder measured at export was ${fmtSize(Math.max(...films.map(r=>r.workspace)))}. Peak usage may be higher.</p>
</section>
<div class="summary">
 <section><h3>What passed</h3>
 <p>Each film passed a full decode check at 1080p and 12 fps. Across ${num(n*80)} scenes, the checker sampled two frames per scene and tested the audio signal in ${sentEN} English and ${sentFR} French sentence windows.</p>
 <p>The subtitle tracks matched the scripts and contained ${cuesEN} English and ${cuesFR} French cues. ${above?num(above)+' cues exceeded 20 characters per second.':'No cues exceeded 20 characters per second.'} Review pronunciation and teaching quality before publishing.</p></section>
 <section><h3>How the clock works</h3>
 <p>From ${at(begin)} to ${at(finish)} Paris, ${duration(elapsed)} elapsed including gaps. Run time counts Windows Docker launches through exit. ${failureCount?`Includes ${failureCount} earlier failed launch${failureCount>1?'es':''} totalling ${num(total(r=>r.failedSeconds),3)} s. Successful launches totalled ${num(data.seconds,3)} s.`:'No earlier failed production launches appear in these receipts.'}</p>
 <p>Research, scripting, translation, editing, listening, corrections and delivery are outside the timer. These results measure machine performance. Views and revenue remain unmeasured.</p></section>
</div></main>
<footer><span>Motion Studio 4.3 · ${at(finish)} Paris</span><a href="Production.json">Production records</a></footer>
</body></html>\n`;
const out = file('Benchmarks.html');
if (fs.existsSync(out)) assert.equal(fs.readFileSync(out,'utf8')===html,true,'Keep earlier report '+out);
else fs.writeFileSync(out,html,{flag:'wx'});
console.log(JSON.stringify({films:n, active_s:+active.toFixed(3), elapsed_s:+elapsed.toFixed(3),
  median_s:+mid.toFixed(3), slowest_id:slow.id, slowest_s:slow.total, mean_s:+mean.toFixed(3),
  projection_hours_median:+(mid*entries/3600).toFixed(2), projection_hours_slowest:+(slow.total*entries/3600).toFixed(2),
  media_bytes:data.bytes, over_20_cps:above, failures:failureCount}));
