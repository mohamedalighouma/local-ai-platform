'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const catalog=require('./season.json'),order=Object.keys(catalog).sort();
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const rows=(folder,id)=>fs.readFileSync(path.join(__dirname,folder,id+'.txt'),'utf8').replace(/^\uFEFF/,'').split(/\r?\n/).map(x=>x.trim()).filter(Boolean);
const norm=txt=>txt.replaceAll('مدينة كلاستر','Cluster City').replaceAll('الـ read only','الـ read-only').replaceAll('بصلاحية read only','بصلاحية read-only').replaceAll('أضف سياقا لكل ادعاء','أضف context لكل استنتاج').replaceAll('بين نسختين ويعرض التغييرات مع قليل من السياق المحيط بها','بين اثنين من الـ versions ويعرض التغييرات مع الـ context المحيط بها').replace(/([\u0621-\u064a])(?=[A-Za-z])/gu,'$1 ').replace(/([a-zA-Z])(?=[\u0621-\u064a])/gu,'$1 ').replace(/\s+/g,' ').trim();
const cut=s=>s.split('|').map(norm);
function compile(id){
 const src=rows('source',id),loc=rows('dialogs',id);
 assert.equal(src.length,200);assert.equal(loc.length,200,id+': length');
 const chapters=[];
 for(let i=0;i<200;i++){
  const msg=id+':'+(i+1),en=src[i].split('|').map(s=>s.trim());
  if(i%25===0){
   const parts=cut(loc[i].slice(1));
   assert(src[i].startsWith('#')&&loc[i].startsWith('#')&&parts.length===6&&parts.every(Boolean),msg);
   let [title,topic,question,correct,other,why]=parts;
   assert(correct!==other&&question.length<=145&&correct.length<=85&&other.length<=85,msg);
   chapters.push({...catalog[id],title,topic,question,correct,other,why,lines:[]});
  }else{
   const [role,mood,original,originalClue='']=en,parts=cut(loc[i]);
   const [text,clue='']=parts;
   assert(parts.length<=2&&!loc[i].startsWith('#')&&text&&text.length<285&&/^(Sol|Pip|Luma|Rin)$/.test(role),msg);
   assert((clue==='QUIZ')===(originalClue==='QUIZ'),msg+' question');
   if (!!clue!==!!originalClue)throw Error(msg+' clue '+originalClue+' != '+clue);
   chapters.at(-1).lines.push({id:role,mood,text,clue,original,originalClue});
  }
 }
 for(const ch of chapters){
  assert(ch.lines.length===24&&ch.lines.filter(x=>x.clue==='QUIZ').length===1);
  assert(ch.lines.filter(x=>/[\u0621-\u064a]/.test(x.text)).length>=20);
 }
 return chapters;
}
function prepare(id,root){
 const dest=path.join(root,'Module-'+id),from=path.join(root,'..','Season-01','engine');
 assert(!fs.existsSync(path.join(dest,'QA-PASS.json')));
 for(const d of [dest,path.join(dest,'frames'),path.join(dest,'speech'),path.join(dest,'assets')])fs.mkdirSync(d,{recursive:true});
 function install(p,data){
  if(fs.existsSync(p))assert.equal(digest(fs.readFileSync(p)),digest(data),'Different staged file '+p);
  else fs.writeFileSync(p,data,{flag:'wx'})
 }
 install(path.join(dest,'script.json'),JSON.stringify(compile(id),null,1));
 for(let name of fs.readdirSync(path.join(root,'engine'))){
  if(name==='sea.cjs')continue;
  const source=id==='03'&&name==='action.cjs'?'sea.cjs':name;
  install(path.join(dest,name),fs.readFileSync(path.join(root,'engine',source)));
 }
 for(let name of ['opening.mp4','tide.mp3','reef.mp3','assets/score.mp3','assets/fx.mp3']){
  const a=path.join(from,name),b=path.join(dest,name);
  if(!fs.existsSync(b))fs.copyFileSync(a,b,fs.constants.COPYFILE_EXCL);
  assert.equal(digest(fs.readFileSync(a)),digest(fs.readFileSync(b)));
 }
 return dest
}
module.exports={compile,prepare,catalog,order,digest};
if(require.main===module){
 for(let id of order){
  const script=compile(id),lines=script.flatMap(c=>c.lines);
  console.log(id,lines.length,lines.filter(l=>/[a-zA-Z]/.test(l.text)).length,'lines with English terms',digest(JSON.stringify(script)).slice(0,12));
 }
}
