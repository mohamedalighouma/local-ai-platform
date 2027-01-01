'use strict';
// Run pending assemblies within the same studio lock as all normal pipeline stages.
const fs=require('node:fs'),path=require('node:path');
const mod=require('./episode.cjs');
async function prepare(input){
  const s=mod.resolve(input);
  const work=path.resolve('work',s.name);
  const pending=path.join(work,'out');
  if(fs.existsSync(s.dest))return {s,folder:s.dest,finished:true};
  if(fs.existsSync(path.join(work,'assembled.ok')))return {s,folder:pending,finished:false};
  fs.mkdirSync(work);
  await mod.assemble(s,pending,work);
  fs.writeFileSync(path.join(work,'assembled.ok'),JSON.stringify(s.identity),{flag:'wx'});
  return {s,folder:pending,finished:false};
}
module.exports={prepare};
