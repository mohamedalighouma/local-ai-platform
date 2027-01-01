'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert')
process.chdir(path.dirname(__dirname))
try{require('node:os').setPriority(10)}catch{}
const wait=ms=>new Promise(r=>setTimeout(r,ms))
const log=t=>fs.appendFileSync('QA/scenes.log',new Date().toISOString()+'  '+t+'\n')
const read=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const plan=read('Studio/selection.json'),lessons=Object.fromEntries(plan.map(x=>[x.id,x]))
const sum=arr=>arr.reduce((a,b)=>a+b,0)
const folder='QA/scene-samples/'
fs.mkdirSync(folder,{recursive:true})
function audit(m){
 let key=m.replace('.checked',''),[id,lang,mode]=key.split('-')
 let vision=lessons[id][lang.toLowerCase()].beats
 let file=read('QA/'+m).file
 let sel=vision.map(([a,b])=>'between(t,'+(a+2.6)+','+(b-.5)+')*if(isnan(prev_selected_t),1,lt(prev_selected_t,'+a+'))').join('+')
 let portrait=mode==='v',crop=portrait?'crop=880:750:76:380':'crop=1640:440:140:224'
 let W=portrait?176:328,H=portrait?150:88
 let bytes=W*H
 let result=cp.spawnSync('ffmpeg',['-hide_banner','-v','error','-xerror','-nostdin','-threads','1','-skip_frame','nokey','-i',file,'-an','-filter_threads','1','-vf',"select='"+sel+"',"+crop+",scale="+W+":"+H+":flags=area,format=gray",'-fps_mode','passthrough','-f','rawvideo','-'],{maxBuffer:6e6,timeout:95000,windowsHide:true})
 assert(result.status===0,'decoder '+result.stderr)
 let data=result.stdout
 assert(data.length===bytes*vision.length,(data.length/bytes)+' decoded scene samples, expected '+vision.length)
 const counts=[],changes=[]
 for(let j=0;j<vision.length;j++){
  let bright=0,delta=0
  for(let i=bytes*j;i<bytes*(j+1);i++){
   if(data[i]>122)bright++
   if(j&&Math.abs(data[i]-data[i-bytes])>36)delta++
  }
  counts.push(bright)
  if(j)changes.push(delta)
 }
 const s={key,scenes:counts.length,textPixels:Math.min(...counts),changedPixels:Math.min(...changes)}
 assert(s.textPixels>=10&&s.changedPixels>=10,'inspect '+JSON.stringify({counts,changes}))
 fs.writeFileSync(folder+key+'.json',JSON.stringify(s),{flag:'wx'})
 return s
}
async function run(){
 const errors={}
 for(let cycle=0;cycle<2000;cycle++){
  const checked=fs.readdirSync('QA').filter(m=>m.endsWith('.checked'))
  const done=new Set(fs.readdirSync(folder))
  for(let m of checked){
   if(done.has(m.replace('.checked','.json'))||errors[m]>=2)continue
   try{log('PASS '+JSON.stringify(audit(m)))}catch(e){errors[m]=(errors[m]||0)+1;log('REVIEW '+m+' '+e.message.slice(0,480))}
   if(process.argv[2]==='pilot')return
   if(fs.existsSync('STOP_AFTER_CURRENT'))return
  }
  if(checked.length===600){
   const rows=fs.readdirSync(folder).filter(n=>n.endsWith('.json')).map(m=>read(folder+m))
   const stats={videos:rows.length,samples:sum(rows.map(r=>r.scenes)),expected:sum(plan.map(x=>x.holds.length))*4}
   if(stats.videos===600&&stats.samples===stats.expected){
    fs.writeFileSync('QA/scene-summary.json',JSON.stringify(stats))
    fs.writeFileSync('Output/Scene-samples.csv','Tutorial-Language-Layout,Scenes,Minimum_bright_pixels,Minimum_changed_pixels\r\n'+rows.map(r=>[r.key,r.scenes,r.textPixels,r.changedPixels].join(',')).join('\r\n')+'\r\n')
    log('COMPLETE '+JSON.stringify(stats));return
   }
   if(Object.values(errors).some(n=>n>=2)){log('ATTENTION '+JSON.stringify(stats));return}
  }
  await wait(34000)
 }
}
run().catch(e=>{log(e.stack);process.exitCode=2})
