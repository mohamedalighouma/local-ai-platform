// Isolated test of the supplied local Watch.html in a fresh temporary profile.
// Run with Node 24 and a locally installed Chrome on Windows. The pipe has no listening port.
const {spawn}=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'motion-watch-test-'));
const chrome=spawn(path.join(process.env.ProgramFiles,'Google','Chrome','Application','chrome.exe'),
 ['--headless=new','--autoplay-policy=no-user-gesture-required','--no-default-browser-check','--no-first-run','--disable-gpu','--disable-background-networking','--disable-extensions','--remote-debugging-pipe','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
let id=0, buf='', pending=new Map(),session;
function call(method,params={},sessionId=session){
 return new Promise((resolve,reject)=>{
  const n=++id; pending.set(n,{resolve,reject});
  chrome.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0')
 })
}
chrome.stdio[4].setEncoding('utf8').on('data',t=>{buf+=t;let i;while((i=buf.indexOf('\0'))>=0){
 const m=JSON.parse(buf.slice(0,i));buf=buf.slice(i+1);let p=pending.get(m.id);if(!p)continue;
 pending.delete(m.id);if(m.error)p.reject(new Error(m.error.message));else p.resolve(m.result)
}});
const wait=ms=>new Promise(r=>setTimeout(r,ms));
async function js(expression){
 const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
 if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||'page error');
 return r.result.value
}
async function until(s){for(let i=0;i<100;i++){if(await js(s))return;await wait(100)}
 throw new Error(s+' '+await js("JSON.stringify([v.currentTime,v.readyState,v.error?.message,q('hint').textContent])"))}
const watchdog=setTimeout(()=>{console.error('timeout');chrome.kill();process.exitCode=1},240000);
(async()=>{
 const t=await call('Target.createTarget',{url:'about:blank'});session=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
 await call('Page.enable');await call('DOM.enable');
 await call('Page.navigate',{url:pathToFileURL(path.resolve(__dirname,'..','Watch.html')).href});
 await until("typeof q==='function' && document.readyState==='complete' && v.readyState>=1");
 assert.deepEqual(await js('[v.duration,v.videoWidth,v.videoHeight]'),[1800,1920,1080]);
 await js("v.muted=true;move(16.2)");
 await until("!v.seeking&&v.readyState>=2&&v.currentTime>16");
 const result={};
 for(let lang of ['fr','en']){
  await call('Emulation.setDeviceMetricsOverride',{width:lang==='fr'?375:1366,height:840,deviceScaleFactor:1,mobile:false});
  await js("q('"+lang+"').click()");
  await until("v.readyState>=2&&!v.seeking&&v.currentTime>16&&document.documentElement.lang==='"+lang+"'");
  assert.ok(await js("Math.abs(v.currentTime-16.2)<.1&&v.paused&&v.currentSrc.endsWith(files[lang])&&v.duration===1800"));
  assert.ok(await js("q('caption').textContent.length>2 && document.documentElement.scrollWidth<=innerWidth"));
  assert.equal(await js("qs.every((x,k)=>{selected=k;question();q('answers').children[x.answer].click();return q('feedback').className==='win'})"),true);
  await js("q('searchBox').open=true;q('query').value=lang?'identifiants':'checkout';search()");
  assert.ok(await js("q('hits').children.length>0&&q('hits').children.length<75"));
  await js("q('hits').children[0].click()");
  await until("!v.paused && !v.seeking && v.readyState>=2 && v.currentTime>=Number(q('hits').children[0].dataset.sec)");
  await js("pause();q('searchBox').open=false;q('query').value=''");
  assert.equal(await js("(()=>{let n=0;for(let a=0;a<3;++a)for(let b=0;b<3;++b)for(let c=0;c<2;++c)for(let d=0;d<2;++d)for(let e=0;e<3;++e){values=[a,b,c,d,e];let expected=a?0:b?1:(c||d)?2:e?3:4;if(check()[0]!==expected)throw Error('wrong result');n++}q('reset').click();return n})()"),108);
  assert.equal(await js("['10000','02000','00012','00002','00000'].every((s,k)=>{values=Array.from(s,Number);setupLab();q('run').click();return level===k+1})"),true);
  assert.equal(await js("q('chapters').children.length"),15);
  for(let i=0;i<15;i++){
   await js("move("+(i*120+2)+")");
   await until("v.readyState>=2&&!v.seeking&&curChapter==="+i);
  }
  await js("guesses=[];stopped.clear();q('hold').checked=true;move(qs[0].stop-.6,true)");
  await until("v.paused&&stopped.has(0)");
  assert.ok(await js("v.currentTime<qs[0].stop+0.6"));
  await js("q('continue').click()");
  await until("!v.paused&&v.currentTime>qs[0].stop+0.3");
  await js("q('hold').checked=false;pause();move(16.2)");
  await until("!v.seeking&&v.readyState>=2");
  result[lang]={chapters:15,quizzes:8,combinations:108,exerciseSteps:5,autoPause:true,search:true,caption:true,width:lang==='fr'?375:1366};
  console.log(lang,result[lang])
 }
 await js("q('speed').value='1.25';move(1201,true)");
 await until("v.currentTime>1201.2&&v.readyState>=2&&!v.paused");
 await js("q('fr').click()");
 await until("lang===1 && !v.paused && v.currentTime>1201.3 && v.readyState>=2 && v.playbackRate===1.25");
 assert.ok(await js("v.currentTime<1205"));
 await js("move(1798,true)");
 await until('v.ended');
 result.switchDuringPlayback=true;result.ended=true;
 if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(result,null,2));
 console.log('PASS synchronized language switch, English and French video, guided pauses, all chapters, transcript and lab.');
})().catch(err=>{console.error(err.message);process.exitCode=1}).finally(async()=>{clearTimeout(watchdog);await Promise.race([call('Browser.close',{},null).catch(()=>{}),wait(1000)]);setTimeout(()=>{if(chrome.exitCode===null)chrome.kill();try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:3})}catch{}},1000)})
