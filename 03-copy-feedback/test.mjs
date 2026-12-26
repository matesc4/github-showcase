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
  assert.equal(doc.title, de ? "Wie lange bleibt „Kopiert“ sichtbar?" : "How long should “Copied” stay?");
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'], 'page');
  assert.ok(node('demo').innerHTML.trim());
  assert.equal(node('related').innerHTML.split('?lang='+(lng||'en')).length,3);
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);
  const click = action => node('demo').events.click({detail:1,target:{closest:()=>({dataset:{action}})}});
  click('preset'); click('500'); click('1499');
  assert.match(node('demo').innerHTML,/3499 ms/);
  assert.ok(node('demo').innerHTML.includes(de?'Kopiert · 2':'Copied · 2'));
  click('1'); assert.doesNotMatch(node('demo').innerHTML,/Copied · 2|Kopiert · 2/);
  click('reset'); click('delay'); click('teal'); click('500'); click('toggle');
  assert.ok(node('demo').innerHTML.includes(de?'Geschlossen':'Closed'));
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);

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
  assert.match(node('demo').innerHTML,/500 ms/);
  assert.ok(node('demo').innerHTML.includes(de?'Closed':'Geschlossen'));

  const readme = read(de ? 'README.md' : 'README.en.md');
  const svg = de ? 'preview.de.svg' : 'preview.svg';
  assert.ok(readme.includes('](' + svg + ')'));
  assert.ok(readme.includes(de ? '](README.en.md)' : '](README.md)'));
  assert.match(read(svg), /viewBox="0 0 1200 630"/);
  assert.doesNotMatch(read(svg), /<script|(?:href|src)="https?:/);
}

const check = runInNewContext(core + '\n(' + function checks(assert) {
  for (const protect of [true,false]) {
    const timer=clock(protect);
    timer.copy('blue'); timer.advance(1500); timer.copy('teal');
    timer.advance(500);
    assert.equal(Boolean(timer.state().message),protect);
    timer.advance(1499);
    assert.equal(timer.state().now,3499);
    assert.equal(Boolean(timer.state().message),protect);
    timer.advance(1);
    assert.equal(timer.state().message,null);
    assert.equal(timer.state().queued,0);
    timer.copy('blue',500); timer.copy('teal'); timer.advance(500);
    assert.equal(timer.state().clipboard,protect?'teal':'blue');
    timer.copy('blue',500); timer.close();
    assert.equal(timer.state().queued,0);
    timer.copy('teal');
    assert.equal(timer.state().message,null);
    timer.reopen(); timer.advance(3000);
    assert.equal(timer.state().message,null);
    assert.throws(()=>timer.advance(-1));
    assert.throws(()=>timer.copy('green'));
  }
  const clock2=clock(true);
  clock2.copy('blue'); clock2.advance(1999); clock2.copy('blue',1);
  clock2.advance(1); assert.equal(clock2.state().message.id,2);
  clock2.advance(2000); assert.equal(clock2.state().message,null);
} + ')');
check(assert);
console.log('PASS  03-copy-feedback  ·  logic, EN/DE rendering and local assets');
