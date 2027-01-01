// Check the unpacked V4 studio without executing project scripts or making any network request.
'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const entries=JSON.parse(fs.readFileSync(path.join(__dirname,'package-sha256.json'),'utf8'));
const prefix='exports/One-Wrong-Port/';
assert(entries[prefix+'One-Wrong-Port-EN-FR.mp4']==='8a9295af54ba06e246ef4efb94240b85201b7ef5f5e4a24ae2d13d93a69b95c7');
assert(entries['Watch.html']&&entries['briefs/research.json']&&entries['engine.lock.json']);
for(const [f,digest] of Object.entries(entries)){
 assert(!path.isAbsolute(f)&&!f.split(/[\\/]/).includes('..'));
 let src=path.join(__dirname,f);
 if(f==='planning/730-Hour-Calendar.csv'&&!fs.existsSync(src))src=path.resolve(__dirname,'../View-Plan-2027/730-Hour-Calendar.csv');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(src)).digest('hex'),digest,'Changed file '+f)
}
console.log('Verified '+Object.keys(entries).length+' files including calendar, player and release.');
