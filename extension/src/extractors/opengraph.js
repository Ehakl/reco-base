import { cleanText, resolveUrl } from './utils.js';

export function extractFromOpenGraph() {
  const getMeta = (property) => {
    const el = document.querySelector(`meta[property="${property}"]`);
    return el ? cleanText(el.getAttribute('content')) : null;
  };

  const typeMap = {
    'product': 'product',
    'product.item': 'product',
    'article': 'article',
    'video.other': 'video'
  };

  const rawType = getMeta('og:type');

  return {
    title: getMeta('og:title'),
    description: getMeta('og:description'),
    image_url: resolveUrl(getMeta('og:image')),
    page_type: Object.hasOwn(typeMap, rawType) ? typeMap[rawType] : null,
    price: getMeta('product:price:amount') || getMeta('og:price:amount'),
    currency: getMeta('product:price:currency') || getMeta('og:price:currency'),
    category: null // OG doesn't typically have category
  };
}
