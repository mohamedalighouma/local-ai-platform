const fs=require('fs'),p=require('path'),cp=require('child_process'),crypto=require('crypto'),assert=require('assert')
const base=p.resolve(__dirname,'..'),v=p.resolve(base,'../../Motion-Studio-v5.0'),en=p.join(process.env.LOCALAPPDATA,'Kubernetes-Motion-2027/youtube/state/voices'),fr=p.resolve(base,'../../week1-detective-fr'),desk=p.resolve(base,'../Script-Desk-2027-5min/Minis/mini.jsonl'),image='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22'
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
assert.equal(hash(p.join(v,'voice.py')),'5f7b7961f69570325c0c88b054439d7c4268d99e692746455edd331098dce5de')
assert.equal(hash(desk),'d308555e4f22c1afc3f3a3479b7930bb592555a3a7b7863763927610967eb6d7')
const xs=fs.readFileSync(desk,'utf8').trim().split(/\r?\n/).slice(50,200).map(s=>JSON.parse(s))
assert(xs.length===150&&xs.every((x,j)=>+x.id.slice(1)===51+j&&x.seconds===300&&x.frames===9000))
fs.writeFileSync(p.join(__dirname,'selection.json'),JSON.stringify(xs))
const lang=process.argv[2]||'';assert(['en','fr',''].includes(lang));let fd=fs.openSync(p.join(base,'QA/speech'+lang+'.log'),'a')
let args=['run','--name','motion-v5-mini-051-200-voice'+lang,'--rm','--pull=never','--network','none','--read-only','--memory=4200m','--cpus=4','--tmpfs','/tmp:rw,size=256m','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-e','PYTHONPATH=/studio','-v',v+':/studio:ro','-v',__dirname+':/code:ro','-v',p.join(base,'Audio')+':/audio','-v',en+':/en:ro','-v',fr+':/fr:ro','-w','/audio','--entrypoint','python',image,'-u','-B','/code/narration.py']
if(lang)args.push(lang);let res=cp.spawnSync('docker',args,{windowsHide:true,stdio:['ignore',fd,fd]});fs.closeSync(fd)
if(res.status!==0)throw new Error('See QA/speech.log')
