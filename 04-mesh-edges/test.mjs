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
  assert.equal(doc.title, de ? "Was verraten sechs Kanten?" : "What can six edges tell us?");
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'], 'page');
  assert.ok(node('demo').innerHTML.trim());
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);
  const click = action => node('demo').events.click({detail:1,target:{closest:()=>({dataset:{action}})}});
  click('closed'); assert.match(node('demo').innerHTML,/0 \/ 6/);
  for(const mode of ['open','extra','reversed']){
    click(mode); assert.match(node('demo').innerHTML,/3 \/ 6/);
    assert.equal((node('demo').innerHTML.match(/<line /g)||[]).length,6);
  }
  assert.ok(node('demo').innerHTML.includes(de?'Gleiche Richtung':'Same direction'));
  assert.doesNotMatch(node('demo').innerHTML, /undefined|NaN/);

  for(const key of ['AB','AC','AD','BC','BD','CD']){
    click('edge'+key);
    assert.ok(node('demo').innerHTML.includes('data-highlight="'+key+'"'));
    assert.ok(node('demo').innerHTML.includes('data-action="edge'+key+'" aria-pressed="true"'));
  }
  const next = de ? 'en' : 'de';
  const link = node('[hreflang="' + next + '"]');
  let prevented = false;
  link.events.click({preventDefault() { prevented = true; }});
  assert.ok(prevented);
  assert.equal(history.url, '?ref=demo&lang='+next+'#result');
  assert.equal(doc.documentElement.lang,next);
  assert.equal(link.attrs['aria-current'],'page');
  assert.equal(node('[hreflang="' + (lng || 'en') + '"]').attrs['aria-current'],undefined);
  assert.match(node('demo').innerHTML,/data-highlight="CD"/);
  assert.ok(node('demo').innerHTML.includes(de?'Reversed face · CD':'Umgedrehte Fläche · CD'));

  const readme = read(de ? 'README.md' : 'README.en.md');
  const svg = de ? 'preview.de.svg' : 'preview.svg';
  assert.ok(readme.includes('](' + svg + ')'));
  assert.ok(readme.includes(de ? '](README.en.md)' : '](README.md)'));
  assert.match(read(svg), /viewBox="0 0 1200 630"/);
  assert.doesNotMatch(read(svg), /<script|(?:href|src)="https?:/);
}

const check = runInNewContext(core + '\n(' + function checks(assert) {
  for (const [mode,front] of Object.entries(fronts)) {
    const faces=[...front,...rear];
    const edges=inspect(faces);
    const issues=edges.filter(edge=>edge.state!=='ok');
    assert.equal(edges.length,6);
    assert.equal(issues.map(e=>e.key).join(','),mode==='closed'?'':'AB,AC,BC');
    assert.ok(issues.every(e=>e.state===mode));
    assert.equal(edges.flatMap(e=>e.dirs).length,faces.length*3);
    const signature=fs=>inspect(fs).map(e=>e.key+e.state).join('|');
    assert.equal(signature(faces),signature([...faces].reverse()));
    assert.equal(signature(faces),signature(faces.map(f=>f.slice(1)+f[0])));
    assert.equal(signature(faces),signature(faces.map(f=>[...f].reverse().join(''))));
  }
  for(const bad of ['AA','AAC','DEX','ABCD',null]) assert.throws(()=>inspect([bad]));
  assert.equal(inspect([]).length,0);
  assert.equal(project('A')[0],270);
} + ')');
check(assert);
console.log('PASS  04-mesh-edges  ·  logic, EN/DE rendering and local assets');
