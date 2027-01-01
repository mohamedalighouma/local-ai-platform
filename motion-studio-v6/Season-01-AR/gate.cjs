'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {order}=require('./compile.cjs');
const eng=order.filter(x=>x!=='03');
const special={
 "script.json":"934e6e56e3ff6bae045bf9eb6949090f68eb7e5f6efa0307a80e9a78eb996f07",
 "QA.md":"6696846d5816481fe7bb769c7ac7f62141f0a042da139d5ce340d9aac6b3e7fd",
 "player.html":"20f6c148f52ab916393a95b08317eb1b0b9107a26fa5135165ae13d562c6b1c6",
 "mix.m4a":"8b7145124058035c4137cd0565bb064ccc3ed219a55f90d86e417eb622f02d32",
 "episode.js":"c77917090d42c9524864057d7fd99c70eb5ee4818f2692eaa8934f5f2e35e9dc",
 "opening.mp4":"148078cfa98cb02ddeafe17ed8b8e16989169783b10e294258d87ed15353c33f",
 "Module-03.en.srt":"7e7d89b3e48c4719ab74e4466b6d1e9acdd744ba267e489f0d0c7424da438752"
};
function hash(file){
 const h=crypto.createHash('sha256'),b=Buffer.alloc(1024*1024),fd=fs.openSync(file,'r');
 try{for(let n;(n=fs.readSync(fd,b))>0;)h.update(b.subarray(0,n))}finally{fs.closeSync(fd)}
 return h.digest('hex')
}
function ready(q,locked){
 return !locked&&q?.stage==='complete'&&Array.isArray(q.completed)&&JSON.stringify(q.completed)===JSON.stringify(eng)&&JSON.stringify(q.order)===JSON.stringify(eng);
}
function report(proof,id,lang){
 const label='Module-'+id+(lang==='ara'?'-AR':'');
 assert(proof.id===id&&proof.pass===true&&proof.duration===1800&&proof.fullDecode===true&&proof.frames===21900&&proof.quizCount===8&&proof.language===lang,'Incomplete proof '+label);
 assert(proof.interaction.ok&&proof.interaction.quizzes===8&&proof.interaction.practice===3&&proof.interaction.score==='8 / 8'&&proof.dialogue.lines===192&&proof.captions>=201&&proof.dimensions.join('x')==='1920x1080','Bad media QA '+label);
 if(lang==='ara')assert(proof.dialogueTextMatched===true);
 for(let f of [label+'.mp4',label+(lang==='ara'?'.ar.srt':'.en.srt'),'episode.js','mix.m4a','player.html','script.json','Review.jpg','opening.mp4','Transcript.md'])assert(proof.files[f]?.size>0,'Missing proof '+f);
}
function checkFile(folder,id,lang){
 const dir=path.join(folder,'Module-'+id),p=JSON.parse(fs.readFileSync(path.join(dir,'QA-PASS.json')));
 report(p,id,lang);
 for(let [f,meta] of Object.entries(p.files)){
  assert(path.basename(f)===f);let file=path.join(dir,f);
  assert.equal(fs.statSync(file).size,meta.size,'Size changed '+file);
  assert.equal(hash(file),meta.sha256,'Digest changed '+file);
 }
 return p;
}
function specialOK(folder){
 for(let [f,expected] of Object.entries(special))assert.equal(hash(path.join(folder,f)),expected,'Special 03 changed '+f);
 return true
}
module.exports={hash,ready,checkFile,report,specialOK,eng}
