'use strict';
// A single local process controls the worker. No sign-in, API, upload, auto-start or power setting changes.
const cp=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=__dirname, base=process.env.LOCALAPPDATA;
const pin='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const docker=(...args)=>cp.execFileSync('docker',args,{encoding:'utf8',timeout:35000,windowsHide:true}).trim();
function available(){
 const f=fs.statfsSync(root,{bigint:true});
 const free=Number(f.bavail*f.bsize);
 assert(free>=16e9,'Pause for physical disk space');
 assert(os.freemem()>=4*1024**3,'Pause for memory');
 return free;
}
function guard(){
 const free=available(),busy=docker('ps','--format','{{.Names}}').split(/\s+/).filter(n=>/^mag-(class3-|class4-|kubernetes-youtube-(shorts|render|tutorial-retry))/.test(n));
 assert.equal(busy.length,0,'Wait for existing worker');
 assert.equal(docker('exec','mag-kubernetes-ollama','ollama','ps').split(/\n/).length,1,'Wait for model to unload');
 assert.equal(docker('image','inspect','--format','{{.Id}}','mag-kubernetes-youtube:2027'),pin);
 return free
}
function main(){
 let [mode,...ids]=process.argv.slice(2);
 assert(['preflight','build','verify','recover','finish','tests'].includes(mode));
 if(mode==='tests')ids=['00'];
 assert(ids.length>0&&ids.length<=10&&new Set(ids).size===ids.length);
 assert(ids.every(i=>/^(0[1-9]|10)$/.test(i)||i==='00'&&mode==='tests'));
 const logs=path.join(root,'logs'),jobs=path.join(root,'jobs'),exports=path.join(root,'exports');
 for(const d of [logs,jobs,exports])fs.mkdirSync(d,{recursive:true});
 const engine=read(path.join(root,'engine.json'));
 for(const [f,h] of Object.entries(engine))assert.equal(hash(path.join(root,f)),h,'engine changed '+f);
 const enginePin=hash(path.join(root,'engine.json'));
 const en=path.join(base,'Kubernetes-Motion-2027/youtube/state/voices'),fr=path.join(base,'AI-Agents-365/week1-detective-fr');
 for(const id of ids){
  const free=guard(),start=new Date(),stem=id+'-'+mode+'-'+start.getTime();
  let fd=fs.openSync(path.join(logs,stem+'.log'),'wx');
  let action=mode==='recover'&&id!==ids[0]?'build':mode;
  let cmd=action==='tests'?['/studio/test_engine.py']:['/studio/batch.py',id,action];
  const args=['run','--name','mag-class4-studio','--rm','--pull=never','--network','none','--read-only','--memory=1800m','--cpus=3','--tmpfs','/tmp:rw,size=192m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','FREE_BYTES='+free,
  '-v',root+':/studio:ro','-v',jobs+':/jobs','-v',exports+':/exports','-v',en+':/en:ro','-v',fr+':/fr:ro','-w','/tmp','--entrypoint','python',pin,'-u','-B',...cmd];
  const timer=process.hrtime.bigint();
  console.log('START',stem,start.toISOString());
  const r=cp.spawnSync('docker',args,{stdio:['ignore',fd,fd],windowsHide:true});
  const wall=Number(process.hrtime.bigint()-timer)/1e9;
  fs.closeSync(fd);
  const rec={id,action,started:start,finished:new Date(),host_seconds:Math.round(wall*1000)/1000,exit:r.status,free_before:free,image:pin,enginePin};
  if(r.status===0&&['recover','build','verify','finish'].includes(action)){
    const release=path.join(exports,id);
    rec.movie=hash(path.join(release,id+'-EN-FR.mp4'));
    assert.equal(rec.movie,read(path.join(release,'media.json')).sha256);
  }
  fs.writeFileSync(path.join(logs,stem+'.json'),JSON.stringify(rec,null,2),{flag:'wx'});
  console.log(JSON.stringify(rec));
  if(r.status!==0)throw new Error('Review '+stem+'.log');
 }
}
main()

