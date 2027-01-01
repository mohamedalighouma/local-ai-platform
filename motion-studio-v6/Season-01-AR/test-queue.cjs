'use strict';
// Exercise the real order and gate in a temporary simulation. Media commands are replaced by test doubles.
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const gate=require('./gate.cjs'),{order,digest}=require('./compile.cjs');
const enState={stage:'complete',completed:gate.eng,order:gate.eng};
assert(gate.ready(enState,false));
assert(!gate.ready(enState,true));
assert(!gate.ready({...enState,completed:gate.eng.slice(0,-1)},false));
assert(!gate.ready({...enState,stage:'halted'},false));
assert(!gate.ready({...enState,stage:'verified'},false));
assert(!gate.ready({...enState,completed:gate.eng.map(x=>x==='15'?'01':x)},false));
assert.throws(()=>gate.report({id:'01',pass:true,duration:1799},'01','eng'));
const steps=['speak','timeline','text','mix','bundle','quiz','film','finish','verify'];
function simulate(fail){
 const base=fs.mkdtempSync(path.join(os.tmpdir(),'ms6-dry-')),root=path.join(base,'Season-01-AR'),en=path.join(base,'Season-01');
 const trace=[],checked=[],calls=[];
 const mock=(id)=>({id}),hashes={files:{}};
 for(const id of order)hashes[id]=digest(JSON.stringify(mock(id)));
 fs.mkdirSync(root);fs.mkdirSync(en);fs.writeFileSync(path.join(root,'approved.json'),JSON.stringify(hashes));
 fs.writeFileSync(path.join(root,'awake.ps1'),'');
 const english=path.join(en,'queue.json');
 fs.writeFileSync(english,JSON.stringify({...enState,stage:'render',completed:gate.eng.slice(0,5)}));
 const check={...gate,specialOK(){if(fail==='03')throw Error('special')},checkFile(dir,id,lang){
  if(lang==='eng'){
   if(id==='15'&&fail==='English')throw Error('invalid English file');
   checked.push(id);return
  }
  assert.equal(checked.length,14);
  assert.equal(trace.at(-1),id+'/verify');
  if(fail==='Arabic')throw Error('failed media fingerprint');
  calls.push(id)
 }};
 let wait=false;
 const proc={
   execFileSync(){return ''},
   spawn(){return {on(){},unref(){}}},
   spawnSync(bin,args,opts){
    assert(wait);
    const id=path.basename(opts.cwd).slice(-2),stage=args[0].replace('.cjs','');
    assert.equal(checked.length,14);
    assert.equal(calls.length,Number(id)-1);
    trace.push(id+'/'+stage);
    return {status:stage===fail?1:0};
   }
 };
 const compiler={order,compile:mock,digest,prepare(id,where){
  const dir=path.join(where,'Module-'+id);fs.mkdirSync(path.join(dir,'frames'),{recursive:true});return dir
 }};
 const worker={chdir(){},platform:'win32',pid:888888,execPath:'node',env:{}};
 const stub=(n)=>{
  if(n==='./compile.cjs')return compiler;
  if(n==='./gate.cjs')return check;
  if(n==='./panel.cjs')return ()=>'<html>';
  if(n==='./models.cjs')return ()=>{assert.equal(checked.length,14)};
  if(n==='node:assert/strict'){const a=(...args)=>assert(...args);Object.assign(a,assert);a.deepEqual=(x,y)=>assert.equal(JSON.stringify(x),JSON.stringify(y));return a}
  if(n==='node:child_process')return proc;
  if(n==='node:os')return {freemem:()=>10e9,setPriority(){},constants:os.constants};
  if(n==='node:fs')return {...fs,statfsSync:()=>({bsize:4096,bavail:10000000})};
  return require(n);
 };
 try{
  const env={module:{exports:{}},__dirname:root,require:stub,process:worker,console:{log(){},error(){}},Atomics:{wait(v,key,x,ms){if(ms===45000){
   assert.equal(trace.length,0);assert(!wait);wait=true;fs.writeFileSync(english,JSON.stringify(enState))
  }}}};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname,'queue.cjs'),'utf8')+'\nmain();',env,{timeout:15000});
  const q=JSON.parse(fs.readFileSync(path.join(root,'queue.json')));
  assert(wait,JSON.stringify(q));assert(!fs.existsSync(path.join(root,'arabic.lock')));
  if(fail){
   assert.equal(q.stage,'halted',q.message);assert.equal(q.completed.length,0);
   if(['English','03'].includes(fail))assert.equal(trace.length,0);else assert(trace.length&&trace.every(x=>x.startsWith('01/')),q.message);
  }else{
   assert.equal(q.stage,'complete',q.message);assert.deepEqual(q.completed,order);
   assert.deepEqual(trace,order.flatMap(id=>steps.map(s=>id+'/'+s)))
  }
 }finally{fs.rmSync(base,{recursive:true,force:true})}
}
for(const fail of [null,'English','03','Arabic',...steps])simulate(fail);
console.log('Hold while English incomplete. Full 15-module simulation and 12 blocked paths passed. No media produced.');
