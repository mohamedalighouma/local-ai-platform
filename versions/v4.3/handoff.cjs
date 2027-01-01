// Release index builder. Uses only verified local exports and completed Windows timing receipts.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=__dirname, EXP=path.join(root,'exports'), LOG=path.join(root,'logs'), DEL=path.join(root,'delivery');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const dig=d=>crypto.createHash('sha256').update(d).digest('hex');
const hash=f=>dig(fs.readFileSync(f));
const json=x=>Buffer.from(JSON.stringify(x));
function safe(file,b){
 if(fs.existsSync(file)){assert.equal(hash(file),dig(b));return}
 fs.writeFileSync(file,b,{flag:'wx'})
}
function aggregate(id){
 assert(/^(0[1-9]|10)$/.test(id));
 const folder=path.join(EXP,id),movie=id+'-EN-FR.mp4',record=read(path.join(folder,'seal.json'));
 const get=f=>read(path.join(folder,f));
 const media=get('media.json'),work=get('benchmark.json'),info=get('course.json'),qa=get('qa.json');
 const receipts=fs.readdirSync(LOG).filter(p=>p.startsWith(id+'-')&&p.endsWith('.json')).sort().map(p=>read(path.join(LOG,p))).filter(i=>['build','recover','finish'].includes(i.action));
 const done=receipts.filter(t=>t.exit===0&&t.movie===media.sha256).sort((a,b)=>a.started.localeCompare(b.started));
 assert(done.length>0,'Missing Windows completion log');
 const timing=done[0];
 assert.equal(timing.id,id);assert.equal(media.full_decode,'pass');assert.equal(media.seconds,1800);assert.equal(media.frames,21600);
 assert.equal(media.chapters,10);assert.equal(media.scenes,80);assert.equal(media.quiz_count,10);
 assert.deepEqual(media.audio,['eng','fra']);assert.deepEqual(media.subtitles,['eng','fra']);
 assert.equal(info.slot,'class-2027-01-'+id);
 assert.equal(work.slot,info.slot);
 assert.equal(media.sha256,record.files[movie]);
 assert.equal(qa.motion_sample_delta.length,80);
 const files={};
 for(const [key,h] of Object.entries(record.files)){
  assert.equal(path.basename(key),key);
  const x=fs.readFileSync(path.join(folder,key));assert.equal(dig(x),h,'changed release '+key);
  if(key!==movie)files[key]=x.toString('base64')
 }
 files['seal.json']=fs.readFileSync(path.join(folder,'seal.json')).toString('base64');
 const transfer= {id,movie,size:fs.statSync(path.join(folder,movie)).size,sha256:media.sha256,timing,receipts,files};
 return transfer
}
function main(){
 let [task,...ids]=process.argv.slice(2);assert(ids.length);
 for(let id of ids){
  const payload=aggregate(id);
  const d=path.join(DEL,id);
  const f=path.join(EXP,id,payload.movie);
  if(task==='audit'){console.log(id,payload.size,payload.timing.host_seconds,payload.sha256);continue}
  assert(['pack','clear'].includes(task));
  const size=3750000;payload.slices=[];
  if(task==='pack')fs.mkdirSync(d,{recursive:true});
  const fd=fs.openSync(f,'r');
  try{
   for(let i=0,pos=0;pos<payload.size;i++,pos+=size){
    let buf=Buffer.alloc(Math.min(size,payload.size-pos));
    assert.equal(fs.readSync(fd,buf,0,buf.length,pos),buf.length);
    let name='part-'+String(i).padStart(3,'0')+'.b64',dst=path.join(d,name);
    let item={name,size:buf.length,sha256:dig(buf)};
    payload.slices.push(item);
    const v=buf.toString('base64');
    if(task==='pack')safe(dst,v);
    else if(fs.existsSync(dst)){assert.equal(hash(dst),dig(v),'unknown scratch file');fs.unlinkSync(dst)}
   }
  }finally{fs.closeSync(fd)}
  const target=path.join(d,'manifest.b64'),doc=json(payload).toString('base64');
  if(task==='pack')safe(target,doc);
  else if(fs.existsSync(target)){assert.equal(hash(target),dig(doc));fs.unlinkSync(target)}
  console.log(id,task,payload.size,payload.slices.length,payload.sha256)
 }
}
if(require.main===module)main()
module.exports={aggregate}

