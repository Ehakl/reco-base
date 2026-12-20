import { cleanText, resolveUrl } from './utils.js';

const pageTypes = new Map([
  ['Product', 'product'], ['Article', 'article'], ['NewsArticle', 'article'],
  ['VideoObject', 'video'], ['Recipe', 'unknown']
]);

const list = value => Array.isArray(value) ? value : [value];
const text = value => typeof value === 'string' ? cleanText(value) : null;

export function extractFromJsonLd() {
  for (const script of document.querySelectorAll('script[type="application/ld+json"]')) {
    let data;
    try {
      data = JSON.parse(script.textContent);
    } catch {
      continue;
    }

    // Keep fields together so related products cannot overwrite the main item.
    for (const root of list(data)) {
      for (const item of [root, ...list(root?.['@graph'])]) {
        const type = list(item?.['@type']).find(t => pageTypes.has(t));
        if (!type) continue;

        const image = list(item.image)
          .map(img => text(img) || text(img?.url) || text(img?.contentUrl))
          .find(Boolean);
        const offer = list(item.offers).find(o => Number.isFinite(o?.price) || text(o?.price));
        const result = {
          title: text(item.name) || text(item.headline),
          description: text(item.description),
          category: list(item.category).map(text).find(Boolean) ?? null,
          image_url: resolveUrl(image, document.baseURI),
          price: offer ? String(offer.price).trim() : null,
          currency: text(offer?.priceCurrency),
          page_type: pageTypes.get(type)
        };
        if (result.title || result.description || result.price || image || result.category) {
          return result;
        }
      }
    }
  }
  return {};
}
