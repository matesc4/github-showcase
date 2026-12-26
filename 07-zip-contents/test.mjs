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

const {sampleZip, compareZip, storedEntries, crc32} = env;

test("known CRC-32 check value", () => {
  assert.equal(crc32(new TextEncoder().encode("123456789")), 0xcbf43926);
});

test("valid CRCs do not rule out extras, changes, omissions or duplicates", () => {
  for (const [id, expected] of ["extra","changed","missing","duplicate","match"].entries()) {
    const report = compareZip(sampleZip(id));
    assert.deepEqual(Array.from(report, x => x.status).filter(x => x !== "match"),
      id === 4 ? [] : [expected]);
  }
  assert.equal(compareZip(sampleZip(4)).length, 2);
});

test("changed byte without new CRC is rejected before comparison", () => {
  const bad = sampleZip(4);
  bad[30 + "dot.txt".length] ^= 1;
  assert.throws(() => storedEntries(bad), /crc/);
});

test("wrong names, compression, size and damaged directory are unsupported", () => {
  for (const offset of [30, 8, 18, 0, -22, -6]) {
    const bytes = sampleZip(4);
    bytes[offset < 0 ? bytes.length + offset : offset] ^= 1;
    assert.throws(() => storedEntries(bytes), /layout/);
  }
  assert.throws(() => storedEntries(new Uint8Array(4097)), /layout/);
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
