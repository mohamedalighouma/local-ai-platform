'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.dirname(__dirname);process.chdir(root)
const sleep=n=>new Promise(r=>setTimeout(r,n))
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const read=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const sch=read('Studio/selection.json'),boards={}
const log=t=>{let s=new Date().toISOString()+'  '+t;fs.appendFileSync('QA/encode.log',s+'\n');console.log(s)}
function atomic(f,s){let u=f+'.tmp';fs.writeFileSync(u,s);fs.renameSync(u,f)}
function busy(){
 const sf=fs.statfsSync(root,{bigint:true})
 if(sf.bavail*sf.bsize<22_000_000_000n)throw Error('Less than 22 GB free. Resume after freeing disk space.')
}
function probe(f,kind,lg){
 const q=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_entries','format=duration:format_tags=artist,description,comment:stream=codec_type,codec_name,duration,width,height,avg_frame_rate,nb_frames,sample_rate:stream_tags=language','-of','json',f],{encoding:'utf8',windowsHide:true,timeout:60000}))
 assert(q.format.tags.artist==='Mohamed Ali Ghouma'&&q.format.tags.description==='Mohamed Ali Ghouma'&&!/devops engineer/i.test(q.format.tags.comment))
 const a=q.streams.find(s=>s.codec_type==='audio'),v=q.streams.find(s=>s.codec_type==='video')
 assert(v&&a&&a.codec_name==='aac'&&v.codec_name==='h264',f+' codecs')
 assert.equal(v.width,kind==='v'?1080:1920);assert.equal(v.height,kind==='v'?1920:1080)
 assert.equal(+v.nb_frames,9000);assert.equal(v.avg_frame_rate,'30/1')
 assert(Math.abs(+v.duration-300)<.00051&&Math.abs(+a.duration-300)<.05&&Math.abs(+q.format.duration-300)<.034,'duration '+JSON.stringify(q))
 assert(+a.sample_rate===48000&&a.tags.language===(lg==='EN'?'eng':'fra'))
 return q
}
const ids=sch.flatMap(x=>['EN','FR'].flatMap(lang=>['h','v'].map(layout=>{
 let id=x.id+'-'+lang,key=id+'-'+layout,folder=layout==='v'?'Reels-TikTok':'YouTube'
 return {x,id,lang,key,layout,folder,f:'Output/'+folder+'/'+id+'.mp4',marker:'QA/'+key+'.ok'}
})))
function check(done){
 if(!fs.existsSync(done.f)||!fs.existsSync(done.marker))return false
 let meta=read(done.marker)
 assert(meta.bytes===fs.statSync(done.f).size&&meta.id===done.id&&meta.layout===done.layout&&meta.frames===9000&&meta.seconds===300)
 return true
}
function refresh(){
 let items=ids.filter(check);
 let report='ID,Language,Layout,Duration,Frames,Size,Path\r\n'+items.map(t=>[t.x.id,t.lang,t.folder,300,9000,fs.statSync(t.f).size,t.f].join(',')).join('\r\n')+'\r\n'
 try{atomic('QA/verified.csv',report)}catch{}
 if(fs.existsSync('Studio/review.cjs')){
  try{cp.execFileSync(process.execPath,['Studio/review.cjs'],{windowsHide:true,timeout:30000})}catch(err){log('Review index: '+err.message)}
 }
 return items.length
}
const codecs=['nv','qs','nv','qs','nv','qs']
const jobs=[]
function vf(t){
 let i=t.x
 if(!boards[i.id])Object.assign(boards,read('Studio/boards'+(1+Math.floor((Number(i.id.slice(1))-Number(sch[0].id.slice(1)))/50))+'.json'))
 // High sampling at cuts, easing and label arrivals. Expose moving packets on twos.
 let exp=['eq(n,8999)'],paint=exp.slice()
 for(const [j,beat] of i.en.beats.entries()){
  let [a,b]=beat
  let type=boards[i.id].beats[j][0]
  exp.push('between(n,'+Math.max(0,30*a-10)+','+(a*30+42)+')')
  paint.push(exp.at(-1))
  if(['flow','branch'].includes(type))exp.push('between(n,'+(a*30+43)+','+(b*30-1)+')*not(mod(n,2))')
 }
 // A new decision, a countdown or a caption can arrive within any section.
 exp.push('not(mod(n,3))')
 return 'format=yuv420p,loop=loop=8999:size=1:start=0,settb=expr=1/30,setpts=N,select=\''+paint.join('+')+'\',ass=filename='+t.key+'-plate.ass:fontsdir=Typeface,fps=30,settb=expr=1/30,setpts=N,select=\''+exp.join('+')+'\',ass=filename='+t.key+'.ass:fontsdir=Typeface,fps=30,setsar=1'
}
function verified(t,f,codec,tm){
 let q=probe(f,t.layout,t.lang)
 let size=fs.statSync(f).size;assert(size>2000000,'abnormally small file')
 const meta=read('Audio/'+t.id+'.json')
 assert(meta.seconds===300&&meta.samples===300*meta.sample_rate&&meta.rms>.04&&meta.rms<.29)
 let rec={credit:"Mohamed Ali Ghouma",id:t.id,layout:t.layout,frames:9000,seconds:300,bytes:size,sha256:hash(f),renderSeconds:tm,encoder:codec,media:q}
 if(f!==t.f){assert(!fs.existsSync(t.f));try{fs.renameSync(f,t.f)}catch(ex){if(!['EBUSY','EPERM','EACCES'].includes(ex.code))throw ex;fs.copyFileSync(f,t.f,fs.constants.COPYFILE_EXCL);assert.equal(hash(t.f),rec.sha256)}}
 if(!fs.existsSync('Output/Captions/'+t.id+'.srt'))fs.copyFileSync('Build/'+t.id+'.srt','Output/Captions/'+t.id+'.srt')
 atomic(t.marker,JSON.stringify(rec))
 log('VERIFIED '+t.key+'  '+(size/1e6).toFixed(2)+' MB  '+tm+'s  '+codec)
}
async function encode(t,codec){
 const id=t.id,lg=t.lang==='EN'?'eng':'fra'
 let tmp='Build/'+t.key+'.render.mp4'
 if(fs.existsSync(t.f)){verified(t,t.f,'resumed',0);return}
 // Only replace the temporary render file of this unfinished job.
 if(fs.existsSync(tmp)){try{verified(t,tmp,'recovered',0);return}catch{}}
 const local=read('Audio/'+t.id+'.json')
 assert(hash('Audio/'+id+'.wav')===local.sha256&&local.language===t.lang.toLowerCase(),id+' voice checksum')
 const opts=codec==='nv'?['-c:v','h264_nvenc','-preset','p2','-tune','hq','-rc','vbr','-cq','18','-b:v','0','-maxrate','12M','-bufsize','18M']:codec==='qs'?['-c:v','h264_qsv','-preset','veryfast','-global_quality','18']:['-c:v','libx264','-preset','veryfast','-crf','18','-threads','3']
 let cmd=['-nostdin','-loglevel','error','-hide_banner','-y','-filter_threads','1','-framerate','30','-i',t.x.type+'-'+t.layout+'.png','-i','../Audio/'+id+'.wav','-vf',vf(t),...opts,'-pix_fmt',codec==='qs'?'nv12':'yuv420p','-g','60','-c:a','aac','-b:a','144k','-ar','48000','-af','highpass=f=60,volume=1.16,alimiter=limit=0.93:level=false:latency=true','-metadata:s:a:0','language='+lg,'-metadata','title='+t.x[t.lang.toLowerCase()].title,'-metadata','artist=Mohamed Ali Ghouma','-metadata','description=Mohamed Ali Ghouma','-metadata','comment=Mohamed Ali Ghouma / On-Call Lab / Motion Studio 5.0 / '+id+' / Simulation','-progress','../QA/'+t.key+'.progress','-stats_period','5','-movflags','+faststart','-t','300',t.key+'.render.mp4']
 const s=Date.now();log('START '+t.key+' '+codec)
 const fd=fs.openSync('QA/'+t.key+'.log','a')
 try{
  await new Promise((ok,no)=>{
   let proc=cp.spawn('ffmpeg',cmd,{cwd:path.resolve('Build'),windowsHide:true,stdio:['ignore',fd,fd]})
   try{require('node:os').setPriority(proc.pid,10)}catch{}
   proc.on('error',no);proc.on('close',c=>c===0?ok():no(Error('ffmpeg exit '+c+' '+t.key)))
  })
 }finally{fs.closeSync(fd)}
 verified(t,tmp,codec,Math.round((Date.now()-s)/1000))
}
async function loop(i){
 while(jobs.length){
  if(fs.existsSync('STOP_AFTER_CURRENT'))return
  const t=jobs.shift();if(check(t))continue
  while(!fs.existsSync('Build/'+t.key+'.ass')){
   if(fs.existsSync('STOP_AFTER_CURRENT'))return
   await sleep(6000)
  }
  busy()
  let ok=false
  for(const codec of new Set([codecs[i],'nv','qs','cpu'])){
   try{await encode(t,codec);ok=true;break}
   catch(e){log('CHECK '+t.key+' '+codec+' '+e.message);await sleep(1000)}
  }
  if(!ok){log('DEFERRED '+t.key);return}
  refresh()
 }
}
async function main(){
 assert.equal(ids.length,600)
 if(process.argv[2]==='review'){console.log(refresh());return}
 const lock='QA/render-pid.txt'
 if(fs.existsSync(lock)){const pid=Number(fs.readFileSync(lock));let live=false;try{process.kill(pid,0);live=true}catch{};if(live)throw Error('Active worker '+pid)}
 fs.writeFileSync(lock,String(process.pid))
 try{
  const pilot=process.argv[2]==='pilot'
  for(const t of ids)if(!check(t)&&(!pilot||(t.id==='M0051-FR'||t.id==='M0051-EN')))jobs.push(t)
  const count=Number(process.argv[3]||4);assert(count>=1&&count<=6)
  log('BATCH '+jobs.length+' remaining / '+count+' workers')
  await Promise.allSettled(Array.from({length:count},(_,i)=>loop(i))).then(a=>{for(let v of a)if(v.status==='rejected')log(v.reason.stack)})
  const total=refresh();log('FINISHED '+total+'/600')
  if(total!==600&&!pilot)process.exitCode=2
 } finally {fs.unlinkSync(lock)}
}
main().catch(e=>{log(e.stack);process.exitCode=1})
