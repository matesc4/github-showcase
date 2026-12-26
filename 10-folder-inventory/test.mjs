import { fixtureScripts } from "../test-support/fixture-scripts.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
const [core, ui] = fixtureScripts(html, ['<script id="core">','<script>']);

// Run the same functions as the offline page, including its in-memory fixtures.
const env = { atob, TextEncoder, TextDecoder, URLSearchParams, Uint8Array };
runInNewContext(core, env);

const { inventory, sampleFolder } = env;

test("skip the back link without following the target", () => {
  const entries = sampleFolder(0);
  Object.defineProperty(entries[1].entries[1], "target", { get() { throw Error("followed"); } });
  const r = inventory(entries, 4);
  assert.equal(r.visits,4);
  assert.equal(r.files,2);
  assert.equal(r.bytes,12);
  assert.equal(r.skipped,1);
  assert.equal(r.complete,true);
});

test("inaccessible subfolder means partial results, siblings still count", () => {
  const entries = sampleFolder(1);
  entries.push({name:"X", kind:"file", bytes:3});
  const r = inventory(entries);
  assert.equal(r.files,2);
  assert.equal(r.bytes,8);
  assert.equal(r.complete,false);
  assert.equal(r.log[1].code,"denied");
});

test("budget applies inside one directory without reading later entries", () => {
  const entries = sampleFolder(2);
  Object.defineProperty(entries, "2", { get() { throw Error("read too far"); } });
  const r = inventory(entries,2);
  assert.equal(r.files,2);
  assert.equal(r.visits,2);
  assert.equal(r.complete,false);
  assert.equal(r.log.at(-1).code,"limit");
});

test("exact fit, empty input, zero budget, invalid budget and unknown types", () => {
  assert.equal(inventory(sampleFolder(3),2).complete,true);
  assert.equal(inventory([],0).complete,true);
  assert.equal(inventory(sampleFolder(0),0).complete,false);
  assert.equal(inventory(sampleFolder(0),2).complete,false);
  assert.equal(inventory([{kind:"other",name:"X"}]).complete,false);
  for (const limit of [-1,1.5,501,Infinity]) assert.throws(() => inventory([],limit),/limit/);
});


test("offline interface in English and German", () => {
  function element() {
    return {
      children: [],
      appendChild(item) { this.children.push(item); },
      setAttribute(key, value) { this[key] = value; }
    };
  }
  for (const search of ["", "?lang=de", "?lang=en"]) {
    const ids = new Map([...html.matchAll(/ id="([^"]+)"/g)].map(m => [m[1], element()]));
    const get = id => ids.get(id);
    const document = { documentElement: {}, createElement: element, getElementById: get };
    const history = {replaceState(state,title,url) { this.url = url; }};
    const context = { ...env, document, history, location: { search, hash:"#result" } };
    runInNewContext(core + "\n" + ui, context);
    assert.equal(document.documentElement.lang, search === "?lang=de" ? "de" : "en");
    assert.ok(get("choices").children.length > 1);
    for (const button of get("choices").children) {
      button.onclick();
      get("en").onclick();
      assert.equal(history.url, "?lang=en#result");
      const english = get("output").innerHTML;
      get("de").onclick();
      assert.equal(history.url, "?lang=de#result");
      const german = get("output").innerHTML;
      assert.notEqual(english, german);
      assert.equal(button["aria-pressed"], "true");
      assert.doesNotMatch(english + german, /undefined|NaN|\[object Object\]/);
    }
  }
});
