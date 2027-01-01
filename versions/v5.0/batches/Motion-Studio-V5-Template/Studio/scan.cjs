'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert')
process.chdir(path.dirname(__dirname))
const js=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const log=s=>fs.appendFileSync('QA/check-media.log',new Date().toISOString()+'  '+s+'\n')
const sleep=n=>new Promise(r=>setTimeout(r,n))
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const check=rec=>{
 assert(rec.credit==='Mohamed Ali Ghouma')
 const file='Output/'+(rec.layout==='h'?'YouTube':'Reels-TikTok')+'/'+rec.id+'.mp4'
 assert(hash(file)===rec.sha256)
 const input=['-v','error','-xerror','-nostdin','-threads','1']
 // Read through the entire finished file, checking video packets for demuxing errors.
 const snd=cp.spawnSync('ffmpeg',[...input,'-i',file,'-map','0:a:0','-ac','1','-ar','8000','-f','s16le','pipe:1','-map','0:v:0','-c:v','copy','-f','null','-'],{maxBuffer:5500000,timeout:65000,windowsHide:true})
 assert(snd.status===0,'media scan error '+snd.stderr)
 const pcm=new Int16Array(snd.stdout.buffer,snd.stdout.byteOffset,snd.stdout.length/2)
 assert(Math.abs(pcm.length/8000-300)<.06)
 const voice=js('Audio/'+rec.id+'.json')
 let levels=[]
 for(let b of voice.timing){
  let sum=0,peak=0,cnt=0
  for(let i=b[0]*8000;i<(b[1]-b[2])*8000;i++){
   peak=Math.max(peak,Math.abs(pcm[i]));sum+=pcm[i]**2;cnt++
  }
  const db=20*Math.log10(Math.sqrt(sum/cnt)/32768)
  assert(peak>900&&db>-39&&db<-4)
  levels.push(+db.toFixed(1))
 }
 const pics=[]
 for(let sec of [3,294]){
  let im=cp.execFileSync('ffmpeg',[...input,'-ss',String(sec),'-i',file,'-an','-frames:v','1','-filter_threads','1','-vf','scale=80:45,format=gray','-f','rawvideo','-'],{timeout:45000,windowsHide:true})
  assert(im.length===3600&&Math.max(...im)-Math.min(...im)>35)
  pics.push(crypto.createHash('sha256').update(im).digest('hex'))
 }
 assert(pics[0]!==pics[1])
 return {file,sha256:rec.sha256,shot_dbfs:levels,sampled_frames:pics,seconds:pcm.length/8000}
}
async function scan(){
 let age=0
 while(age<18){
  const done=fs.readdirSync('QA').filter(n=>n.endsWith('.ok'))
  for(let m of done){
   const f='QA/'+m.replace('.ok','.checked')
   if(fs.existsSync(f))continue
   try{
    const r=check(js('QA/'+m))
    fs.writeFileSync(f,JSON.stringify(r))
    log('PASS '+m);age=0
   }catch(e){log('RECHECK '+m+' '+e.message.slice(0,200))}
  }
  const count=fs.readdirSync('QA').filter(n=>n.endsWith('.checked')).length
  if(count===600){log('COMPLETE 600');return}
  if(!fs.existsSync('QA/render-pid.txt'))age++
  await sleep(35000)
 }
 log('Review remaining files')
}
scan().catch(e=>{log(e.stack);process.exitCode=2})
