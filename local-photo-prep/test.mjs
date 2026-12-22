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
  test(locale + ' | both endpoints and the split survive a language change', () => {
    const {get, language} = openPage(locale);
    for (const [key, value] of [['output',0], ['input',100], ['split',72]]) {
      get(key).onclick();
      assert.equal(get('compare').style['--position'], value + '%');
    }
    get('slider').value = 35;
    get('slider').oninput();
    const before = get('before').alt;
    language(other);
    assert.equal(get('portion').textContent, '35%');
    assert.notEqual(get('before').alt, before);
    for (const [id,file] of [['before','eingabe.png'], ['after','ausgabe.jpg']]) {
      const fixture = readFileSync(new URL('examples/' + file, import.meta.url));
      assert.deepEqual(Buffer.from(get(id).src.split(',')[1], 'base64'), fixture);
    }
  });
}
