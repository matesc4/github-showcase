import { fixtureScripts } from "../test-support/fixture-scripts.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";
import C from "./core.js";

const compare=(l,r)=>C.compare(C.parse(l),C.parse(r));
const scenario=n=>{const {left,right}=C.scenario(n);return compare(left,right)};
test("ordering and external quantization label do not change either group",()=>{
 const r=scenario("same");
 for(const g of [r.tokenizer,r.template]){assert.equal(g.status,"match");assert.equal(g.left,g.right);assert.deepEqual(g.differences,[]);}
});
test("isolated chat template difference",()=>{
 const r=scenario("changed-template");assert.equal(r.tokenizer.status,"match");assert.equal(r.template.status,"different");
 assert.deepEqual(r.template.differences,[{key:"tokenizer.chat_template",status:"different"}]);assert.notEqual(r.template.left,r.template.right);
});
test("token order changes tokenizer only",()=>{
 const r=scenario("changed-tokenizer");assert.equal(r.tokenizer.status,"different");assert.equal(r.template.status,"match");
 assert.equal(r.tokenizer.differences[0].key,"tokenizer.ggml.tokens");
});
test("missing is not an empty template or equal",()=>{
 const r=scenario("missing-template");assert.equal(r.template.status,"missing-right");assert.equal(r.template.right,null);
 assert.equal(compare(C.fixture({template:null}),C.fixture({template:""})).template.status,"missing-left");
 assert.equal(compare(C.fixture({template:null}),C.fixture({template:null})).template.status,"absent-both");
});
test("absent tokenizer metadata never counts as match",()=>{
 const missing=C.fixture({omitTokenizer:true});
 assert.equal(compare(missing,missing).tokenizer.status,"absent-both");
 assert.equal(compare(missing,C.fixture()).tokenizer.status,"missing-left");
});
test("every metadata truncation fails even if selected fields were read",()=>{
 const x=C.fixture({reverse:true});
 for(let i=0;i<x.length;i++)assert.throws(()=>C.parse(x.subarray(0,i)),/short/);
 assert.throws(()=>scenario("truncated"),/short/);
});
test("v2 little-endian and nonzero offset work; unknown version and magic fail",()=>{
 const x=C.fixture(), y=new Uint8Array(x.length+17);y.set(x,7);
 y[7+4]=2;assert.equal(C.parse(y.subarray(7,7+x.length)).version,2);
 y[7+4]=1;assert.throws(()=>C.parse(y.subarray(7,7+x.length)),/version/);
 y[7]=0;assert.throws(()=>C.parse(y.subarray(7,7+x.length)),/magic/);
});
test("64-bit count and length caps checked before conversion",()=>{
 const x=C.fixture(), set=(at,v)=>new DataView(x.buffer).setBigUint64(at,v,true);
 set(16,2n**63n);assert.throws(()=>C.parse(x),/limit/);
 set(16,1n);set(24,2n**63n);assert.throws(()=>C.parse(x),/limit/);
});
test("prefix cap and unknown metadata type",()=>{
 assert.throws(()=>C.parse(new Uint8Array(C.LIMIT.bytes+1)),/limit/);
 const x=C.fixture();new DataView(x.buffer).setUint32(24+8+"general.name".length,99,true);
 assert.throws(()=>C.parse(x),/type/);
});
test("duplicate key rejected even in unrelated metadata",()=>{
 const x=C.fixture();const body=x.subarray(24), first=8+"general.name".length+4+8+"Fiction-Q4".length;
 const y=new Uint8Array(x.length+first);y.set(x);y.set(body.subarray(0,first),x.length);
 new DataView(y.buffer).setBigUint64(16,5n,true);
 assert.throws(()=>C.parse(y),/duplicate/);
});
test("invalid UTF-8 rejected, multibyte tokenizer changes detected",()=>{
 const x=C.fixture();x[x.length-1]=255;assert.throws(()=>C.parse(x),TypeError);
 assert.equal(compare(C.fixture({tokens:["é"]}),C.fixture({tokens:["e"]})).tokenizer.status,"different");
});
test("array count cap checked before iterations",()=>{
 const x=C.fixture(),a=C.parse(x).groups.tokenizer.get("tokenizer.ggml.tokens");
 const at=a.byteOffset-x.byteOffset+8+"tokenizer.ggml.tokens".length+4+4;
 new DataView(x.buffer).setBigUint64(at,BigInt(C.LIMIT.items+1),true);
 assert.throws(()=>C.parse(x),/limit/);
});
test("tensor data not validated; trailing bytes ignored by metadata-only reader",()=>{
 const x=C.fixture(),y=new Uint8Array(x.length+64);y.set(x);y.fill(255,x.length);
 new DataView(y.buffer).setBigUint64(8,999n,true);
 assert.equal(compare(x,y).tokenizer.status,"match");
 assert.equal(C.parse(y).bytesRead,x.length);
});
test("CLI compares synthetic files, reports missing and refuses truncation",()=>{
 const dir=mkdtempSync(join(tmpdir(),"gguf-demo-"));
 try {
  const {left,right}=C.scenario("missing-template"),a=join(dir,"left.gguf"),b=join(dir,"right.gguf");
  writeFileSync(a,left);writeFileSync(b,right);
  const cli=fileURLToPath(new URL("./compare.mjs",import.meta.url));
  let p=spawnSync(process.execPath,[cli,a,b],{encoding:"utf8"});
  assert.equal(p.status,0,p.stderr);assert.equal(JSON.parse(p.stdout).template.status,"missing-right");
  writeFileSync(b,right.subarray(0,right.length-1));p=spawnSync(process.execPath,[cli,a,b],{encoding:"utf8"});
  assert.equal(p.status,1);assert.equal(p.stdout,"");assert.match(p.stderr,/Comparison stopped/);
 }finally{rmSync(dir,{recursive:true,force:true});}
});
test("offline page renders and every option works in English and German",()=>{
 const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
 const core=readFileSync(new URL("./core.js",import.meta.url),"utf8");
 const [external,ui]=fixtureScripts(html, ['<script src="core.js">','<script>']);
 assert.equal(external,"");
 function element(){return{children:[],textContent:"",appendChild(v){this.children.push(v)},replaceChildren(){this.children=[]},setAttribute(k,v){this[k]=v}};}
 function contents(e){return [e.textContent,...e.children.flatMap(contents)];}
 for(const search of ["?lang=de","?lang=en",""]){
  const ids=new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element()]));
  const get=id=>ids.get(id), document={documentElement:{},getElementById:get,createElement:element};
  const history = {replaceState(state,title,url) { this.url = url; }};
  const context={document,history,location:{search,hash:"#result"},TextEncoder,TextDecoder,Uint8Array,DataView,URLSearchParams};
  runInNewContext(core+"\n"+ui,context);
  assert.equal(document.documentElement.lang,search==="?lang=de"?"de":"en");
  for(let i=0;i<5;i++){
   get("choices").children[i].onclick();get("de").onclick();
   assert.equal(history.url, "?lang=de#result");
   assert.equal(get("choices").children[i]["aria-pressed"],"true");
   const de=contents(get("output")).join(" ");get("en").onclick();
   assert.equal(history.url, "?lang=en#result");
   const en=contents(get("output")).join(" ");
   assert.notEqual(en,de);assert.doesNotMatch(en+de,/undefined|NaN|\[object Object\]/);
   if(i===4){assert.match(en,/Comparison stopped/);assert.match(de,/Vergleich abgebrochen/);}
   else assert.match(en,/Tokenizer metadata.*Chat template/);
  }
 }
});


