'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert')
process.chdir(path.dirname(__dirname))
const js=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const plain=x=>x.replace(/\s+/gu,' ').trim()
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const xs=js('Studio/selection.json')
const checked=[],videos=[],errors=[],digests=new Set()
function time(s){let [h,m,b]=s.replace(',','.').split(':');return (+h*3600 + +m*60 + +b)}
const sound=process.argv.includes('--scan')
const probe=process.argv.includes('--verify')
function exec(cmd,args){return cp.execFileSync(cmd,args,{encoding:'utf8',windowsHide:true,timeout:120000})}
for(let x of xs)for(let l of ['en','fr']){
 const id=x.id+'-'+l.toUpperCase()
 try{
  const a=js('Audio/'+id+'.json')
  assert(a.id===id&&a.seconds===300&&a.samples===a.sample_rate*300&&a.rms>=.04&&a.rms<.3)
  assert(a.sha256===hash('Audio/'+id+'.wav'))
  let src=plain(x[l].beats.map(q=>q[4]).join(' '))
  let txt=plain(a.lines.map(q=>q[2]).join(' '))
  assert(src===txt&&a.lines.every(([u,v,t,i],j)=>u<v&&u>=x[l].beats[i][0]-.001&&v<=x[l].beats[i][1]-x.holds[i]+.001&&(j===0||u>=a.lines[j-1][1])))
  const caps=fs.readFileSync('Build/'+id+'.srt','utf8').trim().split(/\r?\n\r?\n/).map(x=>x.split(/\r?\n/));let prev=0
  assert(plain(caps.map(([_,__,...r])=>r.join(' ')).join(' '))===src)
  for(const [n,t,...text] of caps){
   let [u,v]=t.split(' --> ').map(time)
   assert(u>=prev&&v>u&&v<=300&&text.length<=2);prev=v
  }
  assert(a.timing.every(row=>row[4]>=.9&&row[4]<1.4))
  checked.push({id,sentences:a.lines.length,captions:caps.length,modelRate:a.sample_rate,voiceRMS:a.rms,lastSpoken:a.lines.at(-1)[1]})
  for(const k of ['h','v']){
   let marker='QA/'+id+'-'+k+'.ok'
   if(!fs.existsSync(marker))continue
   let rec=js(marker)
   let f='Output/'+(k==='h'?'YouTube':'Reels-TikTok')+'/'+id+'.mp4'
   assert(fs.statSync(f).size===rec.bytes&&rec.id===id&&rec.layout===k)
   if(probe)assert(hash(f)===rec.sha256)
   assert(!digests.has(rec.sha256));digests.add(rec.sha256)
   const m=probe?JSON.parse(exec('ffprobe',['-v','error','-show_entries','format=duration:stream=codec_type,codec_name,duration,width,height,avg_frame_rate,nb_frames,sample_rate:stream_tags=language','-of','json',f])):rec.media
   let v=m.streams.find(z=>z.codec_type==='video'),u=m.streams.find(z=>z.codec_type==='audio')
   assert(v.width===(k==='h'?1920:1080)&&v.height===(k==='h'?1080:1920)&&+v.nb_frames===9000&&v.avg_frame_rate==='30/1'&&+v.duration===300)
   assert(+u.sample_rate===48000&&Math.abs(+u.duration-300)<.05&&u.tags.language===(l==='en'?'eng':'fra')&&Math.abs(+m.format.duration-300)<.034)
   assert(v.codec_name==='h264'&&u.codec_name==='aac')
   assert(hash('Output/Captions/'+id+'.srt')===hash('Build/'+id+'.srt'))
   if(sound){
    // Decode the entire AAC track, validate signal and inspect a frame near both ends.
    let z=cp.spawnSync('ffmpeg',['-v','error','-xerror','-nostdin','-threads','1','-i',f,'-map','0:a:0','-ac','1','-ar','8000','-f','s16le','pipe:1'],{maxBuffer:5500000,timeout:45000,windowsHide:true})
    if(z.status!==0)throw Error('audio decode '+z.stderr)
    let pcm=new Int16Array(z.stdout.buffer,z.stdout.byteOffset,z.stdout.length/2)
    assert(Math.abs(pcm.length/8000-300)<.06)
    for(let b of x[l].beats){
     let peak=0;for(let i=b[0]*8000;i<b[1]*8000;i+=5)peak=Math.max(peak,Math.abs(pcm[i]))
     assert(peak>900)
    }
    for(let sec of [3,294]){const decoded=exec('ffmpeg',['-v','error','-nostdin','-xerror','-threads','1','-ss',String(sec),'-i',f,'-an','-frames:v','1','-vf','scale=80:45','-f','md5','-']);assert(decoded.startsWith('MD5=')&&!decoded.includes('d41d8cd98f00b204e9800998ecf8427e'))}
   }
   videos.push({id,k,seconds:+v.duration,frames:+v.nb_frames,width:v.width,height:v.height,language:u.tags.language,encoding:v.codec_name,audio:u.codec_name,captionCues:caps.length,bytes:rec.bytes,hash:rec.sha256,f})
  }
 }catch(e){errors.push({id,issue:e.message,stack:e.stack.slice(0,320)});console.error(id,e.message)}
}
const stats={narrations:checked.length,verified:videos.length,fullSet:videos.length===600,english:videos.filter(v=>v.language==='eng').length,french:videos.filter(v=>v.language==='fra').length,layoutH:videos.filter(v=>v.k==='h').length,layoutV:videos.filter(v=>v.k==='v').length,bytes:videos.reduce((a,b)=>a+b.bytes,0),minSec:Math.min(...videos.map(v=>v.seconds)),maxSec:Math.max(...videos.map(v=>v.seconds)),errors:errors.length,decoded:sound,rehash:probe}
fs.writeFileSync('QA/audit-report.json',JSON.stringify({stats,errors,checked,videos}))
if(videos.length===600&&!errors.length){
 fs.writeFileSync('Output/MP4-SHA256.txt',videos.map(({hash,f})=>hash+'  '+f.slice('Output/'.length)+'\r\n').join(''))
 fs.writeFileSync('Output/Production-600.csv','\uFEFF'+[Object.keys(videos[0]).join(','),...videos.map(q=>Object.values(q).join(','))].join('\r\n')+'\r\n')
}
console.log(JSON.stringify(stats))
if(errors.length)process.exitCode=2
