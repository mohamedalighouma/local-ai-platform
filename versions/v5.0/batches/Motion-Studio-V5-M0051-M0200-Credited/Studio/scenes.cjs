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
const plates=new Map()
function reference(src,w,h){
 if(!plates.has(src)){
  const r=cp.execFileSync('ffmpeg',['-hide_banner','-v','error','-xerror','-nostdin','-threads','1','-i','Build/'+src+'.png','-filter_threads','1','-vf','format=yuv420p,scale='+w+':'+h+':flags=area,format=gray','-frames:v','1','-f','rawvideo','-'],{maxBuffer:2e6,windowsHide:true,timeout:60000})
  assert(r.length===w*h);plates.set(src,r)
 }
 return plates.get(src)
}
function audit(m){
 let key=m.replace('.checked',''),[id,lang,mode]=key.split('-')
 let vision=lessons[id][lang.toLowerCase()].beats
 let file=read('QA/'+m).file
 let sel=vision.map(([a,b])=>'between(t,'+(a+2.6)+','+(b-.5)+')*if(isnan(prev_selected_t),1,lt(prev_selected_t,'+a+'))').join('+')
 let portrait=mode==='v',W=portrait?540:960,H=portrait?960:540
 const expected=reference(lessons[id].type+'-'+mode,W,H)
 const areas=portrait?[[69,72,353,107],[68,108,264,124]]:[[82,21,316,54],[320,22,475,54]]
 const masks=areas.map(([x0,y0,x1,y1],box)=>{
   const out=[]
   for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)if(box===1||expected[y*W+x]>95)out.push(y*W+x)
   if(box===1)assert(out.filter(j=>expected[j]>113).length<10,'unexpected text by author')
   assert(out.length>180,'thin reference '+out.length)
   return out
 })
 let [xl,yt,xr,yb]=portrait?[38,190,477,565]:[70,112,890,332]
 let bytes=W*H
 let result=cp.spawnSync('ffmpeg',['-hide_banner','-v','error','-xerror','-nostdin','-threads','1','-skip_frame','nokey','-i',file,'-an','-filter_threads','1','-vf',"select='"+sel+"',scale="+W+":"+H+":flags=area,format=gray",'-fps_mode','passthrough','-f','rawvideo','-'],{maxBuffer:12e6,timeout:95000,windowsHide:true})
 assert(result.status===0,'decoder '+result.stderr)
 let data=result.stdout
 assert(data.length===bytes*vision.length,(data.length/bytes)+' decoded scene samples, expected '+vision.length)
 const counts=[],changes=[],name=[],clear=[]
 for(let j=0;j<vision.length;j++){
  let bright=0,delta=0
  let v=masks.map(indices=>indices.filter(p=>Math.abs(data[p+j*bytes]-expected[p])<42).length/indices.length)
  name.push(v[0]);clear.push(v[1])
  for(let y=yt;y<yb;y+=2)for(let x=xl;x<xr;x+=2){
   let i=j*bytes+W*y+x
   if(data[i]>122)bright++
   if(j&&Math.abs(data[i]-data[i-bytes])>36)delta++
  }
  counts.push(bright)
  if(j)changes.push(delta)
 }
 const s={key,scenes:counts.length,minName:+Math.min(...name).toFixed(4),minClear:+Math.min(...clear).toFixed(4),textPixels:Math.min(...counts),changedPixels:Math.min(...changes)}
 assert(s.minName>.95&&s.minClear>.99,'credit mismatch '+JSON.stringify(s))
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
   const stats={credit:"Mohamed Ali Ghouma",nameMatch:Math.min(...rows.map(r=>r.minName)),clearMatch:Math.min(...rows.map(r=>r.minClear)),videos:rows.length,samples:sum(rows.map(r=>r.scenes)),expected:sum(plan.map(x=>x.holds.length))*4}
   if(stats.videos===600&&stats.samples===stats.expected){
    fs.writeFileSync('QA/scene-summary.json',JSON.stringify(stats))
    fs.writeFileSync('Output/Scene-samples.csv','Tutorial-Language-Layout,Scenes,Minimum_bright_pixels,Minimum_changed_pixels,Minimum_name_match,Minimum_clear_area_match\r\n'+rows.map(r=>[r.key,r.scenes,r.textPixels,r.changedPixels,r.minName,r.minClear].join(',')).join('\r\n')+'\r\n')
    log('COMPLETE '+JSON.stringify(stats));return
   }
   if(Object.values(errors).some(n=>n>=2)){log('ATTENTION '+JSON.stringify(stats));return}
  }
  await wait(34000)
 }
}
run().catch(e=>{log(e.stack);process.exitCode=2})
