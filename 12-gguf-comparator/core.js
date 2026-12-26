/* Independent, metadata-only GGUF v2/v3 comparator. No dependencies or network. */
(function (root) {
  "use strict";
  const LIMIT = Object.freeze({bytes: 32 * 1024 * 1024, fields: 4096,
    key: 255, string: 16 * 1024 * 1024, items: 2000000, depth: 4});
  const SCHEME = "gguf-metadata-v1/fnv1a32";
  const encoder = new TextEncoder();
  const decoder = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true});
  const fixed = new Map([[0,1],[1,1],[2,2],[3,2],[4,4],[5,4],[6,4],[7,1],[10,8],[11,8],[12,8]]);
  const groupOf = k => k === "tokenizer.chat_template" || k.startsWith("tokenizer.chat_template.") ? "template" :
    k.startsWith("tokenizer.") ? "tokenizer" : null;
  const fail = code => { throw new Error(code); };
  function parse(bytes) {
    if (!(bytes instanceof Uint8Array)) fail("input");
    if (bytes.length > LIMIT.bytes) fail("limit: metadata prefix");
    const view = new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
    let at = 0, budget = LIMIT.items;
    function take(n) {
      if (!Number.isSafeInteger(n) || n < 0 || n > bytes.length-at) fail("short");
      const start = at; at += n; return bytes.subarray(start,at);
    }
    function u32() { const start = at; take(4); return view.getUint32(start,true); }
    function u64(max) { const start = at; take(8); const n = view.getBigUint64(start,true);
      if (n > BigInt(max)) fail("limit: count or length"); return Number(n); }
    function str(max) { return decoder.decode(take(u64(max))); }
    function known(t) { return fixed.has(t) || t === 8 || t === 9; }
    function skip(t,depth) {
      if (!known(t)) fail("type");
      if (t === 7) { if (take(1)[0] > 1) fail("bool"); return; }
      if (fixed.has(t)) { take(fixed.get(t)); return; }
      if (t === 8) { str(LIMIT.string); return; }
      if (depth >= LIMIT.depth) fail("limit: nested array");
      const kind = u32();
      if (!known(kind)) fail("type");
      const n = u64(budget); budget -= n;
      if (fixed.has(kind) && kind !== 7) { take(n*fixed.get(kind)); return; }
      for(let i=0;i<n;i++) skip(kind, depth+1);
    }
    if (decoder.decode(take(4)) !== "GGUF") fail("magic");
    const version=u32(); if (version !== 2 && version !== 3) fail("version: little-endian v2/v3 only");
    take(8); // tensor count deliberately not interpreted
    const count=u64(LIMIT.fields), seen=new Set(), groups={tokenizer:new Map(),template:new Map()};
    for(let i=0;i<count;i++) {
      const start=at, key=str(LIMIT.key);
      if(!/^[a-z0-9_]+(?:\.[a-z0-9_]+)*$/.test(key)) fail("key");
      if(seen.has(key)) fail("duplicate");
      seen.add(key);
      const kind=u32(); skip(kind,0);
      const group=groupOf(key);
      if(group) groups[group].set(key,bytes.subarray(start,at));
    }
    return {version, count, groups, bytesRead:at};
  }
  function keys(m) { return [...m.keys()].sort(); }
  function fingerprint(group,m) {
    if (!m.size) return null;
    let h=0x811c9dc5;
    const add=b=>{for(const x of b) h=Math.imul(h^x,0x01000193)>>>0;};
    add(encoder.encode(SCHEME+":"+group+"\0"));
    for(const k of keys(m)) add(m.get(k));
    return h.toString(16).padStart(8,"0");
  }
  function equal(a,b) { return a.length===b.length && a.every((v,i)=>v===b[i]); }
  function compare(a,b) {
    const out={scheme:SCHEME};
    for(const group of ["tokenizer","template"]) {
      const left=a.groups[group],right=b.groups[group], differences=[];
      for(const key of [...new Set([...keys(left),...keys(right)])].sort()){
        if(!left.has(key)) differences.push({key,status:"missing-left"});
        else if(!right.has(key)) differences.push({key,status:"missing-right"});
        else if(!equal(left.get(key),right.get(key))) differences.push({key,status:"different"});
      }
      out[group]={status:!left.size&&!right.size?"absent-both":!left.size?"missing-left":
        !right.size?"missing-right":differences.length?"different":"match",
        left:fingerprint(group,left),right:fingerprint(group,right),differences};
    }
    return out;
  }
  function strictExitCode(report) {
    const groups = [report.tokenizer, report.template];
    if (groups.some(g => g.status === "absent-both" ||
        g.differences.some(d => d.status.startsWith("missing-")))) return 4;
    return groups.some(g => g.status !== "match") ? 3 : 0;
  }
  // Toy metadata prefixes only. No tensors, weights or real templates.
  function fixture({label="Q4",tokens=["moon","river"],template="Toy: {{ input }}", reverse=false, omitTokenizer=false}={}) {
    const parts=[], num=(v,n)=>{const a=new Uint8Array(n), d=new DataView(a.buffer);
      if(n===4)d.setUint32(0,v,true);else d.setBigUint64(0,BigInt(v),true); parts.push(a);};
    const str=s=>{const a=encoder.encode(s); num(a.length,8);parts.push(a);};
    const entries=[["general.name",8,"Fiction-"+label]];
    if(!omitTokenizer) entries.push(["tokenizer.ggml.model",8,"fiction"],["tokenizer.ggml.tokens",9,tokens]);
    if(template!==null) entries.push(["tokenizer.chat_template",8,template]);
    if(reverse)entries.reverse();
    parts.push(encoder.encode("GGUF"));num(3,4);num(0,8);num(entries.length,8);
    for(const [key,t,value] of entries){str(key);num(t,4);if(t===8)str(value);else{num(8,4);num(value.length,8);for(const v of value)str(v);}}
    const out=new Uint8Array(parts.reduce((n,a)=>n+a.length,0));let at=0;
    for(const a of parts){out.set(a,at);at+=a.length;}return out;
  }
  function scenario(which) {
    const left=fixture(), opts={label:"Q8",reverse:true};
    const right=which==="changed-template"?fixture({...opts,template:"Other: {{ input }}"}):
      which==="changed-tokenizer"?fixture({...opts,tokens:["river","moon"]}):
      which==="missing-template"?fixture({...opts,template:null}):
      which==="truncated"?fixture(opts).slice(0,-1):fixture(opts);
    return {left,right};
  }
  const api={LIMIT,SCHEME,parse,compare,strictExitCode,fixture,scenario};
  if(typeof module==="object" && module.exports)module.exports=api;
  else root.GGUFComparator=api;
})(typeof globalThis==="object"?globalThis:this);

