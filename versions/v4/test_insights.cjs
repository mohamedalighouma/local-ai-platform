// Run with Node 18+ in the studio folder. No dependencies or network required.
'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const text=fs.readFileSync(path.join(__dirname,'Insights.html'),'utf8'),js=text.split('<script>')[1].split('</script>')[0];
const elements={},document={getElementById(id){return elements[id]??={hidden:false,value:'',innerHTML:'',textContent:'',setAttribute(k,v){this[k]=v},replaceChildren(...args){this.value=String(args[0].value)}}}};
function Option(label,value){this.value=value;this.label=label}
const context={document,Option};
vm.runInNewContext(js+'\nObject.assign(this,{csv,summary,validateRun,showRun,ideas,synthetic,template,update,results})',context);
const {csv,summary,validateRun,showRun,ideas,synthetic,template,update,results}=context;
const $=document.getElementById;
const compact='slot,window_days,views,watch_hours\n';
function near(n,x){assert.ok(Math.abs(n-x)<1e-8, n+' != '+x)}
assert.equal(csv('\uFEFF'+compact+'tutorial-1,7,10,1')[0].format,'tutorial');
assert.equal(csv(compact+'short-1,7,0,0')[0].rate,null);
assert.equal(csv('slot;window_days;views;watch_hours;topic\na;28;40;1,5;"A ""quoted"" text"')[0].topic,'A "quoted" text');
const bad=[
 'a,7,5,0\na,7,6,0','a,8,2,1','a,28,-1,1','a,7,1.3,1','linkedin-1,7,2,1','a,7,0,1','"a,7,3,2','a,7,1','a,7,Inf,3','a,7,1,1,3'
];
for(const item of bad) assert.throws(()=>csv(compact+item));
for(const [extra,data] of [
 ['video_id','a,7,2,1,abcdefghijk\nb,28,8,3,abcdefghijk'],
 ['video_id','a,7,2,1,abcdefghijk\na,28,8,3,zbcdefghijk'],
 ['format','a,7,2,1,short\na,28,8,3,tutorial'],
 ['sample','a,7,2,1,synthetic\nb,7,1,1,'],
 ['ctr_pct','a,7,2,1,101'],['engaged_views','a,7,3,1,4'],['slot','a,7,2,1,3'],['duration_sec','a,7,1,1,0']
])assert.throws(()=>csv(compact.trim()+','+extra+'\n'+data));
const rows=csv(compact.trim()+',ads_eur,premium_eur,retention30_pct,duration_sec,impressions,ctr_pct\n' +
 'tutorial-1,7,100,10,1,0,60,720,1000,1\n'+
 'tutorial-2,7,300,30,3,2,80,720,3000,5\n'+
 'tutorial-3,7,100,5,0,,50,1800,,');
let a=summary(rows);
near(a.watch,45);near(a.views,500);near(a.ret.value,70);near(a.ctr.value,4);near(a.earnings.value,15);near(a.avg.value,42);
assert.equal(a.earnings.n,2);
assert.equal(rows[2].rate,null);
const short=csv(compact.trim()+',engaged_views,ads_eur,premium_eur,duration_sec\nshort-1,7,2000,2,1000,2,0,120')[0];
near(short.rate,2);assert.equal(short.avg_pct,null);
const all=csv(synthetic),group=all.filter(x=>x.format==='tutorial'&&x.age===7);
assert.equal(ideas(group).get(group[0]).tag,'Test the first 30 seconds');
assert.equal(ideas(group).get(group[3]).tag,'Test the packaging');
assert.equal(ideas(group.slice(0,3)).get(group[0]).tag,'Collect more data');
$('aud').onclick();$('example').onclick();
assert.equal(($('outcomes').innerHTML.match(/<tr><td>/g)||[]).length,5);
assert.ok($('outcomes').innerHTML.includes('Production return'));
assert.equal($('format').value,'tutorial');
assert.equal($('source').textContent.startsWith('Synthetic'),true);
const previous=$('outcomes').innerHTML;assert.throws(()=>update('broken','bad.csv'));assert.equal(previous,$('outcomes').innerHTML);
$('filter').value='configmap';results();assert.equal(($('outcomes').innerHTML.match(/<tr><td>/g)||[]).length,1);
$('filter').value='';$('age').value='28';$('age').onchange();assert.equal(($('outcomes').innerHTML.match(/<tr><td>/g)||[]).length,1);
update(compact+'<svg onload=alert(1)>,7,1,1','safe.csv');
assert.equal($('outcomes').innerHTML.includes('<svg'),false);$('clear').onclick();assert.equal($('outcomes').innerHTML,'');
const run={schema:'studio4.benchmark.v1',name:'Test',platform:'Local',fps:12,duration_s:200,stages_s:{speech:21,align:11,render:153,finish:14},bytes:{free:10000000000,reserve:1000000000,master:2300000,workspace:89000000},checks:{decode:true,evidence:true,fail:false},scenes:Array.from({length:10},(_,i)=>({id:i+1,name:'<img onerror=alert(1)>',kind:'code',seconds:20,frames:240,render_s:i}))};
showRun(run,true);assert.ok($('bench').innerHTML.includes('2 / 3'));assert.equal($('bench').innerHTML.includes('<img'),false);
for(const change of [{fps:24},{scenes:[]},{checks:{decode:1}},{duration_s:2000},{schema:'other'},{bytes:{}}])assert.throws(()=>validateRun({...run,...change}));
if(process.argv[2]){showRun(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),true);console.log('Real report accepted.')}
console.log('Dashboard checks passed. CSV compatibility, 18 invalid imports, coverage, weighted rates, window isolation, editorial tests, escaped output and production totals verified.');
