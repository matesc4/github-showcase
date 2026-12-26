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

const { checkLines, sampleLines } = env;
const codes = input => Array.from(checkLines(input), row => row.code);

test("distinguish syntax and duplicates, accept final line without LF", () => {
  const input = sampleLines(0);
  assert.deepEqual(codes(input), ["ok","syntax","duplicate","ok"]);
  assert.deepEqual(codes(input + "\n"), codes(input));
  assert.deepEqual(Array.from(checkLines(input), x => x.number), [1,2,3,4]);
  assert.deepEqual(codes('1\n{"a"'), ["ok","syntax"]);
});

test("Unicode separators stay inside strings, CRLF and blank lines", () => {
  assert.deepEqual(codes(sampleLines(1)), ["ok","ok"]);
  assert.deepEqual(codes('"\u0085"\r\n\r\ntrue\n'), ["ok","syntax","ok"]);
  assert.deepEqual(codes(''), []);
  assert.deepEqual(codes('\n'), ["syntax"]);
});

test("UTF-8 byte limit inclusive, skip oversized line, cap full input", () => {
  assert.deepEqual(codes(sampleLines(2)), ["ok","long","ok"]);
  assert.deepEqual(codes('"' + "ñ".repeat(15) + '"\r\n'), ["ok"]);
  assert.deepEqual(codes('"' + "ñ".repeat(15) + 'x"'), ["long"]);
  assert.throws(() => checkLines("ñ".repeat(2049)), /size/);
});

test("decoded keys scoped to their object, even in arrays", () => {
  assert.deepEqual(codes(sampleLines(3)), ["ok","duplicate"]);
  assert.deepEqual(codes('[{"z":1},{"z":2}]'), ["ok"]);
  assert.deepEqual(codes('{"a" :[{"x":3}], "a"\t:1}'), ["duplicate"]);
  assert.deepEqual(codes('{"\\\"":1,"\\u0022":2}'), ["duplicate"]);
  assert.deepEqual(codes('{"a":"{}\\\"a\\\":0","b":1}'), ["ok"]);
  assert.deepEqual(codes('{"a":1,"a":2,}'), ["syntax"]);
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
