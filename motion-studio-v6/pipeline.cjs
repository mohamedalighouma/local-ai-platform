'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
process.chdir(__dirname);
const win=process.platform==='win32';
const run=(bin,args)=>cp.execFileSync(bin,args,{stdio:'inherit',windowsHide:true});
const get=(bin,args)=>cp.execFileSync(bin,args,{encoding:'utf8',windowsHide:true}).trim();
const img='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
function guard(){
 if(fs.statfsSync('.').bavail*fs.statfsSync('.').bsize< (win?16e9:2e9)||os.freemem()< (win?4:1)*1024**3)throw Error('Host pressure');
 if(win && cp.spawnSync('docker',['version'],{stdio:'ignore',timeout:6000,windowsHide:true}).status===0 && get('docker',['ps','--format','{{.Names}}']).split(/\s+/).some(n=>/^mag-(class\d-|kubernetes-youtube-(shorts|render|tutorial-retry))/.test(n)))throw Error('Renderer busy');
}
function python(f){
 const voices=path.join(process.env.LOCALAPPDATA,'Kubernetes-Motion-2027/youtube/state/voices');
 run('docker',['run','--name','mag-v6-pilot','--pull=never','--rm','--network','none','--read-only','--memory=1600m','--cpus=2','--tmpfs','/tmp:rw,size=128m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-v',__dirname+':/v6:ro','-v',path.resolve('dialogue')+':/out','-v',voices+':/existing:ro','-w','/v6','--entrypoint','python',img,'-u','-B',f]);
}
function speech(){
 python('voice.py');
 run('ffmpeg',['-v','error','-y','-i','dialogue/dialogue.wav','-c:a','libopus','-b:a','32k','-vbr','on','-application','voip','-frame_duration','40','audio/dialogue.opus']);
 fs.copyFileSync('dialogue/cues.json','audio/cues.json');
}
for(let d of ['work','audio','dialogue','assets'])fs.mkdirSync(d,{recursive:true});
const task=process.argv[2];
const child=(f,...a)=>run(process.execPath,[f,...a]);
const input=process.argv[3] ? path.resolve(process.argv[3]) : null;
const known=['speech','sound','assets','board','preview','pilot','verify','episode'];
if(!known.includes(task))throw Error('Choose '+known.join(' | '));
if(input&&!['episode','verify'].includes(task))throw Error('Use episode <base.mp4> to finish another episode');
const lock='work/stage.lock';
const fd=fs.openSync(lock,'wx');
try{
 fs.writeFileSync(fd,String(process.pid)+' '+task);fs.closeSync(fd);
 if(win)os.setPriority(0,os.constants.priority.PRIORITY_BELOW_NORMAL);
 guard();
 if(win&&/^"(ffmpeg|blender|HandBrakeCLI)\.exe"/im.test(get('tasklist.exe',['/NH','/FO','CSV'])))throw Error('Renderer busy');
 const haveBase=fs.existsSync('work/pilot.mp4');
 if(haveBase&&['speech','sound'].includes(task))throw Error('Preserve the reviewed story master. Use a fresh project copy.');
 if(task==='speech')speech();
 if(task==='sound')child('sound.cjs');
 if(task==='assets')child('assets.cjs');
 if(['preview','board'].includes(task)||(task==='pilot'&&!haveBase)){
  if(!fs.existsSync('work/lips.json')||!fs.existsSync('work/mix.m4a')||!fs.existsSync('work/E01.en.srt')||task==='pilot'){
   child('sound.cjs');guard()
  }
  child('render.cjs',task,'--story-stage');
  if(task==='pilot')child('quality.cjs','work/pilot.mp4','work/QA-story.json');
 }
 if(['pilot','episode','verify'].includes(task)){
  if(!input&&!fs.existsSync('work/pilot.mp4'))throw Error('Run node pipeline.cjs pilot to create the story master.');
  guard();
  child('finish.cjs',task,...(input?[input]:[]));
 }
}finally{fs.unlinkSync(lock)}
