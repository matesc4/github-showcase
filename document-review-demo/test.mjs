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
  test(locale + ' | each answer reveals the same evidence and reversible correction', () => {
    const {get, find, language} = openPage(locale);
    get('costCase').onclick();
    assert.equal(get('costReport').hidden,false);
    const cents = id => Number(get(id).textContent.replace(/\D/g, ''));
    const show = name => find('view').find(n => n.dataset.view === name).onclick();
    assert.equal(find('choice').length, 3);
    for (const button of find('choice')) {
      assert.equal(cents('summary'), 148000);
      assert.equal(cents('total'), 184000);
      assert.equal(cents('line0') + cents('line1') + cents('line2'), cents('total'));
      button.onclick();
      assert.equal(get('finding').hidden, false);
      assert.equal(cents('delta'), 36000);
      const feedback = get('heading1').textContent;
      language(other);
      assert.notEqual(get('heading1').textContent, feedback);
      show('revision');
      assert.equal(cents('summary'), cents('total'));
      assert.equal(get('revision').hidden, false);
      show('original');
      language(locale);
      assert.equal(cents('summary'), 148000);
    }
  });
}

for(const locale of ['de','en']){
  test(locale+' | external HTTP evidence settles the first successful probe, with reversible edits',()=>{
    const {get,find,language}=openPage(locale);
    assert.equal(get("incidentReport").hidden,false);
    assert.equal(get("costReport").hidden,true);
    assert.equal(get("reportTime").textContent,"09:14:00");
    assert.equal(get("incidentFinding").hidden,true);
    for(const button of find("time")){
      button.onclick();
      assert.equal(get("incidentFinding").hidden,false);
      assert.equal(get("incidentFinding").className.includes("warn"),button.dataset.time!=="success");
    }
    const original=get("timeFeedback").textContent;
    get("reviseTime").onclick();
    language(locale==="de"?"en":"de");
    assert.notEqual(get("timeFeedback").textContent,original);
    assert.equal(get("failure").textContent,"09:14:06");
    assert.equal(get("reportTime").textContent,"09:14:16");
    get("costCase").onclick();
    get("incidentCase").onclick();
    assert.equal(get("reportTime").textContent,get("success").textContent);
    get("reviseTime").onclick();
    assert.equal(get("reportTime").textContent,get("restart").textContent);
  });
}
