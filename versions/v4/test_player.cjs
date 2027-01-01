// Isolated test of the supplied local Watch.html in a fresh temporary profile.
// Run with Node 24 and a locally installed Chrome on Windows. The pipe has no listening port.
const {spawn}=require('node:child_process'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'motion-watch-test-'));
const chrome=spawn(path.join(process.env.ProgramFiles,'Google','Chrome','Application','chrome.exe'),
 ['--headless=new','--no-default-browser-check','--no-first-run','--disable-gpu','--disable-background-networking','--disable-extensions','--remote-debugging-pipe','--user-data-dir='+profile,'about:blank'],{stdio:['ignore','ignore','ignore','pipe','pipe']});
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
 throw new Error(s+' '+await js("JSON.stringify([v.currentTime,v.readyState,v.error?.message,q('note').textContent])"))}
const watchdog=setTimeout(()=>{console.error('timeout');chrome.kill();process.exitCode=1},45000);
(async()=>{
 const t=await call('Target.createTarget',{url:'about:blank'});session=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
 await call('Page.enable');await call('DOM.enable');
 await call('Page.navigate',{url:pathToFileURL(path.resolve(__dirname,'Watch.html')).href});
 await until("typeof q==='function' && document.readyState==='complete' && v.readyState>=1");
 assert.deepEqual(await js('[v.duration,v.videoWidth,v.videoHeight]'),[210,1920,1080]);
 console.log('Default file OK');
 const {root}=await call('DOM.getDocument'),{nodeId}=await call('DOM.querySelector',{nodeId:root.nodeId,selector:'#file'});
 const select=f=>call('DOM.setFileInputFiles',{nodeId,files:[path.join(__dirname,f)]});
 await select('poster.webp');await until("q('note').classList.contains('error')");console.log('Wrong file blocked');
 await select('exports/One-Wrong-Port/One-Wrong-Port-EN-FR.mp4');
 await until("v.currentSrc.startsWith('blob:')&&v.readyState>=2");
 await js("v.currentTime=63.5");await until("!v.seeking&&v.readyState>=2");
 for(let width of [375,1366]){
  await call('Emulation.setDeviceMetricsOverride',{width,height:820,deviceScaleFactor:1,mobile:false});
  for(let lang of ['fr','en']){
   await js("q('"+lang+"').click()");
   await until("lang==='"+lang+"' && v.readyState>=2&&!v.seeking&&v.currentTime>62");
   await js("q('options').children[1].click();captions()");
   let [len,time,why,caption,fit]=await js("[v.duration,v.currentTime,q('why').textContent,q('cue').textContent,document.documentElement.scrollWidth<=innerWidth]");
   assert.equal(len,210);assert.ok(Math.abs(time-63.5)<.2);assert.ok(why.startsWith(lang==='en'?'Correct':'Exact'));assert.ok(caption.length>3);assert.ok(fit);
   console.log(width,lang,len,time,caption.slice(0,20),'PASS');
  }
 }
 await js("v.muted=true;q('replay').click()");await until("!v.paused && v.currentTime>61.8 && v.currentTime<67");console.log('Replay OK');
 await js("v.pause();answered=-1;prompted=false;q('hold').checked=true;v.currentTime=117.8;v.play()");
 await until("v.paused&&prompted&&v.currentTime>=118&&v.currentTime<120");console.log('Prediction pause OK');
 console.log('Player passed.')
})().catch(err=>{console.error(err.message);process.exitCode=1}).finally(async()=>{clearTimeout(watchdog);await Promise.race([call('Browser.close',{},null).catch(()=>{}),wait(1000)]);setTimeout(()=>{if(chrome.exitCode===null)chrome.kill()},1000).unref()})
