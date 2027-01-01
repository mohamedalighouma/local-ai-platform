'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),z=require('node:zlib'),assert=require('node:assert/strict');
process.chdir(__dirname);
assert.equal(path.basename(__dirname),'Season-01-AR');
assert(!fs.existsSync('arabic.lock'));
const blob=Buffer.from(Array.from({length:3},(_,i)=>fs.readFileSync('part'+i+'.txt','utf8').trim()).join(''),'base64');
assert.equal(crypto.createHash('sha256').update(blob).digest('hex'),'0824e0bfab58c39bdddccbd7a33dffdc737c1a5d38d1991678cc2ff320eb6ae1');
const data=JSON.parse(z.gunzipSync(blob));
for(const [n,s] of Object.entries(data)){
 if(!/^(?:(?:dialogs|engine|source)\/)?[\w.-]+\.(?:cjs|txt|cmd|py|html|ps1|srt|json|md)$/.test(n))throw Error('Rejected '+n);
 if(fs.existsSync(n))assert.equal(fs.readFileSync(n,'utf8'),s,'Refusing to overwrite '+n);
 else {fs.mkdirSync(path.dirname(n),{recursive:true});fs.writeFileSync(n,s,{flag:'wx'})}
}
console.log('Verified',Object.keys(data).length,'files.');
require('./queue.cjs').preflight();
console.log('Script and engine hashes verified');
