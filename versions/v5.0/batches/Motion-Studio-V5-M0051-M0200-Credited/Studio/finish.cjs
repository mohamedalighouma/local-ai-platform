'use strict'
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),z=require('node:zlib'),assert=require('node:assert')
process.chdir(path.dirname(__dirname))
const js=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const log=s=>fs.appendFileSync('QA/delivery.log',new Date().toISOString()+'  '+s+'\n')
const sleep=n=>new Promise(r=>setTimeout(r,n))
const hash=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')
const digest=b=>crypto.createHash('sha256').update(b).digest('hex')
function save(p,b){
 const buf=typeof b==='string'?Buffer.from(b,'utf8'):b
 if(fs.existsSync(p)){
  if(hash(p)!==digest(buf))throw Error('Existing file differs '+p)
  return
 }
 fs.writeFileSync(p,buf,{flag:'wx'})
}
function csv(p,rows){
 const q=x=>'"'+String(x).replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"'
 save(p,'\uFEFF'+[Object.keys(rows[0]),...rows.map(e=>Object.values(e))].map(r=>r.map(q).join(',')).join('\r\n')+'\r\n')
}
async function run(){
 const desk=js('Studio/selection.json')
 let ready=false
 for(let k=0;k<1800;k++){
  const files=fs.readdirSync('QA')
  let n=files.filter(f=>f.endsWith('.ok')).length,m=files.filter(f=>f.endsWith('.checked')).length
  if(k%5===0)log(n+' exported and '+m+' checked')
  if(n===600&&m===600){ready=true;break}
  await sleep(20000)
 }
 assert(ready,'Checking still pending')
 log('Independent full file verification')
 const info=cp.execFileSync(process.execPath,['Studio/audit.cjs','--verify'],{encoding:'utf8',windowsHide:true,timeout:600000})
 log(info.trim())
 const report=js('QA/audit-report.json'),stats=report.stats
 assert(stats.narrations===300&&stats.verified===600&&stats.fullSet&&stats.english===300&&stats.french===300&&stats.layoutV===300&&stats.layoutH===300&&!stats.errors&&stats.minSec===300&&stats.maxSec===300)
 const posts={'YouTube':[],'Instagram Reels':[],TikTok:[]},manifest=[],captions=[],index=[]
 const files={}
 for(let x of desk){
  const n=x.id
  for(let lg of ['en','fr']){
   const lang=lg.toUpperCase(),id=n+'-'+lang,srt='Captions/'+id+'.srt',lesson=x[lg]
   files[srt]=fs.readFileSync('Output/'+srt,'utf8')
   const timings=js('Audio/'+id+'.json')
   assert(timings.timing.length===lesson.beats.length)
   // Each platform gets a copy row. The same 9:16 master is used twice.
   for(let [pl,post] of Object.entries(lesson.posts)){
    const isYT=pl==='YouTube',mode=isYT?'YouTube':'Reels-TikTok'
    const file=mode+'/'+id+'.mp4'
    posts[pl].push({Tutorial:n,Language:lang,Video:file,Subtitles:srt,Ratio:isYT?'16:9':'9:16',Seconds:300,Title:post.title,Post:post.text,Status:'Draft'})
   }
   index.push({Tutorial:n,Language:lang,Title:lesson.title,YouTube:'YouTube/'+id+'.mp4',Instagram_and_TikTok:'Reels-TikTok/'+id+'.mp4',Subtitles:srt,Duration:'05:00',Plan:x.date})
   for(let k of ['h','v']){
    const met=js('QA/'+id+'-'+k+'.checked'),r=report.videos.find(v=>v.id===id&&v.k===k)
    assert(r.hash===met.sha256&&r.f===met.file)
    assert(met.shot_dbfs.length===lesson.beats.length)
    manifest.push({ID:n,Language:lang,File:r.f.slice(7),Pixels:r.width+'x'+r.height,Seconds:300,FPS:30,Video_frames:r.frames,Subtitles:srt,Subtitle_cues:r.captionCues,Audio_scenes_checked:met.shot_dbfs.length,Frames_sampled:'00:03, 04:54',Bytes:r.bytes,SHA256:r.hash})
   }
  }
 }
 csv('Output/Index-150-EN-FR.csv',index)
 csv('Output/Checks-600.csv',manifest)
 for(let [name,rows] of Object.entries(posts)){
  assert(rows.length===300)
  csv('Output/'+name.replace(' ','-')+'-posts.csv',rows)
 }
 const guide=[
 'ON-CALL LAB   /   MOTION STUDIO 5.0    •    M0051–M0200',
 'Mohamed Ali Ghouma   /   150 lessons   /   English and French   /   05:00',
 '',
 'Open Review.html in the Windows batch folder for playback, language choice and scene navigation.',
 'Index-150-EN-FR.csv names the two cuts and subtitle file for each language.',
 'The YouTube folder contains the 1920 × 1080 masters. Reels-TikTok contains the 1080 × 1920 versions.',
 'The portrait edition can be used on Instagram and TikTok. The two platforms have different draft copy.',
 'Each video has one spoken track and visible captions. The SRT files follow the recorded narration.',
 'If importing an SRT as an optional track, check that captions are not displayed twice.',
 'The three post files are drafts. No uploads or publication dates are scheduled.',
 '',
 'The videos use Motion Studio graphics and local synthetic narration. The demonstrations use simulated values.',
 'Each master was checked for audio, geometry, codec, frame count, duration and a unique SHA-256 digest.',
 'The second scan decoded each audio track and checked for speech energy in each scene.',
 'It sampled video at 00:03 and 04:54. This automated pass does not replace a final editorial review.',
 'Plan dates are retained for reference. Review the examples and pronunciation before publishing.',
 '',
 'FRANÇAIS',
 'Ouvrez Review.html dans le dossier Windows pour choisir la langue, le format et le chapitre.',
 'Chaque leçon dure cinq minutes. Le dossier YouTube contient les versions horizontales.',
 'Le dossier Reels-TikTok contient les versions verticales communes aux deux plateformes.',
 'Les vidéos utilisent des voix de synthèse locales et des données simulées. Les sous-titres sont visibles.',
 'Les fichiers SRT suivent la narration enregistrée. Évitez un double affichage des sous-titres.',
 'Les textes de publication restent des brouillons. Aucune mise en ligne ni planification.',
 'Les vérifications techniques automatisées sont terminées. Une relecture éditoriale reste recommandée.',
 '',
 'This companion archive contains the captions, descriptions and production checks. The full HD video files stay on Windows.',
 'Cette archive contient les sous-titres, les descriptions et les contrôles. Les vidéos Full HD restent sur le PC.',
 ''
 ].join('\r\n')
 save('Output/Guide.txt',guide)
 for(let fn of ['Guide.txt','Index-150-EN-FR.csv','Checks-600.csv','YouTube-posts.csv','Instagram-Reels-posts.csv','TikTok-posts.csv','MP4-SHA256.txt'])files[fn]=fs.readFileSync('Output/'+fn,'utf8')
 assert(Object.keys(files).length===307)
 const buf=z.gzipSync(Buffer.from(JSON.stringify(files),'utf8'),{level:8})
 save('QA/companion.txt',buf.toString('base64'))
 for(let i=0;i<buf.length;i+=225000)save('QA/kitpart'+(i/225000)+'.txt',buf.subarray(i,i+225000).toString('base64'))
 const summary={...stats,credit:'Mohamed Ali Ghouma',audioDecoded:600,playbackSamples:1200,filesInCompanion:Object.keys(files).length,checksum:digest(buf),sourceBytes:buf.length}
 save('QA/complete.json',JSON.stringify(summary))
 cp.execFileSync(process.execPath,['Studio/review.cjs'],{windowsHide:true})
 log('COMPLETE '+JSON.stringify(summary))
}
run().catch(e=>{log(e.stack);process.exitCode=2})
