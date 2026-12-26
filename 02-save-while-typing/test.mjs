import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const html = read('index.html');
const extract = id => html.split('<script id="' + id + '">')[1].split('</script>')[0];
const core = extract('core');
const ui = extract('ui');
assert.doesNotMatch(html, /<(?:script|img|link)\b[^>]*\b(?:src|href)=|fetch\s*\(|XMLHttpRequest|navigator\.clipboard/i);

// Exercise the actual inline script with a small DOM stub in both languages.
for (const lng of ['en', 'de', '']) {
  const nodes = {};
  const node = id => nodes[id] ??= {
    textContent:'', innerHTML:'', value:'', attrs:{}, events:{},
    setAttribute(k,v) { this.attrs[k] = v; },
    removeAttribute(k) { delete this.attrs[k]; },
    addEventListener(k,v) { this.events[k] = v; },
    querySelector() { return null; }
  };
  const doc = {documentElement:{},getElementById:node,querySelector:node};
  const location = {search: '?ref=demo' + (lng ? '&lang='+lng : ''), hash:'#result'};
  const history = {replaceState(state,title,url) { this.url = url; }};
  const context = {URLSearchParams,document:doc,location,history};
  const de = lng === 'de';
  runInNewContext(core + '\n' + ui, context);
  assert.equal(doc.documentElement.lang, de ? 'de' : 'en');
  assert.equal(doc.title, de ? "Weiterschreiben, während gespeichert wird?" : "Can you keep typing while saving?");
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'], 'page');
  assert.ok(node('demo').innerHTML.trim());
  assert.equal(node('related').innerHTML.split('?lang='+(lng||'en')).length,3);
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);
  const click = action => node('demo').events.click({detail:1,target:{closest:()=>({dataset:{action}})}});
  assert.ok(node('demo').innerHTML.includes(de?'Beta wurde überschrieben':'Beta was overwritten'));
  click('first'); click('next'); click('3'); click('4');
  assert.ok(node('demo').innerHTML.includes(de?'Ungespeichert':'Unsaved'));
  click('5'); assert.ok(node('demo').innerHTML.includes('Beta · 2'));
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);

  assert.match(node('demo').innerHTML,/Beta \(v2\)/);
  assert.ok(node('demo').innerHTML.includes('../09-write-conflicts/index.html?lang='+(lng||'en')));
  const next = de ? 'en' : 'de';
  const link = node('[hreflang="' + next + '"]');
  let prevented = false;
  link.events.click({preventDefault() { prevented = true; }});
  assert.ok(prevented);
  assert.equal(history.url, '?ref=demo&lang='+next+'#result');
  assert.equal(doc.documentElement.lang,next);
  assert.equal(link.attrs['aria-current'],'page');
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'],undefined);
  assert.equal(node('related').innerHTML.split('?lang='+next).length,3);
  assert.match(node('demo').innerHTML,/5 \/ 5/);
  assert.ok(node('demo').innerHTML.includes('../09-write-conflicts/index.html?lang='+next));
  assert.ok(node('demo').innerHTML.includes(de?'Save Beta':'Beta speichern'));

  const readme = read(de ? 'README.md' : 'README.en.md');
  const svg = de ? 'preview.de.svg' : 'preview.svg';
  assert.ok(readme.includes('](' + svg + ')'));
  assert.ok(readme.includes(de ? '](README.en.md)' : '](README.md)'));
  assert.match(read(svg), /viewBox="0 0 1200 630"/);
  assert.doesNotMatch(read(svg), /<script|(?:href|src)="https?:/);
}

const check = runInNewContext(core + '\n(' + function checks(assert) {
  const stale = replay(events.slice(0,4),true);
  assert.equal(stale.draft.text,'Beta');
  assert.equal(stale.confirmed.text,'Alpha');
  assert.equal(stale.dirty,true);
  assert.equal(replay(events.slice(0,4),false).lost,true);
  assert.equal(replay(events,true).confirmed.text,'Beta');
  assert.equal(replay(events,true).dirty,false);
  const reverse = replay([...events.slice(0,3),{save:true},{ack:2},{ack:1},{ack:1},{ack:7}],true);
  assert.equal(reverse.confirmed.rev,2);
  assert.equal(reverse.dirty,false);
  assert.equal(reverse.pending,0);
  assert.equal(replay([{edit:'A'},{save:true},{edit:'A'},{ack:1}],true).dirty,true);
  assert.equal(replay([{edit:'A'},{save:true},{edit:''},{ack:1}],true).dirty,true);
} + ')');
check(assert);
console.log('PASS  02-save-while-typing  ·  logic, EN/DE rendering and local assets');
