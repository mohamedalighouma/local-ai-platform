const fs=require('fs'),p=require('path'),cp=require('child_process'),crypto=require('crypto')
process.chdir(p.resolve(__dirname,'..'))
let lang=process.argv[2],f=process.argv[3],stem='QA/preview-'+lang
if(!['EN','FR'].includes(lang))throw Error(lang)
if(!fs.existsSync(f))throw Error(f)
let fd=fs.openSync(stem+'.log','a')
cp.execFileSync('ffmpeg',['-hide_banner','-v','error','-nostdin','-y','-threads','2','-i',f,'-filter_threads','1','-vf','scale=iw*2/3:ih*2/3:flags=lanczos','-crf','24','-preset','veryfast','-threads','3','-c:v','libx264','-c:a','aac','-b:a','80k','-movflags','+faststart',stem+'.mp4'],{stdio:['ignore',fd,fd]})
fs.closeSync(fd)
const b=fs.readFileSync(stem+'.mp4'),size=690000
let parts=0
for(let n=0;n<b.length;n+=size)fs.writeFileSync(stem+'-'+(parts++)+'.txt',b.subarray(n,n+size).toString('base64'))
const info={parts,bytes:b.length,hash:crypto.createHash('sha256').update(b).digest('hex')}
fs.writeFileSync(stem+'.json',JSON.stringify(info))
console.log(info)
