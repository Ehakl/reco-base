import { extractFromJsonLd } from './jsonld.js';
import { extractFromOpenGraph } from './opengraph.js';
import { extractFromMetaTags } from './metatags.js';
import { extractFromHeuristics } from './heuristics.js';
import { detectLocale, cleanText } from './utils.js';

export function extractPageContext() {
  const jsonLd = extractFromJsonLd();
  const og = extractFromOpenGraph();
  const meta = extractFromMetaTags();
  const heuristics = extractFromHeuristics();

  const sources = [jsonLd, og, meta, heuristics];
  const extractorsUsed = [];

  const finalContext = {
    title: null, description: null, price: null, currency: null,
    category: null, image_url: null, page_type: null,
    url: window.location.href,
    locale: detectLocale(),
    raw_text_snippet: cleanText(document.body.innerText).substring(0, 500),
    extracted_via: []
  };

  const fields = ['title', 'description', 'price', 'currency', 'category', 'image_url', 'page_type'];

  for (let i = 0; i < sources.length; i++) {
    const sourceName = ['jsonld', 'opengraph', 'metatags', 'heuristics'][i];
    let contributed = false;
    
    for (const field of fields) {
      if (!finalContext[field] && sources[i][field]) {
        finalContext[field] = sources[i][field];
        contributed = true;
      }
    }
    
    if (contributed) extractorsUsed.push(sourceName);
  }

  finalContext.extracted_via = extractorsUsed;
  return finalContext;
}
