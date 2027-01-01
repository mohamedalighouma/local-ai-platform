'use strict'
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert')
const parent=path.resolve(__dirname,'..','..')
const author=JSON.parse(fs.readFileSync(path.join(__dirname,'author.json'),'utf8')).displayName
const id=k=>'M'+String(k).padStart(4,'0')
function prepare(first,last,write=false){
 assert(Number.isInteger(first)&&Number.isInteger(last)&&first>=201&&last<=1000&&first<=last)
 const run=id(first)+'-'+id(last),n=last-first+1,k=4*n,t=2*n
 const dest=path.join(parent,'Motion-Studio-V5-'+run+'-Credited')
 let a={}
 for(let file of ['plates.py','animate.py','narration.py','speech.cjs','setup.cjs','audit.cjs','review.cjs','finish.cjs','render.cjs','scan.cjs','scenes.cjs','previews.cjs','author.json']){
  let s=fs.readFileSync(path.join(__dirname,file),'utf8')
  switch(file){
   case 'speech.cjs':s=s.replace('.slice(50,200)', '.slice('+(first-1)+','+last+')').replace('xs.length===150','xs.length==='+n).replace('===51+j','==='+first+'+j');break
   case 'review.cjs':s=s.replace('051–200',id(first)+'–'+id(last)).replace(/try\{require\('\.\/collection.cjs'\).*$/m,'');break
   case 'audit.cjs':s=s.replaceAll('videos.length===600','videos.length==='+k).replace('Production-600.csv','Production-'+k+'.csv');break
   case 'scan.cjs':s=s.replace('count===600','count==='+k).replace('COMPLETE 600','COMPLETE '+k);break
   case 'scenes.cjs':s=s.replaceAll('===600','==='+k);break
   case 'render.cjs':s=s.replaceAll('M0051-',id(first)+'-').replace('ids.length,600','ids.length,'+k).replace("+'/600'","+'/"+k+"'").replace('total!==600','total!=='+k);break
   case 'finish.cjs':
    s=s.replace('M0051–M0200',id(first)+'–'+id(last)).replaceAll('Index-150-', 'Index-'+n+'-').replaceAll('Checks-600.', 'Checks-'+k+'.')
     .replace('150 lessons',n+' lessons').replace('length===307','length==='+(t+7)).replace('audioDecoded:600,playbackSamples:1200','audioDecoded:'+k+',playbackSamples:'+2*k)
     .replace(/(n|m|stats\.verified)===600/g,'$1==='+k).replace(/(stats\.(narrations|english|french|layoutV|layoutH)|rows\.length)===300/g,'$1==='+t)
    break
  }
  s=s.replaceAll('051-200-',run+'-')
  if(file.endsWith('.cjs'))new (require('node:vm').Script)(s,{filename:file})
  a[file]=s
 }
 assert(a['plates.py'].split("'"+author+"'").length===3&&!/devops engineer/i.test(a['plates.py']))
 assert(a['render.cjs'].includes('artist='+author)&&a['render.cjs'].includes('description='+author))
 assert(a['finish.cjs'].includes('stats.maxSec===300')&&a['finish.cjs'].includes('n==='+k+'&&m==='+k))
 assert(a['speech.cjs'].includes('.slice('+(first-1)+','+last+')'))
 if(write){
  fs.mkdirSync(dest)
  for(const name of ['Studio','QA','Output','Build','Audio'])fs.mkdirSync(path.join(dest,name))
  for(const [name,content] of Object.entries(a))fs.writeFileSync(path.join(dest,'Studio',name),content,{flag:'wx'})
 }
 console.log(JSON.stringify({run,author,files:k,write}))
}
if(process.argv.length===2){for(let [f,l] of [[201,201],[201,250],[251,400],[951,1000]])prepare(f,l)}
else {assert(process.argv.length===4);prepare(Number(process.argv[2]),Number(process.argv[3]),true)}
