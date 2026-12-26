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
  assert.equal(doc.title, de ? "Kann eine späte Antwort die Farbe ändern?" : "Can a late reply repaint the screen?");
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'], 'page');
  assert.ok(node('demo').innerHTML.trim());
  assert.equal(node('related').innerHTML.split('?lang='+(lng||'en')).length,3);
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);
  const click = action => node('demo').events.click({detail:1,target:{closest:()=>({dataset:{action}})}});
  click('first'); click('next'); click('prev');
  assert.match(node('demo').innerHTML,/1 \/ 6/);
  click('5'); assert.ok(node('demo').innerHTML.includes(de?'Blau · #3':'Blue · #3'));
  click('next'); assert.ok(node('demo').innerHTML.includes(de?'Rot · #1':'Red · #1'));
  assert.ok(node('demo').innerHTML.includes(de?'Blau · #3':'Blue · #3'));
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);

  for(const order of ['231','123','312','132','213','321']){
    click('order'+order);
    const output=node('demo').innerHTML;
    assert.ok(output.includes(de?'Blau · #3':'Blue · #3'));
    assert.equal(output.includes(de?'Rot · #1':'Red · #1'),order.indexOf('1')>order.indexOf('3'));
    assert.deepEqual([...output.matchAll(/#([123]) · (Discarded|Verworfen)/g)].map(m=>m[1]),[...order].filter(id=>id!=='3'));
  }
  click('order312'); click('4');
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
  assert.match(node('demo').innerHTML,/data-action="order312" aria-pressed="true"/);
  assert.match(node('demo').innerHTML,/4 \/ 6/);
  assert.ok(node('demo').innerHTML.includes(de?'A · Blue':'A · Blau'));

  const readme = read(de ? 'README.md' : 'README.en.md');
  const svg = de ? 'preview.de.svg' : 'preview.svg';
  assert.ok(readme.includes('](' + svg + ')'));
  assert.ok(readme.includes(de ? '](README.en.md)' : '](README.md)'));
  assert.match(read(svg), /viewBox="0 0 1200 630"/);
  assert.doesNotMatch(read(svg), /<script|(?:href|src)="https?:/);
}

const check = runInNewContext(core + '\n(' + function checks(assert) {
  for (const strict of [false,true]) {
    const run = n => replay(events.slice(0,n),strict);
    assert.equal(run(3).pending,3);
    assert.equal(run(4).shown,null);
    assert.equal(run(5).shown.color,'blue');
    assert.equal(run(6).shown.color, strict?'blue':'red');
    assert.equal(run(6).pending,0);
    assert.equal(replay([{reply:9}],strict).result,'ignored');
    const duplicate = replay([...events,{reply:3,color:'ochre'}],strict);
    assert.equal(duplicate.result,'ignored');
    assert.equal(duplicate.shown.color,run(6).shown.color);
  }
  assert.equal(replay([{open:'A'},{open:'A'},{reply:1,color:'red'}],true).shown,null);
} + ')');
check(assert);
console.log('PASS  01-late-responses  ·  logic, EN/DE rendering and local assets');
