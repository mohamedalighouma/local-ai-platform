'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=__dirname,src=path.dirname(root),base=path.resolve(src,'..','Motion-Studio-v4.7','exports','01'),edition=path.join(src,'Edition-FR'),studio=path.join(root,'Studio'),release=path.join(src,'release'),tr=path.join(edition,'output');
const h=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const copy=(from,to)=>{if(!fs.existsSync(to))fs.copyFileSync(from,to,fs.constants.COPYFILE_EXCL);assert.equal(h(from),h(to),to)};
const tree=(from,to)=>{fs.mkdirSync(to,{recursive:true});for(let e of fs.readdirSync(from,{withFileTypes:true}))if(e.isFile())copy(path.join(from,e.name),path.join(to,e.name))};
const step=process.argv[2];
if(step==='stage'){
 for(let folder of ['art','fonts'])tree(path.join(src,folder),path.join(studio,folder));
 tree(path.join(root,'lab'),path.join(studio,'lab'));
 for(let file of ['en.srt','fr.srt','chapters-en.txt','chapters-fr.txt'])copy(path.join(release,file),path.join(root,file));
 for(let file of ['lesson.json','course.json','snippets.py'])copy(path.join(src,file),path.join(studio,file));
 for(let file of ['edition.py','picture_fr.py','screen-fr.json','topology_fr.py','offline.py','iso_probe.py'])copy(path.join(edition,file),path.join(studio,file));
 fs.mkdirSync(path.join(studio,'release'),{recursive:true});
 for(let file of ['timing.json','evidence.json'])copy(path.join(release,file),path.join(studio,'release',file));
 const p=path.join(studio,'Production');fs.mkdirSync(p,{recursive:true});
 for(let task of ['draw','mix','speech','test','finish']){
  let name='pin-'+task+'.json',pin=path.join(src,name);
  copy(pin,path.join(p,name));
  for(let [k,digest] of Object.entries(read(pin))){
   let f=path.join(src,k);assert.equal(h(f),digest);
   fs.mkdirSync(path.dirname(path.join(p,k)),{recursive:true});copy(f,path.join(p,k));
  }
 }
 const en=path.join(release,'11-EN-FR.mp4');
 assert.equal(read(path.join(release,'media.json')).sha256,h(en));
 copy(en,path.join(root,'Episode-11-V5.0-EN-FR.mp4'));
 console.log('English base master, production source, figures, captions, and lab staged.');
}
if(step==='finish'){
 const v=read(path.join(tr,'verified-fr.json'));assert.equal(v.decode,'passed');
 assert.equal(v.source_hash,h(path.join(root,'Episode-11-V5.0-EN-FR.mp4')));
 const fr=path.join(tr,'Episode-11-V5.0-FR.mp4');assert.equal(h(fr),v.sha256);
 copy(fr,path.join(root,path.basename(fr)));
 copy(path.join(tr,'verified-fr.json'),path.join(studio,'verified-fr.json'));
}
if(step==='compare'){
 const old=path.join(base,'01-EN-FR.mp4');
 assert.equal(h(old),read(path.join(base,'media.json')).sha256);
 const img='sha256:30b342957d879e868024616c5b83e73f947e2c3ba8fef649966558dde0a5cc22';
 const dest=path.join(edition,'comparison');fs.mkdirSync(dest,{recursive:true});
 const movie='Compare-4.7-5.0.mp4';
 if(!fs.existsSync(path.join(dest,movie))){
  const args=['run','--rm','--name','mag-class5-reel','--pull=never','--network','none','--read-only','--cpus=3','--memory=1500m','--tmpfs','/tmp:rw,size=192m','-v',root+':/new:ro','-v',base+':/old:ro','-v',dest+':/dest','-w','/dest','--entrypoint','python',img,'-u','-B','/new/Studio/review/comparison.py','/old','/new','/dest/'+movie];
  const r=cp.spawnSync('docker',args,{windowsHide:true,stdio:'inherit'});assert.equal(r.status,0);
 }
 copy(path.join(dest,movie),path.join(root,movie));
}
if(step==='check'){
 const inspect=f=>JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_entries','stream=codec_type,width,height,duration,nb_frames:stream_tags=language:stream_disposition=default:chapter=start_time:format=duration','-of','json',f],{encoding:'utf8'}));
 const manifest={};
 for(let lang of ['EN-FR','FR']){
  const name='Episode-11-V5.0-'+lang+'.mp4', f=path.join(root,name),info=inspect(f);
  assert.equal(Number(info.format.duration),1800);assert.equal(info.chapters.length,15);
  assert.equal(Number(info.streams[0].nb_frames),43200);
  assert.equal(info.streams[0].height,1080);assert.equal(info.streams[0].width,1920);
  for(let kind of ['audio','subtitle'])assert.deepEqual(info.streams.filter(x=>x.codec_type===kind).map(x=>x.tags.language),lang==='FR'?['fra','eng']:['eng','fra']);
  assert.equal(info.streams.filter(x=>x.codec_type==='audio'&&x.disposition.default)[0].tags.language,lang==='FR'?'fra':'eng');
  manifest[name]={sha256:h(f),bytes:fs.statSync(f).size,chapters:info.chapters.length,frames:info.streams[0].nb_frames,duration:info.format.duration}
 }
 const compare=path.join(root,'Compare-4.7-5.0.mp4');
 manifest[path.basename(compare)]={duration:inspect(compare).format.duration,sha256:h(compare)};
 fs.writeFileSync(path.join(studio,'master-report.json'),JSON.stringify(manifest,null,2));
 console.log(manifest)
}
