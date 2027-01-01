'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const id=require('./frames/1.json').module;
const bin=[process.env.MS6_TEST_BROWSER,process.env.ProgramFiles+'/Google/Chrome/Application/chrome.exe',process.env['ProgramFiles(x86)']+'/Microsoft/Edge/Application/msedge.exe',process.env.LOCALAPPDATA+'/Google/Chrome/Application/chrome.exe'].find(f=>f&&fs.existsSync(f));
assert(bin,'A local Chromium-compatible browser is required for player testing.');
const check=`<script>
window.addEventListener('load',()=>{
 let attempts=0;
 function probe(){
   if((document.getElementById('mix').duration!==1800||document.getElementById('intro').duration!==25)&&++attempts<65){setTimeout(probe,70);return}
   let out;
   try{
    out=window.verifyLesson();
    const c=document.createElement('canvas');c.width=384;c.height=216;
    const g=c.getContext('2d');g.scale(.2,.2);
    const images=new Set();
    for(let i=0;i<8;i++){
     let ch=window.MS6.chapters[i],line=ch.lines.find(l=>l.clue==='QUIZ');
     for(let t of [40.3+i*220,35+i*220+line.end+2.25]){
       window.MS6.draw(g,t);images.add(c.toDataURL('image/png'));
     }
    }
    out.images=images.size;
    out.duration=document.getElementById('mix').duration;
    out.opening=document.getElementById('intro').duration;
   }catch(e){out={ok:false,error:String(e)}}
   document.body.dataset.testresult=encodeURIComponent(JSON.stringify(out))
 }
 probe()
});
</script>`;
let temp='qa-local.html',src=fs.readFileSync('player.html','utf8');
assert(src.includes('</body>'));fs.writeFileSync(temp,src.replace('</body>',check+'</body>'));
let dir=fs.mkdtempSync(path.join(os.tmpdir(),'MS6-s01-check-')),proof;
const url=pathToFileURL(path.resolve(temp)).href;
const args=['--headless=new','--user-data-dir='+dir,'--no-first-run','--disable-background-networking','--disable-extensions','--mute-audio','--no-default-browser-check'];
if(process.platform!=='win32'&&process.env.MS6_TEST_BROWSER)args.unshift('--no-sandbox','--disable-dev-shm-usage');
// Test only a new temporary browser profile with the episode page. No open ports.
async function pipeTest(){
 const proc=cp.spawn(bin,[...args,'--remote-debugging-pipe','about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe'],windowsHide:true});
 let serial=0,buf='',pending=new Map();
 function rpc(method,params={},sessionId,timeout=14000){
   return new Promise((resolve,reject)=>{
    const id=++serial;
    const t=setTimeout(()=>{pending.delete(id);reject(Error('Browser timeout on '+method))},timeout);
    pending.set(id,(q)=>{clearTimeout(t);q.error?reject(Error(q.error.message)):resolve(q.result)});
    proc.stdio[3].write(JSON.stringify({id,method,params,sessionId})+'\0')
   })
 }
 proc.stdio[4].setEncoding('utf8');
 proc.stdio[4].on('data',data=>{
    buf+=data;
    let pos;
    while((pos=buf.indexOf('\0'))!==-1){
     let q=JSON.parse(buf.slice(0,pos));buf=buf.slice(pos+1);
     if(pending.has(q.id)){pending.get(q.id)(q);pending.delete(q.id)}
    }
 });
 proc.stdio[3].on('error',()=>{});
 try{
  const {targetId}=await rpc('Target.createTarget',{url:'about:blank'});
  const {sessionId}=await rpc('Target.attachToTarget',{targetId,flatten:true});
  await rpc('Page.navigate',{url},sessionId);
  const started=Date.now();
  while(Date.now()-started<35000){
   await new Promise(r=>setTimeout(r,350));
   let data;
   try{data=await rpc('Runtime.evaluate',{expression:'document.body?.dataset.testresult || ""',returnByValue:true},sessionId)}catch(e){if(!/context/i.test(e.message))throw e;continue}
   if(data.result?.value)return JSON.parse(decodeURIComponent(data.result.value));
  }
  throw Error('Player test did not return');
 }finally{
  try{await rpc('Browser.close',{},undefined,1500)}catch{}
  await new Promise(resolve=>{if(proc.exitCode!==null)return resolve();proc.once('exit',resolve);setTimeout(()=>{if(proc.exitCode===null)proc.kill();resolve()},2500).unref()});
 }
}
async function run(){
 try{
 if(process.platform==='win32'){
  // Desktop Chrome supports dump-dom. A headless shell may instead require the private pipe.
  try{
   let dom=cp.execFileSync(bin,[...args,'--virtual-time-budget=8500','--dump-dom',url],{encoding:'utf8',timeout:85000,maxBuffer:6e6,windowsHide:true,stdio:['ignore','pipe','pipe']});
   let m=dom.match(/data-testresult="([^"]+)"/);
   if(m)proof=JSON.parse(decodeURIComponent(m[1]));
  }catch(e){console.log('Trying isolated browser pipe',e.code)}
 }
 if(!proof||proof.duration!==1800||proof.opening!==25)proof=await pipeTest();
 console.log(proof);
 assert(proof.ok&&proof.module===id&&proof.duration===1800&&proof.opening===25&&proof.images===16&&proof.score==='8 / 8'&&proof.practice===3&&proof.quizzes===8&&proof.chapters===8,'Player test failed');
 fs.writeFileSync('frames/quiz.json',JSON.stringify(proof,null,2))
}finally{
 fs.unlinkSync(temp);
 try{fs.rmSync(dir,{recursive:true,maxRetries:3,retryDelay:350})}catch{}
}

}
run().catch(e=>{console.error(e);process.exitCode=1});
