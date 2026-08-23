import { cleanText, resolveUrl, extractCurrency } from './utils.js';

export function extractFromHeuristics() {
  const result = {
    title: null, description: null, price: null, currency: null,
    category: null, image_url: null, page_type: null
  };

  // Title
  const h1 = document.querySelector('h1');
  if (h1) {
    result.title = cleanText(h1.innerText);
  } else {
    result.title = cleanText(document.title.split('-')[0].split('|')[0]);
  }

  // Description: largest text block
  const article = document.querySelector('article, main');
  if (article) {
    result.description = cleanText(article.innerText).substring(0, 500);
  }

  // Price (very basic heuristic)
  const priceRegex = /([$€£¥₹])\s*(\d+(?:[.,]\d+)?)/;
  const matches = document.body.innerText.match(priceRegex);
  if (matches) {
    result.currency = extractCurrency(matches[1]) || matches[1];
    result.price = parseFloat(matches[2].replace(',', ''));
  }

  // Image: largest image
  const imgs = Array.from(document.querySelectorAll('img')).filter(i => {
    const rect = i.getBoundingClientRect();
    return rect.width > 100 && rect.height > 100;
  });
  if (imgs.length > 0) {
    imgs.sort((a, b) => {
      const rectA = a.getBoundingClientRect();
      const rectB = b.getBoundingClientRect();
      return (rectB.width * rectB.height) - (rectA.width * rectA.height);
    });
    result.image_url = resolveUrl(imgs[0].src);
  }

  // Category: Breadcrumbs
  const nav = document.querySelector('nav[aria-label*="breadcrumb" i], .breadcrumb');
  if (nav) {
    result.category = cleanText(nav.innerText.replace(/[\n\r]/g, ' > '));
  }

  return result;
}
