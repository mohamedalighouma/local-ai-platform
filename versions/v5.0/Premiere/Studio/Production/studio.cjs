'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto'),cp=require('node:child_process'),assert=require('node:assert/strict');
const d=__dirname,root=process.env.LOCALAPPDATA,im='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
const docker=(...a)=>cp.execFileSync('docker',a,{encoding:'utf8',timeout:45000,windowsHide:true}).trim(),hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
process.chdir(d);
let stage=process.argv[2];assert(['speech','mix','draw','finish','test'].includes(stage));
for(let f of ['logs','work','release'])fs.mkdirSync(f,{recursive:true});
const free=()=>Number(fs.statfsSync(d,{bigint:true}).bavail*fs.statfsSync(d,{bigint:true}).bsize);
const protect=()=>{
 assert(free()>16e9 && os.freemem()>4*1024**3,'host pressure');
 assert(!docker('ps','--format','{{.Names}}').split(/\s+/).some(n=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry))/.test(n)),'busy');
 assert.equal(docker('exec','mag-kubernetes-ollama','ollama','ps').split(/\n/).length,1,'inference busy');
 assert.equal(docker('image','inspect','--format','{{.Id}}','mag-kubernetes-youtube:2027'),im)
}
const env=path.join(root,'Kubernetes-Motion-2027/youtube/state/voices'),fr=path.join(root,'AI-Agents-365/week1-detective-fr');
const command=['run','--name','mag-class5-studio','--rm','--pull=never','--network','none','--read-only','--memory=1900m','--cpus=3','--tmpfs','/tmp:rw,size=192m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','PYTHONPATH=/studio','-v',d+':/studio:ro','-v',path.join(d,'work')+':/work','-v',path.join(d,'release')+':/release','-v',env+':/en:ro','-v',fr+':/fr:ro','-w','/work','--entrypoint','python',im,'-u','-B'];
for (const task of stage==='draw'?['draw','finish']:[stage]){
 protect();
 const fn='pin-'+task+'.json',pins=JSON.parse(fs.readFileSync(fn));for(const [f,h] of Object.entries(pins))assert.equal(hash(f),h,'changed '+f);
 for (const f of ['lesson.json','course.json']){if(!fs.existsSync('work/'+f))fs.copyFileSync(f,'work/'+f,fs.constants.COPYFILE_EXCL);assert.equal(hash(f),hash('work/'+f))}
 const started=new Date(),stem='logs/'+task+'-'+Date.now(),fd=fs.openSync(stem+'.log','wx'),commandline=task==='speech'?['/studio/voice.py','lesson.json']:task==='mix'?['/studio/align.py','course.json','mix']:['/studio/run.py',task];
 console.log('begin',task,stem);
 const result=cp.spawnSync('docker',[...command,...commandline],{windowsHide:true,stdio:['ignore',fd,fd]});fs.closeSync(fd);
 const info={task,started,finished:new Date(),seconds:(Date.now()-started)/1000,exit:result.status,free:free(),engine:hash(fn)};
 if(task==='finish'&&result.status===0){info.movie=hash('release/11-EN-FR.mp4');assert.equal(JSON.parse(fs.readFileSync('release/media.json')).sha256,info.movie)}
 fs.writeFileSync(stem+'.json',JSON.stringify(info,null,2),{flag:'wx'});console.log(info);assert.equal(result.status,0,stem)
}
