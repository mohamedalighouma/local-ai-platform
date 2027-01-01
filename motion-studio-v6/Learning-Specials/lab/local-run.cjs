// Desktop-only companion. One isolated disposable Ollama, one synchronous benchmark client.
const fs=require('node:fs'),cp=require('node:child_process'),os=require('node:os');
process.chdir(__dirname);
const structured=process.argv.includes('--structured'), ext=structured?'-structured':'';
const img='sha256:668c3d617fb5909328accbb74eb435e2fde5573a6b8227636c6d90fa0abf52b5', cli='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
const docker=(...args)=>cp.execFileSync('docker',args,{timeout:160000,encoding:'utf8',windowsHide:true}).trim();
if(fs.existsSync('case'+ext+'.json')||fs.existsSync('memory'+ext+'.txt')||os.freemem()<7200*1024*1024)throw Error('Use fresh output names and check system load');
docker('volume','inspect','--format','{{.Name}}','mag-kubernetes-ollama-models');
const cid=docker('run','--pull=never','-d','--rm','--name','mag-v6-lesson-local-03','--network','none','--read-only','--memory=4200m','--memory-swap=4200m','--cpus=2','--tmpfs','/root/.ollama:rw,size=8m','--tmpfs','/tmp:rw,exec,size=128m','--mount','type=volume,source=mag-kubernetes-ollama-models,destination=/models,volume-subpath=models,readonly,volume-nocopy','-e','OLLAMA_MODELS=/models','-e','OLLAMA_NO_CLOUD=1','-e','OLLAMA_NUM_PARALLEL=1','-e','OLLAMA_MAX_LOADED_MODELS=1','-e','OLLAMA_HOST=127.0.0.1:11434',img,'serve');
if(!/^[a-f0-9]{64}$/.test(cid))throw Error('Unable to start isolated server');
try{
 Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,1900);
 const base=docker('exec',cid,'cat','/sys/fs/cgroup/memory.current');
 const output=docker('run','--pull=never','--rm','--name','mag-v6-lesson-03-client','--network','container:'+cid,'--read-only','--tmpfs','/tmp:rw,size=8m','--memory=192m','--cpus=0.25','--mount','type=bind,source='+__dirname+',target=/lab,readonly','-w','/lab','--entrypoint','python',cli,'-B','local_case.py',...(structured?['--structured']:[]));
 const peak=docker('exec',cid,'cat','/sys/fs/cgroup/memory.peak');
 if(JSON.parse(output).rows.length!==10)throw Error('Incomplete output');
 fs.writeFileSync('case'+ext+'.json',output,{flag:'wx'});fs.writeFileSync('memory'+ext+'.txt',base+'\n'+peak+'\n',{flag:'wx'});
 console.log('Recorded all ten labels')
}finally{docker('stop','--time','2',cid)}
