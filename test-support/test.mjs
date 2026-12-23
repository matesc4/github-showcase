import test from "node:test";
import assert from "node:assert/strict";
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
