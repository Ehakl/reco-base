import { cleanText, resolveUrl } from './utils.js';

export function extractFromJsonLd() {
  const result = {
    title: null, description: null, price: null, currency: null,
    category: null, image_url: null, page_type: null
  };
  
  const scripts = document.querySelectorAll('script[type="application/ld+json"]');
  for (const script of scripts) {
    try {
      const data = JSON.parse(script.innerText);
      const items = Array.isArray(data) ? data : (data['@graph'] || [data]);
      
      for (const item of items) {
        if (!item['@type']) continue;
        const type = Array.isArray(item['@type']) ? item['@type'][0] : item['@type'];
        
        if (['Product', 'Article', 'NewsArticle', 'VideoObject', 'Recipe'].includes(type)) {
          result.page_type = type.toLowerCase();
          result.title = result.title || cleanText(item.name || item.headline);
          result.description = result.description || cleanText(item.description);
          
          if (item.image) {
            const img = Array.isArray(item.image) ? item.image[0] : item.image;
            result.image_url = result.image_url || resolveUrl(img.url || img);
          }
          
          if (item.category) result.category = cleanText(item.category);
          
          if (item.offers) {
            const offer = Array.isArray(item.offers) ? item.offers[0] : item.offers;
            result.price = result.price || offer.price;
            result.currency = result.currency || offer.priceCurrency;
          }
        }
      }
    } catch (e) {
      // Ignore parse errors
    }
  }
  return result;
}
