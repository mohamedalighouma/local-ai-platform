'use strict';
// Export one stand-alone, bilingual chapter as soon as its checked picture is available.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict');
process.chdir(__dirname);
const pause=n=>new Promise(r=>setTimeout(r,n));
function read(f){return JSON.parse(fs.readFileSync(f,'utf8'))}
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const folder='work/render-013', root='exports/013';
const ff=(...a)=>cp.execFileSync('ffmpeg',['-nostdin','-v','error','-xerror',...a],{windowsHide:true,encoding:'utf8'});
const tag={en:'eng',fr:'fra'};
function preview(lang,clip){
 const m=read(clip.replace('.mp4','.json'));assert.equal(m.sha256,sha(clip));assert.equal(m.frames,2880);
 const base=root+'/13-Preview-'+lang.toUpperCase(),part=base+'.part.mp4',final=base+'.mp4';
 if(fs.existsSync(final)){assert.equal(sha(final),read(base+'.json').sha256);return;}
 const order=lang==='fr'?['fr','en']:['en','fr'];
 const meta=['-metadata','artist=Mohamed Ali Ghouma','-metadata','title=On-Call Lab 013 | '+(lang==='fr'?'Deux fichiers de même nom':'Two identical filenames'),'-metadata:s:v:0','language='+tag[lang]];
 for(const k of ['a','s'])order.forEach((v,i)=>meta.push('-metadata:s:'+k+':'+i,'language='+tag[v],'-disposition:'+k+':'+i,i===0?'default':'0'));
 const args=['-n','-i',clip];
 for(const x of ['wav','srt'])for(const v of order)args.push('-i','work/mix/'+v+'.'+x);
 ff(...args,'-map','0:v','-map','1:a','-map','2:a','-map','3:s','-map','4:s',...meta,'-c:v','copy','-c:a','aac','-b:a','128k','-c:s','mov_text','-threads','1','-t','120','-movflags','+faststart',part);
 const p=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_format','-show_streams','-of','json',part]));
 assert.equal(+p.format.duration,120);assert.equal(+p.streams[0].nb_frames,2880);
 assert.deepEqual(p.streams.slice(1).map(s=>s.tags.language),order.concat(order).map(v=>tag[v]));
 ff('-threads','2','-i',part,'-map','0:v','-map','0:a','-f','null','-');
 fs.renameSync(part,final);fs.writeFileSync(base+'.json',JSON.stringify({file:final,seconds:120,frames:2880,sha256:sha(final),decode:'pass'},null,2),{flag:'wx'});
 console.log('Verified',final);
}
async function run(){
 const dirs=fs.readdirSync(folder);assert.equal(dirs.length,1);
 let results={en:false,fr:false};
 for(let lang of ['en','fr']){
  let loc=path.join(folder,dirs[0],lang,'01');
  for(let i=0;i<240&&!fs.existsSync(loc+'.json');i++)await pause(5000);
  preview(lang,loc+'.mp4');
  results[lang]=true;
  fs.writeFileSync('previews.part.js','window.teasers='+JSON.stringify(results)+';');
  fs.renameSync('previews.part.js','previews.js');
 }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
