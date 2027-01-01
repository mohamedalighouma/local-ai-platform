const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert')
const parent=path.resolve(__dirname,'..','..')
const folders=['Motion-Studio-V5-M0051-M0200-Credited']
const output=path.join(parent,'On-Call-Lab-Credited.html'),mark='<!-- On-Call Lab credit collection / 2027 -->'
const start='<script id="catalog" type="application/json">',end='</script>'
let body='',all={rows:[],counts:{total:0,en:0,fr:0,h:0,v:0},when:new Date().toISOString()}
for(let folder of folders){
 body=fs.readFileSync(path.join(parent,folder,'Review.html'),'utf8')
 let a=body.indexOf(start),b=body.indexOf(end,a)
 assert(a>0&&b>a)
 let data=JSON.parse(body.slice(a+start.length,b))
 for(let k in all.counts)all.counts[k]+=data.counts[k]
 for(let x of data.rows){
  for(let lg of ['en','fr']){
   const y=x[lg]
   if(y.srt)y.srt=folder+'/'+y.srt
   for(let m of ['h','v'])if(y[m])y[m].url=folder+'/'+y[m].url
  }
  all.rows.push(x)
 }
}
assert(all.rows.length===150 && all.rows.every((x,j)=>+x.id.slice(1)===j+51))
assert(all.counts.total===all.rows.reduce((a,b)=>a+b.ready,0))
if(fs.existsSync(output)&&!fs.readFileSync(output,'utf8').includes(mark))throw Error('Different index present')
let a=body.indexOf(start),b=body.indexOf(end,a)
const buf=JSON.stringify(all).replaceAll('<','\\u003c')
body=(body.slice(0,a+start.length)+buf+body.slice(b)).replace('<div class="kicker">Motion Studio V5.0</div>','<div class="kicker" style="text-transform:none">Mohamed Ali Ghouma</div>')
let tmp=output+'.'+process.pid+'.tmp'
fs.writeFileSync(tmp,body+'\n'+mark+'\n',{flag:'wx'})
fs.renameSync(tmp,output)
if(require.main===module)console.log(all.counts)
