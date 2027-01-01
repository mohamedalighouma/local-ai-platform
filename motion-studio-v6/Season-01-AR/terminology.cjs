'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {compile,order}=require('./compile.cjs');
const tech=/\b(?:pods?|nodes?|containers?|deployments?|cluster|Kubernetes|K8s|Ollama|vLLM|kagent|n8n|LangGraph|Backstage|GitOps|Argo CD|Helm|Git|Prometheus|Alertmanager|HolmesGPT|RBAC|ServiceAccount|ConfigMap|A2A|MCP|GPU|CPU|API|LLM|URL|AI|SLO|CrashLoopBackOff|CI|CD|read-only|workflows?|runtimes?|agents?|dashboards?|logs?|events?|restarts?|memory|readiness|tokens?|pipelines?|context|prompts?|latency|throughput|webhook|idempotency)\b/gi;
let seen=0,total=0,cues=0,questions=new Set();
for(const id of order){
 const src=fs.readFileSync(path.join(__dirname,'source',id+'.txt'),'utf8').trim().split(/\r?\n/);
 const script=compile(id),after=[];
 for(const ch of script){
  after.push([ch.title,ch.topic,ch.question,ch.correct,ch.other,ch.why].join(' '));
  questions.add(ch.question);
  for(const l of ch.lines){
   after.push(l.text+' '+l.clue);
   if(l.clue==='QUIZ')cues++;
   if(/[a-z]/i.test(l.text))seen++;
  }
 }
 for(const [i,s] of src.entries()){
  for(const t of s.match(tech)||[]){
   if(id==='12'&&i===80&&t==='prompt') continue; // "very prompt" is ordinary English here.
   const word=t.toLowerCase().replace(/s$/,'');
   const target=after[i].toLowerCase().replaceAll('read only','read-only');
   assert(target.includes(word),id+':'+(i+1)+' missing '+t);
   total++;
  }
 }
}
assert.equal(questions.size,120);
assert.equal(cues,120);
console.log('120 distinct questions. '+seen+' spoken lines with English terminology. '+total+' key term occurrences checked against English scene rows.');
