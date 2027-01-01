'use strict';
const fs=require('node:fs'),path=require('node:path');
const episodes=require('./season.json');
const escape=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function page(state){
 const root=__dirname,ids=Object.keys(episodes).sort();
 const finished=state.completed||[];
 const rail=ids.map(id=>{
 const m=episodes[id],d='Module-'+id;
 const done=finished.includes(id)&&fs.existsSync(path.join(root,d,'QA-PASS.json'));
 const active=!done&&state.id===id;
 const result=done?JSON.parse(fs.readFileSync(path.join(root,d,'QA-PASS.json'),'utf8')):null;
 const view=done?'<nav><a href="'+d+'/player.html">Play with quizzes</a><a href="'+d+'/'+d+'.mp4">MP4</a><a href="'+d+'/'+d+'.en.srt">English SRT</a><a href="'+d+'/Review.jpg">Scenes</a><a href="'+d+'/QA-PASS.json">Report</a></nav>':'';
 return '<article class="'+(done?'done':active?'active':'')+'"><div class="num">'+id+'</div><div class="body"><small>'+escape(m.subject)+'</small><h2>'+escape(m.episode)+'</h2><p>'+escape(m.mission)+'</p>'+view+'</div><b>'+(done?'Verified · 30:00<br>'+result.captions+' captions':active?escape(state.stage):'Queued')+'</b></article>'
 }).join('');
 const pct=(100*finished.length/ids.length).toFixed(2);
 let text='<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+(!['complete','halted'].includes(state.stage)?'<meta http-equiv="refresh" content="30">':'')+'<title>Cluster City · Season 01</title>'+ `
 <style>*{box-sizing:border-box}body{margin:0;color:#e6f4ff;background:#061523;font:16px/1.43 "Segoe UI",sans-serif}main{max-width:980px;width:92%;margin:48px auto}h1{font-size:clamp(29px,4vw,47px);letter-spacing:-.04em;margin:8px 0}h2{font-size:21px;margin:3px 0}p{margin:6px 0;color:#b1c7d7}small{color:#5ce8d2;font-weight:650;font-size:13px}header{margin-bottom:26px}header small{font-size:13px;letter-spacing:2px;color:#ffd17d}article{display:flex;gap:24px;padding:24px 12px;border-top:1px solid #264155;align-items:flex-start}article.active{background:#113147;border-radius:12px;border:1px solid #417692}b{color:#8ba8ba;font-size:14px;min-width:110px;text-align:right}.done b{color:#58edcb}.active b{color:#ffd17d}.body{flex:1}.num{font-size:26px;line-height:1;font-weight:750;color:#92baca}nav{display:flex;gap:14px;flex-wrap:wrap;margin-top:12px}a{color:#65dfef;font-size:14px;text-decoration:none;font-weight:bold}a:first-child{color:#ffd17d}a:hover{text-decoration:underline}section{margin:24px 0;padding:19px 24px;background:#10293d;border-radius:12px}section strong{font-size:21px}.bar{height:8px;border-radius:5px;background:#254159;margin:15px 0;overflow:hidden}.bar div{height:100%;background:#63ecd4}footer{margin-top:24px;color:#95adc1}@media(max-width:610px){article{gap:12px;flex-wrap:wrap}article b{width:100%;text-align:left;padding-left:44px}.num{font-size:21px}.body{min-width:70%}main{margin:23px auto}p{font-size:14px}}</style>
 <main><header><small>CLUSTER CITY &nbsp; / &nbsp; SEASON 01</small><h1>The Kubernetes Adventures</h1><p>Journey into the AI Cluster &nbsp; · &nbsp; Created by Mohamed Ali Ghouma</p></header>
 <section><strong>${finished.length} of 14 new episodes verified</strong><div class="bar"><div style="width:${pct}%"></div></div><p>${escape(state.message||('Module '+state.id+' · '+state.stage))}</p><small>${escape(state.when||'')}</small></section>
 <p>Module 03 already lives in Learning-Specials. <a href="../Learning-Specials/player.html">Open its player</a></p>
 ${rail}<footer>Each episode includes the 25-second opening, eight decisions and an extra practice case. The quiz player lets you pause to think. The video always runs for 30 minutes.</footer></main></html>`;
 fs.writeFileSync(path.join(root,'Watch.html.part'),text);
 fs.renameSync(path.join(root,'Watch.html.part'),path.join(root,'Watch.html'));
}
module.exports=page;
