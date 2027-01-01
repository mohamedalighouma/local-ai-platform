// Read-only observer of an already launched batch. No autostart, lifecycle actions or retries.
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process'),assert=require('node:assert/strict');
const root=__dirname, log=path.join(root,'logs','resource-samples.ndjson');
const pid=Number(process.argv[2]);
assert(Number.isSafeInteger(pid)&&pid>1);
const deadline=Date.now()+4*3600000;
const probe="import json,os,pathlib;P=pathlib.Path;args=P('/proc/1/cmdline').read_bytes().split(bytes(1));assert b'/studio/batch.py' in args;id=args[args.index(b'/studio/batch.py')+1].decode();assert id in [str(i).zfill(2) for i in range(1,11)];mem=P('/sys/fs/cgroup');fs=os.statvfs('/tmp');print(json.dumps(dict(id=id,peak=int((mem/'memory.peak').read_text()),current=int((mem/'memory.current').read_text()),tmp_used=fs.f_frsize*(fs.f_blocks-fs.f_bfree))))";
function bytes(dir){
 let n=0;if(!fs.existsSync(dir))return 0;
 for(const f of fs.readdirSync(dir,{withFileTypes:true})){
  const file=path.join(dir,f.name);
  if(f.isFile())n+=fs.statSync(file).size;
  if(f.isDirectory()&&!f.isSymbolicLink())n+=bytes(file);
 }return n
}
function capture(){
 const row=JSON.parse(cp.execFileSync('docker',['exec','mag-class4-studio','python','-B','-c',probe],{timeout:8000,encoding:'utf8',windowsHide:true,stdio:['ignore','pipe','ignore']}));
 assert(/^(0[1-9]|10)$/.test(row.id));
 const {bavail,bsize}=fs.statfsSync(root,{bigint:true});
 return {utc:new Date().toISOString(),...row,work:bytes(path.join(root,'jobs',row.id)),ram_free:os.freemem(),drive_free:Number(bavail*bsize)}
}
function main(){
 let misses=0;
 function sample(){
  if(Date.now()>deadline||misses>=5)return;
  try{process.kill(pid,0)}catch{return}
  try{const row=capture();fs.appendFileSync(log,JSON.stringify(row)+'\n');misses=0}
  catch{misses++}
  setTimeout(sample,25000)
 }sample()
}
if(require.main===module)main()

