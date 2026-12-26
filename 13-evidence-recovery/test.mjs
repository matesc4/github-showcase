import { fixtureScripts } from "../test-support/fixture-scripts.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, writeFileSync, rmSync, mkdtempSync, unlinkSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";

const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
const [core,ui]=fixtureScripts(html, ['<script id="core">','<script id="ui">']);
const context={};
runInNewContext(core,context);
const {newJob,stopAfterOne,claimDone,reviseInput,removeOutput,corruptOutput,resumeJob,verifyJob}=context;
const statuses=job=>Array.from(verifyJob(job).rows,r=>r.status);

test("interrupted run is partial; independent check sees both absent outputs",()=>{
  const job=stopAfterOne(newJob());
  assert.equal(job.checkpoint,1);
  assert.equal(verifyJob(job).complete,false);
  assert.deepEqual(statuses(job),["verified","missing","missing"]);
});
test("false complete claim changes only the report",()=>{
  const job=stopAfterOne(newJob());
  const before=JSON.stringify(job.outputs);
  claimDone(job);
  assert.equal(job.claim,true);
  assert.equal(JSON.stringify(job.outputs),before);
  assert.equal(verifyJob(job).complete,false);
});
test("resume reuses A, processes B and C, and verifies all results",()=>{
  const job=stopAfterOne(newJob());
  const a=job.outputs.A;
  assert.equal(resumeJob(job).complete,true);
  assert.deepEqual(Array.from(job.writes),["B","C"]);
  assert.strictEqual(job.outputs.A,a);
  assert.equal(job.checkpoint,3);
  assert.equal(job.claim,true);
});
test("a stale source revision invalidates even a plausible result",()=>{
  const job=newJob();resumeJob(job);reviseInput(job);
  assert.deepEqual(statuses(job),["verified","stale","verified"]);
  assert.equal(job.claim,true);
  assert.equal(job.checkpoint,3);
  assert.equal(verifyJob(job).complete,false);
  assert.equal(resumeJob(job).complete,true);
  assert.deepEqual(Array.from(job.writes),["B"]);
  assert.equal(job.outputs.B.revision,"r2");
  assert.equal(job.outputs.B.result,"CEDAR");
});
test("same input text across revisions still needs current evidence",()=>{
  const job=newJob();resumeJob(job);reviseInput(job);reviseInput(job);
  assert.equal(job.items[1].expected,"BIRCH");
  assert.equal(job.outputs.B.result,"BIRCH");
  assert.equal(verifyJob(job).rows[1].status,"stale");
});
test("removing C invalidates a previously complete job",()=>{
  const job=newJob();resumeJob(job);removeOutput(job);
  assert.equal(job.checkpoint,3);
  assert.equal(job.claim,true);
  assert.deepEqual(statuses(job),["verified","verified","missing"]);
  assert.equal(resumeJob(job).complete,true);
  assert.deepEqual(Array.from(job.writes),["C"]);
});
test("matching revision alone cannot certify wrong content",()=>{
  const job=newJob();resumeJob(job);corruptOutput(job);
  assert.deepEqual(statuses(job),["mismatch","verified","verified"]);
  assert.equal(resumeJob(job).complete,true);
  assert.deepEqual(Array.from(job.writes),["A"]);
});
test("resume is idempotent on a verified job",()=>{
  const job=newJob();resumeJob(job);
  const snapshot=JSON.stringify(job.outputs);
  assert.equal(resumeJob(job).complete,true);
  assert.equal(JSON.stringify(job.outputs),snapshot);
  assert.equal(job.writes.length,0);
});
test("combined corruption repairs only the three invalid outputs",()=>{
  const job=newJob();resumeJob(job);corruptOutput(job);reviseInput(job);removeOutput(job);
  assert.deepEqual(statuses(job),["mismatch","stale","missing"]);
  assert.equal(resumeJob(job).complete,true);
  assert.deepEqual(Array.from(job.writes),["A","B","C"]);
});
test("offline interface renders and all actions work in both languages",()=>{
  for(const language of ["en","de"]){
    const elems=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],{setAttribute(k,v){this[k]=v}}]));
    const get=id=>elems.get(id);
    const document={documentElement:{},getElementById:get};
    const history = {replaceState(state,title,url) { this.url = url; }};
    runInNewContext(core+"\n"+ui,{document,history,location:{search:"?lang="+language+"&ref=demo",hash:"#result"},URLSearchParams});
    assert.equal(document.documentElement.lang,language);
    assert.ok(get("verified").textContent.includes("1"));
    get("claim").onclick();assert.ok(get("verified").textContent.includes("1"));
    get("resume").onclick();assert.ok(get("verified").textContent.includes("3"));
    get("change").onclick();assert.ok(get("verified").textContent.includes("2"));
    get("resume").onclick();assert.ok(get("verified").textContent.includes("3"));
    get("remove").onclick();assert.ok(get("verified").textContent.includes("2"));
    get("resume").onclick();
    get("corrupt").onclick();assert.ok(get("verified").textContent.includes("2"));
    get("reset").onclick();assert.ok(get("verified").textContent.includes("1"));
    get("resume").onclick();get("interrupt").onclick();assert.ok(get("verified").textContent.includes("1"));
    get(language==="de"?"en":"de").onclick();
    assert.equal(history.url, "?lang="+(language==="de"?"en":"de")+"&ref=demo#result");
    assert.equal(document.documentElement.lang,language==="en"?"de":"en");
    assert.equal(get("guide").href,language==="en"?"README.md":"README.en.md");
  }
});

