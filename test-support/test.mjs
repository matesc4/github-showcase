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

test("kind lab routes shared links only to its two guides and keeps a manual fallback",()=>{
  const html = readFileSync(new URL("../11-incident-triage/kind-lab/index.html", import.meta.url), "utf8");
  const [script] = fixtureScripts(html, ["<script>"]);
  const base = "https://github.com/matesc4/github-showcase/blob/main/11-incident-triage/kind-lab/";
  const links = new Map(Array.from(html.matchAll(/<a id="(de|en)"[^>]* href="([^"]+)"/g),
    m=>[m[1], {href:m[2]}]));
  for (const [search, language, expected] of [
    ["?lang=auto","de-AT","README.md"], ["?lang=auto","de","README.md"],
    ["?lang=auto","fr","README.en.md"], ["?lang=en","de-DE","README.en.md"],
    ["?lang=de","en","README.md"], ["?lang=auto&url=https://example.org","en","README.en.md"],
    ["?lang=https://example.org","en",null], ["","de",null]
  ]) {
    const destinations = [];
    runInNewContext(script, {
      document:{getElementById:id=>links.get(id)}, URLSearchParams, navigator:{language},
      location:{search, replace:href=>destinations.push(href)}
    });
    assert.deepEqual(destinations, expected ? [base+expected] : []);
  }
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
    // Keep element state across language changes, including the selected GitOps phase.
    const element = () => ({
      style:{}, setAttribute(key, value){this[key]=value;},
      replaceChildren(...children){this.children=children;}
    });
    const ids = new Map(Array.from(html.matchAll(/\bid="([^"]+)"/g), m=>[m[1],element()]));
    const measurements = element();
    const phases = Array.from(html.matchAll(/<button\b[^>]*\bdata-step="(\d+)"/g), m=>({
      ...element(), dataset:{step:m[1]}
    }));
    assert.equal(phases.length, 5);
    const document = {
      documentElement:{}, getElementById:id=>ids.get(id),
      createElement:element, createTextNode:textContent=>({textContent}),
      querySelector:selector=>selector==="[data-measurements]" ? measurements : null,
      querySelectorAll:selector=>({
        "[data-page]":[demo], "[data-lang]":[toggle], "[data-step]":phases
      }[selector] || [])
    };
    runInNewContext(script, {
      document, URLSearchParams, navigator:{language},
      location:{hostname:"matesc4.github.io",search,hash:""}, history:{replaceState(){}}
    });
    assert.equal(document.documentElement.lang, expected);
    assert.equal(demo.href, "example/index.html?lang="+expected);
    assert.equal(measurements.href, "Messung.html?lang="+expected);
    assert.equal(ids.get("live").textContent, "blue");
    phases[2].onclick();
    assert.equal(ids.get("live").textContent, "violet");
    toggle.onclick();
    assert.equal(document.documentElement.lang, toggle.dataset.lang);
    assert.equal(demo.href, "example/index.html?lang="+toggle.dataset.lang);
    assert.equal(measurements.href, "Messung.html?lang="+toggle.dataset.lang);
    assert.equal(phases[2]["aria-pressed"], "true");
    assert.equal(ids.get("fault").style.display, "inline");
    assert.equal(ids.get("graphTitle").textContent,
      toggle.dataset.lang==="de" ? "G2 · Manuelle Änderung" : "G2 · Manual change");
    phases[3].onclick();
    assert.equal(ids.get("live").textContent, "green");
    assert.equal(ids.get("fault").style.display, "none");
  }
});
