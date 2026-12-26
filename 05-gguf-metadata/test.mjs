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

const { fixtureGGUF, inspectGGUF } = env;

test("three text fields, no tensors, nonzero view offset", () => {
  const source = fixtureGGUF();
  const data = new Uint8Array(source.length + 8);
  data.set(source, 5);
  const result = inspectGGUF(data.subarray(5, 5 + source.length));
  assert.equal(result.version, 3);
  assert.equal(result.tensors, 0);
  assert.equal(result.count, 3);
  assert.equal(result.fields[2].value, "Orbit");
});

test("every cut is rejected, with precise diagnostics for the final byte", () => {
  const b = fixtureGGUF();
  for (let i = 0; i < b.length; i++) assert.throws(() => inspectGGUF(b.subarray(0,i)), /short/);
  assert.throws(() => inspectGGUF(b.slice(0,-1)), e =>
    e.offset === b.length-1 && e.partial.fields.length === 2 && e.needed === 5 && e.left === 4);
});

test("invalid header, unsupported type and caps", () => {
  const b = fixtureGGUF();
  for (const [at, value, reason] of [[0,0,/magic/],[4,2,/version/],[8,1,/limit/],
      [16,9,/limit/],[24,65,/limit/],[32,0,/key/],[44,1,/type/],[48,129,/limit/],
      [b.length - 6,1,/limit/]]) {
    const bad = b.slice();
    bad[at] = value;
    assert.throws(() => inspectGGUF(bad), reason);
  }
  assert.throws(() => inspectGGUF(new Uint8Array(4097)), /size/);
  assert.throws(() => inspectGGUF(Uint8Array.from([...b, 0])), /extra/);
});

test("UTF-8 length is measured in bytes and invalid UTF-8 is rejected", () => {
  const b = fixtureGGUF();
  b.set(new TextEncoder().encode("Orbé"), b.length - 5);
  assert.equal(inspectGGUF(b).fields[2].value, "Orbé");
  b[b.length - 1] = 255;
  assert.throws(() => inspectGGUF(b), { name: "TypeError" });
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
      const n=fixtureGGUF().length;
      const at=[n-1,null,n-13,n-2][get("choices").children.indexOf(button)];
      if(at!==null) {
        assert.ok(english.includes("byte "+at));
        assert.ok(german.includes("Byte "+at));
      }
      assert.ok(german.includes("12-gguf-comparator/index.html?lang=de"));
      assert.ok(english.includes("12-gguf-comparator/index.html?lang=en"));
      assert.equal(button["aria-pressed"], "true");
      assert.doesNotMatch(english + german, /undefined|NaN|\[object Object\]/);
    }
  }
});
