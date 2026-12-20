import test from 'node:test';
import assert from 'node:assert/strict';
import { extractPageContext } from '../src/extractors/index.js';

function page(data, body = '', ogType = null) {
  globalThis.window = { location: new URL('https://example.org/shop/item') };
  globalThis.document = {
    title: '', baseURI: window.location.href, body: { innerText: body },
    querySelectorAll: selector => selector.startsWith('script')
      ? [{ textContent: '{' }, { textContent: JSON.stringify(data) }] : [],
    querySelector: selector => {
      if (selector === 'article, main') return { innerText: ' ' };
      if (selector.includes('og:type')) return { getAttribute: () => ogType };
      return null;
    }
  };
  return extractPageContext();
}

test('a free offer wins over unrelated page prices', () => {
  const result = page([{ '@graph': [null, {
    '@type': ['Thing', 'Product'], name: 'Free sample',
    offers: [null, {}, { price: 0, priceCurrency: 'EUR' }],
    image: [{}, { contentUrl: 'sample.png' }]
  }, { '@type': 'Article', category: 'unrelated' }] }], '$20');
  assert.equal(result.price, '0');
  assert.equal(result.currency, 'EUR');
  assert.equal(result.category, null);
  assert.equal(result.page_type, 'product');
  assert.equal(result.image_url, 'https://example.org/shop/sample.png');
});

for (const [type, expected] of Object.entries({
  NewsArticle: 'article', VideoObject: 'video', Recipe: 'unknown'
})) {
  test(type + ' respects API types and text limits', () => {
    const result = page({ '@type': type, headline: 'x'.repeat(550), description: 'y'.repeat(2100) });
    assert.equal(result.page_type, expected);
    assert.equal(result.title.length, 500);
    assert.equal(result.description.length, 2000);
  });
}

test('empty pages have valid defaults', () => {
  const result = page(null);
  assert.equal(result.page_type, 'unknown');
  assert.equal(result.title, 'example.org');
  assert.equal(result.raw_text_snippet, null);
});

test('Open Graph video and decimal comma price survive fallback', () => {
  const result = page({}, '€0,99', 'video.other');
  assert.equal(result.price, '0,99');
  assert.equal(result.page_type, 'video');
  assert.deepEqual(result.extracted_via, ['opengraph', 'heuristics']);
});
