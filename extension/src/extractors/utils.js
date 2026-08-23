export function cleanText(text) {
  if (!text) return null;
  return text.replace(/\s+/g, ' ').trim() || null;
}

export function truncateText(text, maxLength) {
  if (!text) return null;
  const t = cleanText(text);
  if (t.length <= maxLength) return t;
  return t.substring(0, maxLength) + '...';
}

export function resolveUrl(url, baseUrl = window.location.origin) {
  if (!url) return null;
  try {
    return new URL(url, baseUrl).href;
  } catch (e) {
    return null;
  }
}

export function extractCurrency(text) {
  if (!text) return null;
  const currencies = {
    '$': 'USD', '€': 'EUR', '£': 'GBP', '¥': 'JPY', '₹': 'INR'
  };
  for (const [symbol, code] of Object.entries(currencies)) {
    if (text.includes(symbol)) return code;
  }
  return null;
}

export function detectLocale() {
  return navigator.language || 'en-US';
}
