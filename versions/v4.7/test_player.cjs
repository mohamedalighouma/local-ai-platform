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
 throw new Error(s+' '+await js("JSON.stringify([v.currentTime,v.readyState,v.error?.message,q('hint').textContent])"))}
const watchdog=setTimeout(()=>{console.error('timeout');chrome.kill();process.exitCode=1},240000);
(async()=>{
 const t=await call('Target.createTarget',{url:'about:blank'});session=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
 await call('Page.enable');await call('DOM.enable');
 await call('Page.navigate',{url:pathToFileURL(path.resolve(__dirname,'Watch.html')).href});
 await until("typeof q==='function' && document.readyState==='complete' && v.readyState>=1");
 assert.deepEqual(await js('[v.duration,v.videoWidth,v.videoHeight]'),[1800,1920,1080]);
 const {root}=await call('DOM.getDocument'),{nodeId}=await call('DOM.querySelector',{nodeId:root.nodeId,selector:'#file'});
 const select=f=>call('DOM.setFileInputFiles',{nodeId,files:[path.join(__dirname,f)]});
 await select('engine.json');await until("q('hint').classList.contains('err')");console.log('Wrong file blocked');
 let n=await js('list.length');
 for(let i=0;i<n;i++){
   const id=String(i+1).padStart(2,'0');
   await js("openItem("+i+");v.muted=true");
   await until("v.currentSrc.endsWith(item.file)&&v.duration===1800&&v.readyState>=1");
   await select('exports/'+id+'/'+id+'-EN-FR.mp4');
   await until("v.currentSrc.startsWith('blob:')&&v.readyState>=2");
   await js("v.currentTime=63.5");await until("!v.seeking&&v.readyState>=2");
   for(let lang of ['fr','en']){
     await call('Emulation.setDeviceMetricsOverride',{width:lang==='fr'?375:1366,height:840,deviceScaleFactor:1,mobile:false});
     await js("q('"+lang+"').click()");
     await until("language==='"+lang+"' && v.readyState>=2&&!v.seeking&&v.currentTime>62");
     await js("q('answers').children[item.questions[0].answer].click();cues()");
     let [len,time,why,fit]=await js("[v.duration,v.currentTime,q('why').textContent,document.documentElement.scrollWidth<=innerWidth]");
     assert.equal(len,1800);assert.ok(Math.abs(time-63.5)<.2);assert.ok(why.startsWith(lang==='en'?'Correct':'Exact'));assert.ok(fit);
     if(lang==='fr')assert.equal(await js("item.questions.every((r,k)=>{selected=k;question();q('answers').children[r.answer].click();return q('why').textContent.startsWith('Exact')&&q('question').textContent===quizFR[k][0]})"),true);
     await js("v.currentTime=item.cues[language][0][0]+0.1");await until("!v.seeking&&v.readyState>=2");
     assert.ok((await js("cues();q('caption').textContent")).length>2);
    await js("q('sandbox').open=true;q('resetlab').click();q('runlab').click()")
    await until("q('gateway').textContent==='503'&&q('explain').textContent.includes('8081')")
    assert.ok(await js("document.documentElement.scrollWidth<=innerWidth"))
    await js("q('labroute').value='direct';q('labroute').onchange();q('runlab').click()")
    await until("q('cartreply').textContent==='200'&&q('labport').disabled")
    await js("q('labroute').value='gateway';q('labroute').onchange();q('labport').value='8080';q('labport').onchange();q('runlab').click()")
    await until("q('gateway').textContent==='200'&&q('cartreply').textContent==='cart-v7'")
    assert.equal(await js("labProgress.size"),3)
    assert.equal(await js("q('labHint').classList.contains('complete')"),true)
    assert.equal(await js("document.querySelectorAll('#labSteps .done').length"),3)
    assert.equal(await js("item.questions.every((r,k)=>{selected=k;question();return q('level').textContent.endsWith(practice[language].levels[k<3?0:k<7?1:2])})"),true)
    await js("q('resetlab').click()")
    assert.equal(await js("labProgress.size"),0)
    await js("q('labport').value='8080';q('labport').onchange();q('runlab').click()")
    await until("q('cartreply').textContent==='cart-v7' && q('explain').textContent===practice[language].order")
    assert.equal(await js("labProgress.size"),0)
    await js("q('labroute').value='direct';q('labroute').onchange();q('runlab').click()")
    await until("labProgress.has(0)&&q('labHint').textContent===practice[language].hints[1]")
    await js("q('runlab').click()")
    await until("q('cartreply').textContent==='200'")
    assert.equal(await js("labProgress.size"),1)
    await js("q('labroute').value='gateway';q('labroute').onchange();q('labport').value='8081';q('labport').onchange();q('runlab').click()")
    await until("labProgress.has(1)&&q('labHint').textContent===practice[language].hints[2]")
    await js("q('labport').value='8080';q('labport').onchange();q('runlab').click()")
    await until("labProgress.has(2)&&q('labHint').textContent===practice[language].done")
    assert.ok(await js("document.documentElement.scrollWidth<=innerWidth"))
    console.log("Step sequence, premature repair, replays, completion, tiers and layout passed",lang)
    await js("q('sandbox').open=false")
     await js("v.currentTime=63.5");await until("!v.seeking&&v.readyState>=2");
   }
   await js("v.pause();guesses={};stopped.clear();q('hold').checked=true;v.currentTime=item.questions[0].stop-.3;v.play()");
   await until("v.paused&&stopped.has(0)&&v.currentTime>=item.questions[0].stop");
   await js("q('replay').click()");await until("!v.paused&&v.currentTime>item.questions[0].at&&v.currentTime<item.questions[0].at+5");
   await js("v.pause();q('hold').checked=false");
   assert.equal(await js("item.chapters.length===10 && item.questions.every((r,k)=>{selected=k;question();q('answers').children[r.answer].click();return q('why').textContent.startsWith('Correct')})"),true);
   await js("selected=1;question();q('answers').children[(item.questions[1].answer+1)%3].click()")
   assert.ok(await js("!q('review').hidden"))
   await js("q('review').click()");await until("Math.abs(v.currentTime-item.questions[1].at)<2 && guesses[1]===undefined");
   console.log("Lab direct, refused, fixed and review passed in player")
   console.log(id,'PASS 1800s, both audio views, timestamps, bilingual cues, 10 answers, replay, prediction, 375 and 1366 px');
 }
 console.log('Player passed.')
})().catch(err=>{console.error(err.message);process.exitCode=1}).finally(async()=>{clearTimeout(watchdog);await Promise.race([call('Browser.close',{},null).catch(()=>{}),wait(1000)]);setTimeout(()=>{if(chrome.exitCode===null)chrome.kill()},1000).unref()})
