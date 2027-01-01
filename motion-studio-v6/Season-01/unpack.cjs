const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),z=require('node:zlib');
process.chdir(__dirname);
const payload=Buffer.from(fs.readFileSync('sources.b64','utf8'),'base64');
if(crypto.createHash('sha256').update(payload).digest('hex')!=='617674a21ce138224757ebbb267f9f0c4867a706a13cfa2add96fa0ab390a0c7')throw Error('Transfer mismatch');
const entries=JSON.parse(z.gunzipSync(payload));
if(fs.existsSync('season.lock'))throw Error('A worker is present');
for(let [n,v] of Object.entries(entries)){
 if(!/^(?:(?:catalog|engine)\/)?[\w.-]+\.(?:py|cjs|txt|cmd|json|html|md)$/.test(n))throw Error('Invalid entry');
 if(n.endsWith('.cmd'))v=v.replaceAll('\n','\r\n');
 if(fs.existsSync(n)){
  const norm=s=>s.replace(/^\uFEFF/,'').replace(/\r/g,'').trimEnd();
  if(norm(fs.readFileSync(n,'utf8'))!==norm(v))throw Error('Conflict '+n);
 }else fs.writeFileSync(n,v,{flag:'wx'})
}
console.log('Sources verified',Object.keys(entries).length);
