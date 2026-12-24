import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {fixtureScripts} from "./fixture-scripts.mjs";

test("exact checked-in script boundaries preserve bodies and order",()=>{
  assert.deepEqual(fixtureScripts('<script id="core">a\n</script><script>b</script>',
    ['<script id="core">','<script>']),["a\n","b"]);
  assert.deepEqual(fixtureScripts("İ<script>İ</script>",["<script>"]),["İ"]);
  assert.deepEqual(fixtureScripts('</main><script src="core.js"></script><script>ui</script>',
    ['<script src="core.js">','<script>']),["","ui"]);
  assert.deepEqual(fixtureScripts('<script id="core">x</script><script id="ui">y</script>',
    ['<script id="core">','<script id="ui">']),["x","y"]);
});
test("unexpected attributes, malformed closures and extra scripts fail closed",()=>{
  for(const markup of [
    '<!--<script>ok</script>-->',
    '<SCRIPT>ok</SCRIPT>',
    '<script type="module">ok</script>',
    '</script><script>ok</script>',
    '<script>ok</script >',
    '<script>missing closing',
    '<script><script>nested</script></script>',
    '<script>ok</script><script>extra</script>',
    '<script>ok</script></SCRIPT>',
    '<script>ok</script><scripture>not a fixture marker</scripture>',
  ]) assert.throws(()=>fixtureScripts(markup,['<script>']));
});

test("gallery supports one shared link while explicit languages keep priority",()=>{
  const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
  const [script] = fixtureScripts(html, ["<script>"]);
  for (const [search, language, expected] of [
    ["?lang=auto","de-AT","de"], ["?lang=auto","de","de"],
    ["?lang=auto","en-GB","en"], ["?lang=auto","fr","en"],
    ["?lang=en","de-DE","en"], ["?lang=de","en","de"], ["","de-CH","en"]
  ]) {
    const demo = {dataset:{page:"example/index.html"}};
    const toggle = {dataset:{lang:expected==="de"?"en":"de"},setAttribute(){}};
    const document = {
      documentElement:{}, getElementById:()=>({}), querySelector:()=>({}),
      querySelectorAll:selector=>({
        "[data-page]":[demo], "[data-lang]":[toggle]
      }[selector] || [])
    };
    runInNewContext(script, {
      document, URLSearchParams, navigator:{language},
      location:{hostname:"matesc4.github.io",search,hash:""}, history:{replaceState(){}}
    });
    assert.equal(document.documentElement.lang, expected);
    assert.equal(demo.href, "example/index.html?lang="+expected);
    toggle.onclick();
    assert.equal(document.documentElement.lang, toggle.dataset.lang);
    assert.equal(demo.href, "example/index.html?lang="+toggle.dataset.lang);
  }
});