test("evidence output is rendered as literal text, never HTML",()=>{
 const elems=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],{
  setAttribute(k,v){this[k]=v},set innerHTML(value){throw new Error("unexpected HTML sink")}
 }]));
 const document={documentElement:{},getElementById:id=>elems.get(id)};
 const c={document,location:{search:"?lang=en",hash:""},URLSearchParams,history:{replaceState(){}}};
 runInNewContext(core+"\n"+ui,c);
 const probe="<img src=x onerror='demo()'>";
 runInNewContext("job.outputs.A.result="+JSON.stringify(probe)+";render()",c);
 assert.ok(elems.get("foundA").textContent.includes(probe));
});

test("fresh processes restore missing, stale and corrupted files despite a completed checkpoint", () => {
  const cwd = mkdtempSync(join(tmpdir(), "recovery-"));
  const worker = fileURLToPath(new URL("./restart-worker.mjs",import.meta.url));
  function run(phase, expected=0) {
    const child = spawnSync(process.execPath,[worker,phase,cwd],{cwd,encoding:"utf8",timeout:5000});
    assert.ifError(child.error);
    assert.equal(child.status,expected,child.stderr);
    return child.stdout && JSON.parse(child.stdout);
  }
  const read = name => JSON.parse(readFileSync(join(cwd,name+".json"),"utf8"));
  try {
    run("stop",75);
    assert.deepEqual(read("A"),{revision:"r1",result:"MAPLE"});
    assert.equal(read("checkpoint").verified,1);
    assert.deepEqual(run("resume"),{before:["verified","missing","missing"],writes:["B","C"],verified:3});
    assert.equal(read("checkpoint").verified,3);
    writeFileSync(join(cwd,"A.json"),JSON.stringify({revision:"r1",result:"WRONG"}));
    writeFileSync(join(cwd,"B.json"),JSON.stringify({revision:"r0",result:"BIRCH"}));
    unlinkSync(join(cwd,"C.json"));
    assert.deepEqual(run("resume"),{before:["mismatch","stale","missing"],writes:["A","B","C"],verified:3});
    assert.deepEqual(["A","B","C"].map(id=>read(id).result),["MAPLE","BIRCH","OAK"]);
    assert.deepEqual(run("resume").writes,[]);
  } finally { rmSync(cwd,{recursive:true,force:true}); }
});
