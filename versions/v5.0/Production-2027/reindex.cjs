'use strict';
// Read only programme metadata and movie headers. Render a local, searchable catalogue.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
process.chdir(__dirname);
const K='../../../Kubernetes-Motion-2027/',Y=K+'youtube/state/',A='../../';
const read=p=>fs.readFileSync(p,'utf8').replace(/^\uFEFF/,'');
const get=p=>JSON.parse(read(p));
function duration(p){
 const f=fs.openSync(p,'r'),N=fs.fstatSync(f).size;
 const block=(pos,n)=>{let b=Buffer.alloc(n);assert.equal(fs.readSync(f,b,0,n,pos),n);return b};
 const seek=(tag,pos,end)=>{
  while(pos+8<=end){
   const b=block(pos,8),n=b.readUInt32BE();let w=8,L=n;
   if(n===1){w=16;L=Number(block(pos+8,8).readBigUInt64BE())}
   if(!n)L=end-pos;
   assert(L>=w&&L+pos<=end,p);
   if(b.toString('ascii',4,8)===tag)return [pos+w,pos+L];
   pos+=L;
  }
  throw Error('Missing header '+p);
 };
 try{
 const [mv]=seek('mvhd',...seek('moov',0,N)),b=block(mv,32),big=b[0]===1;
 return Math.round(1000*(big?Number(b.readBigUInt64BE(24)):b.readUInt32BE(16))/b.readUInt32BE(big?20:12));
 }finally{fs.closeSync(f)}
}
const rows=[];
function add(group,title,ms,lang,source,links,meta={}){
 assert(title&&ms>0&&links.length);
 for(const [label,p] of links)if(!fs.existsSync(p))throw Error('Missing '+p);
 rows.push({group,title,ms,lang,source,links,...meta});
}
const plans=read(A+'View-Plan-2027/Existing-video-duration.csv').trim().split(/\r?\n/).slice(1);
const plan=new Map(plans.filter(s=>/^(short|tutorial)-/.test(s)).map(s=>{let parts=s.split(',');return [parts[0],{ms:Number(parts.at(-2)),original:parts.at(-1)==='protected original'}]}));
assert.equal(plan.size,417);
for(const r of get(Y+'rhythm-calendar.json')){
 const value=plan.get(r.id);assert(value&&/^(short|tutorial)-[0-9-]+$/.test(r.id));
 const master=Y+'rhythm-media/'+r.id+'.mp4';
 const chosen=value.original?Y+'media/'+r.id+'.mp4':master;
 const ms=duration(chosen);assert(Math.abs(ms-value.ms)<=1,r.id);
 const alt=value.original?duration(master):null;
 const links=[['open',chosen]];if(alt)links.push(['alt',master]);
 add(r.kind,r.title,ms,'EN','Kubernetes · YouTube',links,{alt,date:r.date,slot:r.id});
}
for(const r of get(K+'motion/copy.json')){
 assert(/^[a-zA-Z0-9_-]+$/.test(r.id));
 const f=K+'motion/'+r.id+'.mp4';
 add('social',r.title,duration(f),'EN','Kubernetes · LinkedIn',[['open',f]],{date:r.date,slot:r.id});
}
assert.equal(rows.length,677);assert.equal(rows.filter(r=>r.group==='tutorial'&&r.ms<300000).length,50);
assert.equal(rows.filter(r=>r.group==='tutorial'&&(r.alt||r.ms)<300000).length,51);
assert.equal(rows.filter(r=>r.alt).length,8);
const sum=x=>x.reduce((s,r)=>s+r.ms,0);
for(let group of ['social','short','tutorial']){const a=rows.filter(x=>x.group===group);console.log(group,a.length,sum(a),Math.min(...a.map(x=>x.ms)),Math.max(...a.map(x=>x.ms)))}
console.log('Campaign total ms',sum(rows));
rows.sort((a,b)=>a.date.localeCompare(b.date));
const extra=[];
for(let i=1;i<=10;i++){
 const n=String(i).padStart(2,'0'),f=A+'Motion-Studio-v4.3/exports/'+n+'/',p=f+n+'-EN-FR.mp4';
 const links=[['open',p]];
 if(i===1)links.unshift(['V4.7',A+'Motion-Studio-v4.7/Watch.html']);
 add('episode',get(f+'course.json').name,duration(p),'EN + FR',i===1?'V4.3 / V4.7':'V4.3',links,{ep:i});
}
add('episode','Stop a Release Before the First Failed Request',duration('../Premiere/Episode-11-V5.0-EN-FR.mp4'),'EN + FR','V5.0',[['EN','../Premiere/Watch.html'],['FR','../Premiere/Watch.html#fr']].map(([l,p])=>[l,p.split('#')[0]]),{ep:11});
const lang13=['EN','FR'].filter(l=>fs.existsSync('exports/013/13-Master-'+l+'.json'));
if(lang13.length){
 let p='exports/013/';
 const both=lang13.length===2;
 add('episode','Valid JSON, Wrong Release',duration(p+'13-Master-EN.mp4'),'EN + FR','V5.0',both?[['EN',p+'Watch.html'],['FR',p+'Watch.html']]:[['EN',p+'13-Master-EN.mp4']],{ep:13});
}
for(const [g,t,f] of [['LinkedIn','Would you ship a free cart?',11],['Short','Would you ship a free cart?',11],['Mini','Why HTTP 200 can hide a bad release',11],['Preview','Two identical filenames',13]]){
 const links=['EN','FR'].map(l=>[l,'exports/0'+f+'/'+f+'-'+g+'-'+l+'.mp4']);
 const ms=duration(links[0][1]);assert.equal(ms,duration(links[1][1]));
 add('cut',t,ms,'EN + FR','V5.0 · '+g,links,{ep:f});
}
for(let [dir,title,file] of [['v3','The Blue Checkout','output/Blue-Checkout-EN-FR.mp4'],['v4','One Wrong Port','exports/One-Wrong-Port/One-Wrong-Port-EN-FR.mp4']]){
 const loc=A+'Motion-Studio-'+dir+'/';
 add('pilot',title,duration(loc+file),'EN + FR',dir.toUpperCase(),[['open',loc+'Watch.html']]);
}
for(const x of rows)for(const l of x.links)if(l[0]==='FR'&&l[1].endsWith('Watch.html'))l[1]+='#fr';
assert.equal(rows.length,695);
for(let s of plans.filter(s=>s.startsWith('byte-'))){
 const m=s.match(/^byte-(\d+),[^,]+,(.+),byte,(\d+),/);assert(m);
 rows.push({group:'pilot',source:'Byte '+m[1],title:m[2].replace(/^"|"$/g,''),ms:+m[3],lang:'EN + FR',private:true,links:[]});
}
rows.push({group:'pilot',source:'ConfigMap',title:'ConfigMap Detective',ms:148000,lang:'EN + FR',links:[]});
assert.equal(rows.length,703);
for(const r of rows.filter(r=>r.group==='tutorial'&&r.ms>=300000)){
 const base='exports/Under5/'+r.slot;
 const meta=get(base+'.json');
 assert(meta.decode==='pass'&&meta.tempo>=1&&meta.tempo<=1.01);
 const p=base+'.mp4';
 r.under5=duration(p);assert(r.under5<300000);
 r.links.push(['< 5 min',p]);
}
assert.equal(rows.filter(r=>r.group==='tutorial'&&(r.under5||r.ms)<300000).length,52);
const data=JSON.stringify(rows),portable=JSON.stringify(rows.map(({links,...r})=>r));
const h=Buffer.from(portable).toString('base64');
fs.writeFileSync('inventory.txt',h);
console.log('Index',rows.length,'rows, no path data in portable version.',require('crypto').createHash('sha256').update(portable).digest('hex'));
if(fs.existsSync('Full.template')){
 const tpl=read('Full.template');
 const s=tpl.replace('@@ROWS@@',()=>data.replaceAll('<','\\u003c'));
 fs.writeFileSync('Shelf.tmp',s);fs.renameSync('Shelf.tmp','Shelf.html');
}
