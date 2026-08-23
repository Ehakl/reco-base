import { cleanText } from './utils.js';

export function extractFromMetaTags() {
  const getMeta = (name) => {
    const el = document.querySelector(`meta[name="${name}"i]`);
    return el ? cleanText(el.getAttribute('content')) : null;
  };

  return {
    title: null, // Usually covered by title tag, handled in heuristics
    description: getMeta('description'),
    category: getMeta('keywords'),
    price: null,
    currency: null,
    image_url: null,
    page_type: null
  };
}