// Explicit encoded fixtures for type handling and group boundaries.
function packed(n,width=4){const b=new Uint8Array(width),d=new DataView(b.buffer);if(width===4)d.setUint32(0,n,true);else d.setBigUint64(0,BigInt(n),true);return b;}
function concat(...xs){const b=new Uint8Array(xs.reduce((n,x)=>n+x.length,0));let at=0;for(const x of xs){b.set(x,at);at+=x.length;}return b;}
function rawString(s){const b=new TextEncoder().encode(s);return concat(packed(b.length,8),b);}
function rawPrefix(entries){
 return concat(new TextEncoder().encode("GGUF"),packed(3),packed(0,8),packed(entries.length,8),
  ...entries.map(([key,type,value])=>concat(rawString(key),packed(type),value)));
}
test("named template variants belong exclusively to the chat-template group",()=>{
 const a=rawPrefix([["tokenizer.chat_template.tools",8,rawString("one")],["tokenizer.ggml.bos_token_id",4,packed(0)]]);
 const b=rawPrefix([["tokenizer.chat_template.tools",8,rawString("two")],["tokenizer.ggml.bos_token_id",4,packed(0)]]);
 const r=compare(a,b);assert.equal(r.template.status,"different");assert.equal(r.tokenizer.status,"match");
 assert.deepEqual(r.template.differences,[{key:"tokenizer.chat_template.tools",status:"different"}]);
});
test("typed byte comparison distinguishes scalar types even with same numeric value",()=>{
 const left=rawPrefix([["tokenizer.ggml.id",0,Uint8Array.of(0)]]);
 const right=rawPrefix([["tokenizer.ggml.id",4,packed(0)]]);
 assert.equal(compare(left,right).tokenizer.status,"different");
});
test("strict boolean scalar and array validation",()=>{
 const p=v=>rawPrefix([["tokenizer.ggml.flag",7,Uint8Array.of(v)]]);
 assert.equal(compare(p(0),p(1)).tokenizer.status,"different");assert.throws(()=>C.parse(p(2)),/bool/);
 const arr=v=>rawPrefix([["tokenizer.ggml.flags",9,concat(packed(7),packed(2,8),Uint8Array.of(0,v))]]);
 assert.doesNotThrow(()=>C.parse(arr(1)));assert.throws(()=>C.parse(arr(2)),/bool/);
});
test("unknown array type rejected even at zero count; nested bounds enforced",()=>{
 assert.throws(()=>C.parse(rawPrefix([["tokenizer.ggml.items",9,concat(packed(99),packed(0,8))]])),/type/);
 let value=concat(packed(8),packed(1,8),rawString("toy"));
 for(let i=0;i<3;i++)value=concat(packed(9),packed(1,8),value);
 assert.doesNotThrow(()=>C.parse(rawPrefix([["tokenizer.ggml.items",9,value]])));
 const tooDeep=concat(packed(9),packed(1,8),value);
 assert.throws(()=>C.parse(rawPrefix([["tokenizer.ggml.items",9,tooDeep]])),/nested array/);
});
test("array item budget is cumulative across metadata entries",()=>{
 const v=concat(packed(0),packed(1000001,8),new Uint8Array(1000001));
 const prefix=rawPrefix([["general.one",9,v],["general.two",9,v]]);
 assert.throws(()=>C.parse(prefix),/limit/);
});

