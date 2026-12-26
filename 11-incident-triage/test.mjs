import { fixtureScripts } from "../test-support/fixture-scripts.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
const [core,ui]=fixtureScripts(html, ['<script id="core">','<script id="ui">']);
const env={};
runInNewContext(core,env);
const {fixtures,assess}=env;
const all=fixtures();
const get=id=>all.find(s=>s.id===id);
const plain=value=>JSON.parse(JSON.stringify(value));
test("six original scenarios have the expected conservative conclusions",()=>{
  assert.deepEqual(plain(all.map(s=>assess(s).finding)),["oom","readiness","name","denied","unknown","conflict"]);
});
test("CrashLoopBackOff alone cannot determine the reason; old conflicting record excluded",()=>{
  const s=get("restart"), outcome=assess(s);
  assert.deepEqual(plain(outcome.used),["E1","E2"]);
  assert.equal(outcome.rows[2].status,"stale");
  assert.equal(assess({...s,evidence:[s.evidence[0]]}).finding,"unknown");
});
test("all necessary observations required, no inference from a single symptom",()=>{
  for (const id of ["restart","rollout","dns","access"]) {
    const s=get(id), expected=assess(s).finding;
    for(const ev of assess(s).used) {
      assert.notEqual(assess({...s,evidence:s.evidence.filter(e=>e.id!==ev)}).finding,expected);
    }
  }
});
test("same-scope five-minute evidence belongs in window; six minutes is stale",()=>{
  const s=get("restart"), modified=age=>({...s,evidence:[s.evidence[0],{...s.evidence[1],age}]});
  assert.equal(assess(modified(5)).finding,"oom");
  assert.equal(assess(modified(6)).finding,"unknown");
});
test("another resource's fresh observation does not determine target's diagnosis",()=>{
  const r=assess(get("stale"));
  assert.equal(r.finding,"unknown");
  assert.deepEqual(plain(r.rows.map(x=>x.status)),["relevant","stale","different"]);
  assert.equal(r.used.length,0);
});
test("conflicting observations fail closed, regardless of iteration order",()=>{
  const s=get("conflict");
  assert.equal(assess({...s,evidence:[...s.evidence].reverse()}).finding,"conflict");
  const r=assess(s);
  assert.deepEqual(plain(r.rows.map(x=>x.status)),["relevant","conflict","conflict"]);
  assert.equal(r.used.length,0);
});
test("multiple different findings without a conflicting field remain ambiguous",()=>{
  const s=get("restart"), x=get("dns");
  const result=assess({...s,evidence:[...s.evidence,...x.evidence.map(e=>({...e,id:"dns-"+e.id}))]});
  assert.equal(result.finding,"ambiguous");
  assert.equal(result.used.length,0);
});
test("duplicate evidence IDs and invalid ages reject malformed snapshots",()=>{
  const s=get("access"), original=s.evidence[0];
  for(const age of [-1,1.2,NaN,Infinity,"1"]) assert.throws(()=>assess({...s,evidence:[{...original,age}]}),{name:"TypeError"});
  assert.throws(()=>assess({...s,evidence:[original,original]}),{name:"TypeError"});
});
test("identical duplicate observations do not create a false conflict",()=>{
  const s=get("access");
  assert.equal(assess({...s,evidence:[...s.evidence,{...s.evidence[1],id:"copy"}]}).finding,"denied");
});
test("assessment does not mutate supplied snapshot",()=>{
  const s=get("dns");
  const old=JSON.stringify(s);
  assess(s);
  assert.equal(JSON.stringify(s),old);
});
test("offline page renders all scenarios in both languages and keeps selection",()=>{
  function element(){return{children:[],appendChild(item){this.children.push(item);},setAttribute(key,value){this[key]=value;}};}
  for(const search of ["","?lang=en","?lang=de"]){
    const ids=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element()]));
    const getId=id=>ids.get(id);
    const document={documentElement:{},createElement:element,getElementById:getId};
    const history = {replaceState(state,title,url) { this.url = url; }};
    runInNewContext(core+"\n"+ui,{document,history,location:{search,hash:"#result"},URLSearchParams});
    assert.equal(document.documentElement.lang,search==="?lang=de"?"de":"en");
    assert.equal(getId("choices").children.length,6);
    for(const button of getId("choices").children){
      button.onclick();
      getId("en").onclick();
      assert.equal(history.url, "?lang=en#result");
      const en=getId("output").innerHTML;
      getId("de").onclick();
      assert.equal(history.url, "?lang=de#result");
      const de=getId("output").innerHTML;
      assert.notEqual(en,de);
      assert.equal(en.includes("kind-lab/README.en.md"),button.id==="case-1");
      assert.equal(de.includes("kind-lab/README.md"),button.id==="case-1");
      assert.equal(button["aria-pressed"],true);
      assert.match(en,/Evidence-based finding/);
      assert.match(de,/Beleggestützte Einschätzung/);
      assert.doesNotMatch(en+de,/undefined|NaN|\[object Object\]/);
    }
    assert.equal(getId("back").href,"../index.html?lang=de");
  }
});


test("escape helper preserves untrusted text without emitting markup or attributes",()=>{
 const element=()=>({children:[],appendChild(v){this.children.push(v)},setAttribute(k,v){this[k]=v}});
 const ids=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element()]));
 const document={documentElement:{},getElementById:id=>ids.get(id),createElement:element};
 const ctx={document,location:{search:"?lang=en"},URLSearchParams};
 runInNewContext(core+"\n"+ui,ctx);
 const probe="<img src=x onerror='demo()'> & \"";
 assert.equal(runInNewContext("esc",ctx)(probe),"&lt;img src=x onerror=&#39;demo()&#39;&gt; &amp; &quot;");
});
