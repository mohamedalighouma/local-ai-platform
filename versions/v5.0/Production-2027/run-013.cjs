'use strict';
// Single-run local queue, can be resumed on demand. No uploads, tasks or publisher changes.
const cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path');
process.chdir(__dirname);
const pause=n=>new Promise(r=>setTimeout(r,n));
function last(kind,ext='json'){
 const name=fs.readdirSync('logs').filter(n=>n.startsWith(kind+'-')&&n.endsWith('.'+ext)).sort().pop();
 return name?fs.readFileSync(path.join('logs',name),'utf8'):'';
}
function status(phase) {
 const log=last('render','log');
 const v={phase,chapters:{en:0,fr:0},done:{en:false,fr:false},at:new Date().toISOString()};
 for (const [_,key,num] of log.matchAll(/CHAPTER OK (en|fr) (\d+) /g)) v.chapters[key]=Number(num);
 for(const key of ['en','fr']){
   const p='exports/013/13-Master-'+key.toUpperCase();
   if(fs.existsSync(p+'.json')&&fs.existsSync(p+'.mp4')&&JSON.parse(fs.readFileSync(p+'.json')).full_decode==='pass'){
    v.done[key]=true;v.chapters[key]=15;
   }
 }
 fs.writeFileSync('status.part.js','window.production='+JSON.stringify(v)+';');
 fs.renameSync('status.part.js','status.js');
}
function stage(kind) {
 return new Promise((ok,fail)=>{
   const p=cp.spawn(process.execPath,['worker.cjs',kind],{stdio:'inherit',windowsHide:true});
   const t=setInterval(()=>status(kind),8000);
   p.on('error',fail);p.on('close',code=>{clearInterval(t);code===0?ok():fail(Error(kind+' exited '+code))});
 })
}
async function run(){
 status('waiting');
 for(let i=0;i<300;i++){
  const m=last('mix');
  if(m && JSON.parse(m).exit!==0) throw Error('Review mix log.');
  if(m && fs.existsSync('work/mix/sound.json')&&last('cuts')) break;
  if(i===299) throw Error('No completion record within queue window');
  await pause(5000);
 }
 status('probe');await stage('probe');
 status('render');await stage('render');status('verified');
}
run().catch(e=>{status('paused');console.error(e);process.exitCode=1;});
