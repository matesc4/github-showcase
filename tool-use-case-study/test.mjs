import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { runInNewContext } from 'node:vm';

const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const markup = read('index.html');

// Model only the controls used by this page. No browser or network required.
function openPage(locale) {
  const nodes = [];
  for (const [tag] of markup.split('<script>')[0].matchAll(/<[a-z][^>]*>/gi)) {
    const attrs = Object.fromEntries([...tag.matchAll(/([\w-]+)="([^"]*)"/g)].map(m => [m[1], m[2]]));
    const dataset = Object.fromEntries(Object.entries(attrs).filter(([key]) => key.startsWith('data-'))
      .map(([key, value]) => [key.slice(5), value]));
    nodes.push({
      ...attrs, dataset, hidden: /\shidden\b/.test(tag),
      setAttribute(key, value) { this[key] = value; },
      style: { setProperty(key, value) { this[key] = value; } },
      focus() {}, scrollIntoView() {}
    });
  }
  const get = id => {
    const node = nodes.find(n => n.id === id);
    assert.ok(node, 'Missing control ' + id);
    return node;
  };
  const find = name => nodes.filter(n => Object.hasOwn(n.dataset, name));
  const document = {
    documentElement: {}, getElementById: get,
    querySelectorAll(selector) {
      if (selector === '.steps i') return [1,2,3].map(() => ({classList:{toggle(){}}}));
      return selector.split(',').flatMap(s => find(s.slice(6,-1)));
    }
  };
  const context = {
    window: { matchMedia: () => ({ matches: true }) }, document, URLSearchParams,
    history: { replaceState() {} }, location: { search: '?lang=' + locale, hash: '' }
  };
  runInNewContext(markup.split('<script>')[1].split('</script>')[0], context, {timeout: 2000});
  assert.equal(document.documentElement.lang, locale);
  const language = value => find('lang').find(n => n.dataset.lang === value).onclick();
  return { get, find, language, context };
}

for (const locale of ['de', 'en']) {
  const other = locale === 'de' ? 'en' : 'de';
  test(locale + ' | counting cards misses the wrong target', () => {
    const {get, find, language, context} = openPage(locale);
    const data = JSON.parse(runInNewContext('JSON.stringify(boards)', context));
    assert.deepEqual(data.en, JSON.parse(read('examples.json')));
    assert.deepEqual(data.de, JSON.parse(read('beispiele.json')));
    const cases = find('case');
    assert.equal(cases.length, 4);
    for (const [i, button] of cases.entries()) {
      button.onclick();
      for (const lang of [locale, other]) {
        language(lang);
        get('countOnly').checked = false;
        get('countOnly').onchange();
        const result = lang === 'en'
          ? ['Target confirmed', 'No visible change', 'Wrong card', 'Outcome unknown']
          : ['Ziel bestätigt', 'Keine sichtbare Änderung', 'Falsche Karte', 'Ausgang unbekannt'];
        assert.equal(get('result').textContent, result[i]);
        get('countOnly').checked = true;
        get('countOnly').onchange();
        const counts = lang === 'en'
          ? ['Count matches', 'Count differs', 'Count matches', 'Outcome unknown']
          : ['Anzahl stimmt', 'Anzahl weicht ab', 'Anzahl stimmt', 'Ausgang unbekannt'];
        assert.equal(get('result').textContent, counts[i]);
      }
    }
  });
}

for(const locale of ['de','en']){
  test(locale+' | a custom snapshot checks the neighbour even when the target succeeds',()=>{
    const {get,context,language}=openPage(locale);
    for(const [a,b,ok] of [[true,false,true],[true,true,false],[false,true,false],[false,false,false]]){
      get("custom17").checked=a;
      get("custom18").checked=b;
      get("evaluate").onclick();
      assert.equal(get("verdict").className.includes("warn"),!ok);
      assert.match(get("checks").textContent,/A17.*A18/);
      if(a&&b){
        language("de");
        assert.match(get("checks").textContent,/ja.*nein/);
        language("en");
        assert.match(get("checks").textContent,/yes.*no/);
        assert.equal(get("result").textContent,"Neighbour also changed");
        get("countOnly").checked=true;
        get("countOnly").onchange();
        assert.equal(get("result").textContent,"Count differs");
      }
    }
    const before={A17:"Open",A18:"Open"},target={A17:"Done",A18:"Open"};
    for(const after of [null,{}, {A17:"Done"}, {A17:"Done",A18:"Unknown"}]){
      const checks=context.checkSnapshot(before,target,after);
      assert.equal(checks.preserved,null);
      assert.equal(checks.confirmed,false);
    }
    const prior={...before,A18:"Done"};
    assert.equal(context.checkSnapshot(prior,target,target).preserved,false);
  });
}
