'use strict';
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),assert=require('node:assert/strict');
const {hash}=require('./gate.cjs'),pins=require('./pins.json');
module.exports=function ensure(root){
 for(let [name,p] of Object.entries(pins.files)){
  const file=path.join(root,'models',name);
  fs.mkdirSync(path.dirname(file),{recursive:true});
  if(fs.existsSync(file)){assert.equal(hash(file),p.sha256,'Model changed '+name);continue}
  let part=file+'.part';
  console.log('Getting pinned Supertonic 3 asset',name);
  cp.execFileSync('curl.exe',['--proto','=https','--proto-redir','=https','--retry','4','--retry-delay','10','--connect-timeout','20','--max-time','1900','-fsSL','--output',part,'https://huggingface.co/Supertone/supertonic-3/resolve/'+pins.revision+'/'+name],{stdio:'inherit',windowsHide:true});
  assert.equal(fs.statSync(part).size,p.size,'Size mismatch '+name);
  assert.equal(hash(part),p.sha256,'Digest mismatch '+name);fs.renameSync(part,file)
 }
}
