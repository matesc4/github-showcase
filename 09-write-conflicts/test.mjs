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

const {race, writeIfCurrent} = env;

test("either writer can win and the stale draft survives", () => {
  for (const [first, saved, retained] of [["A","Luna","Nova"], ["B","Nova","Luna"]]) {
    const result = race(first);
    assert.equal(result.state.version, 2);
    assert.equal(result.state.title, saved);
    assert.equal(result.pending.title, retained);
    assert.equal(result.pending.base, 1);
    assert.deepEqual(Array.from(result.history, r => r.status), ["saved","conflict"]);
  }
});

test("repeated stale writes cannot change the state", () => {
  const { state, pending } = race("A");
  for (let i=0; i<10; i++) assert.equal(writeIfCurrent(state, pending).state, state);
  assert.ok(writeIfCurrent(state, {base:4, title:"X"}).conflict);
});

test("explicit review uses the latest version", () => {
  const {state,pending,history} = race("A", "review");
  assert.equal(history[2].proposal.base, 2);
  assert.equal(state.title, "Luna + Nova");
  assert.equal(state.version, 3);
  assert.equal(pending, undefined);
});

test("blind writes lose the first edit", () => {
  const result = race("A","blind");
  assert.equal(result.state.title, "Nova");
  assert.equal(result.history[1].status, "overwritten");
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
      const sql=readFileSync(new URL("./cas.py",import.meta.url),"utf8").match(/"([A-Z]+ card SET [^"]+)"/)[1];
      const guarded=get("choices").children.indexOf(button)!==3;
      assert.equal(english.includes(sql),guarded);
      assert.equal(german.includes(sql),guarded);
      assert.equal(button["aria-pressed"], "true");
      assert.doesNotMatch(english + german, /undefined|NaN|\[object Object\]/);
    }
  }
});