test("versioned display checksum stays stable for the toy example",()=>{
 const r=scenario("changed-template");
 assert.equal(r.scheme,"gguf-metadata-v1/fnv1a32");
 assert.equal(r.tokenizer.left,"04e6f477");assert.equal(r.template.left,"d9dd40fb");assert.equal(r.template.right,"2b75401f");
});

test("CLI rejects a directory and, on Linux, a named pipe without blocking",()=>{
 const dir=mkdtempSync(join(tmpdir(),"gguf-file-type-"));
 try{
  const valid=join(dir,"valid.gguf");writeFileSync(valid,C.fixture());
  const cli=fileURLToPath(new URL("./compare.mjs",import.meta.url));
  function rejects(path){
   const r=spawnSync(process.execPath,[cli,path,valid],{encoding:"utf8",timeout:3000});
   assert.ifError(r.error);assert.equal(r.status,1);assert.match(r.stderr,/not a regular file/);
   assert.equal(r.stdout,"");
  }
  rejects(dir);
  if(process.platform==="linux"){
   const pipe=join(dir,"fixture.fifo");
   const made=spawnSync("mkfifo",[pipe],{encoding:"utf8",timeout:3000});
   assert.ifError(made.error);assert.equal(made.status,0,made.stderr);
   rejects(pipe);
  }
 }finally{rmSync(dir,{recursive:true,force:true});}
});

test("colliding display checksums do not produce a false metadata match",()=>{
 const a=C.fixture({template:"fabb7c1a"}),b=C.fixture({template:"bb3c719f"});
 const r=compare(a,b).template;
 assert.equal(r.left,"4ab1a688");assert.equal(r.right,r.left);
 assert.equal(r.status,"different");
});

test("strict CLI distinguishes changes, missing keys, input errors and usage",()=>{
 const dir=mkdtempSync(join(tmpdir(),"strict-"));
 try {
  const cli=fileURLToPath(new URL("./compare.mjs",import.meta.url));
  const a=join(dir,"a.gguf"), b=join(dir,"b.gguf");
  const run=(...args)=>spawnSync(process.execPath,[cli,...args],{encoding:"utf8",timeout:5000});
  assert.equal(run("--strict",a).status,2);
  assert.equal(run("--strict",a,b).status,1);
  for(const [name,code] of [["same",0],["changed-template",3],["changed-tokenizer",3],["missing-template",4],["truncated",1]]){
   const {left,right}=C.scenario(name);
   writeFileSync(a,left);writeFileSync(b,right);
   const strict=run("--strict",a,b), normal=run(a,b);
   assert.equal(strict.status,code,name);
   assert.equal(normal.status,code===1?1:0);
   assert.equal(strict.stdout,normal.stdout);
  }
  writeFileSync(a,C.fixture({template:null}));writeFileSync(b,C.fixture({template:null}));
  assert.equal(run("--strict",a,b).status,4);
  writeFileSync(a,C.fixture());
  writeFileSync(b,rawPrefix([["tokenizer.ggml.model",8,rawString("other")],["tokenizer.chat_template",8,rawString("changed")]]));
  assert.equal(run("--strict",a,b).status,4);
 }finally{rmSync(dir,{recursive:true,force:true});}
});
