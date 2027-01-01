'use strict';
// Recover dashboard from completed media receipts, independent of the Docker client lifetime.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process'),assert=require('node:assert/strict');
process.chdir(__dirname);
const pause=n=>new Promise(r=>setTimeout(r,n));
const checked={};const stage='work/render-013';
function check(p,lang){
 if(checked[lang])return true;
 if(!fs.existsSync(p+'.json')||!fs.existsSync(p+'.mp4'))return false;
 const r=JSON.parse(fs.readFileSync(p+'.json','utf8'));assert(r.full_decode==='pass'&&r.language===lang&&r.frames===43200&&r.chapters===15&&r.seconds===1800);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(p+'.mp4')).digest('hex'),r.sha256);
 checked[lang]=true;return true;
}
async function run(){
 const dirs=fs.readdirSync(stage);assert.equal(dirs.length,1);
 for(let i=0;i<100;i++){
  const o={phase:'render',chapters:{},done:{},at:new Date().toISOString()};
  for(const lang of ['en','fr']){
   const dir=path.join(stage,dirs[0],lang);
   o.chapters[lang]=fs.existsSync(dir)?fs.readdirSync(dir).filter(x=>/^\d\d\.json$/.test(x)).length:0;
   o.done[lang]=check('exports/013/13-Master-'+lang.toUpperCase(),lang)
  }
  if(o.done.en&&o.done.fr)o.phase='verified';
  else if(i%4===0&&!cp.execFileSync('docker',['ps','--format','{{.Names}}'],{encoding:'utf8'}).split(/\s+/).includes('mag-class5-production'))o.phase='paused';
  fs.writeFileSync('receipt-status.tmp','window.production='+JSON.stringify(o)+';');fs.renameSync('receipt-status.tmp','status.js');
  if(i%4===0||o.phase!=='render')console.log(o.at,o.phase,o.chapters);
  if(o.phase!=='render')return;
  await pause(9000);
 }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
