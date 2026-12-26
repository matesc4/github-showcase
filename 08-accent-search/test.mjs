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
  const context = {URLSearchParams,document:doc,location,history,window:node('window')};
  const de = lng === 'de';
  runInNewContext(core + '\n' + ui, context);
  assert.equal(doc.documentElement.lang, de ? 'de' : 'en');
  assert.equal(doc.title, de ? "Café finden, auch ohne Akzent" : "Find Café without typing the accent");
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'], 'page');
  assert.ok(node('demo').innerHTML.trim());
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);
  const click = action => node('demo').events.click({detail:1,target:{closest:()=>({dataset:{action}})}});
  assert.ok(node('summary').textContent.includes(de?'Treffer · 1 / 6':'Matches · 1 / 6'));
  assert.match(node('found').innerHTML,/href="#line-7"/);
  assert.match(node('demo').innerHTML,/id="line-7"/);
  click('4');
  assert.match(node('found').innerHTML,/href="#line-70"/);
  assert.doesNotMatch(node('found').innerHTML,/href="#line-7"/);
  click('clear'); assert.match(node('summary').textContent,/6 \/ 6/);
  click('1'); assert.match(node('summary').textContent,/2 \/ 6/);
  node('q').value='<img src=x>'; node('q').events.input();
  assert.match(node('summary').textContent,/0 \/ 6/);
  assert.doesNotMatch(node('found').innerHTML+node('skipped').innerHTML,/<img|src=x/);
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);

  node('q').value = 'luma cafe'; node('q').events.input();
  const next = de ? 'en' : 'de';
  const link = node('[hreflang="' + next + '"]');
  let prevented = false;
  link.events.click({preventDefault() { prevented = true; }});
  assert.ok(prevented);
  assert.equal(history.url, '?ref=demo&lang='+next+'#result');
  assert.equal(doc.documentElement.lang,next);
  assert.equal(link.attrs['aria-current'],'page');
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'],undefined);
  assert.equal(node('q').value,'luma cafe');
  assert.equal(node('summary').textContent,de?'Matches · 2 / 6':'Treffer · 2 / 6');
  assert.equal(node('clear').textContent,de?'Clear':'Leeren');

  const readme = read(de ? 'README.md' : 'README.en.md');
  const svg = de ? 'preview.de.svg' : 'preview.svg';
  assert.ok(readme.includes('](' + svg + ')'));
  assert.ok(readme.includes(de ? '](README.en.md)' : '](README.md)'));
  assert.match(read(svg), /viewBox="0 0 1200 630"/);
  assert.doesNotMatch(read(svg), /<script|(?:href|src)="https?:/);
}

const check = runInNewContext(core + '\n(' + function checks(assert) {
  const ids=q=>search(q).filter(row=>row.match).map(row=>row.id).join(',');
  assert.equal(ids('cafe #7'),'7');
  assert.equal(ids('cafe #70'),'70');
  assert.equal(ids('  #7   Cafe\u0301   '),'7');
  assert.equal(ids('LÚMA\tCaFe'),'7,70');
  assert.equal(ids('Café'),'7,70,22');
  assert.equal(ids('STRASSE'),'16');
  assert.equal(ids('STRAẞE'),'16');
  assert.equal(ids('buHne'),'8');
  assert.equal(ids('buehne'),'');
  assert.equal(ids('  '),'7,70,8,16,22,31');
  for(const term of ['#07','#7x','#7 #70','#','[','<b>','.*','cafe sol','\u0301']) assert.equal(ids(term),'');
  assert.equal(search('cafe #7')[0].title,'Café Luma');
} + ')');
check(assert);
console.log('PASS  08-accent-search  ·  logic, EN/DE rendering and local assets');
