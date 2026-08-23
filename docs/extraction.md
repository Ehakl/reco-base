# DOM Context Extraction Strategy

RecoBase must understand the context of any webpage to provide accurate recommendations. Because the web is highly unstructured, relying on a single extraction method is unreliable. 

The extension's Content Script utilizes a **4-Layer Cascading Extraction Engine** to guarantee we pull meaningful semantic data from almost any site.

## The 4-Layer Strategy

The script executes these steps in order, merging the results to create a rich contextual profile.

### Layer 1: JSON-LD (Linked Data)
**Target:** Modern E-commerce, News Sites, Recipes, Job Boards.
JSON-LD is the gold standard. It is structured data embedded in `<script type="application/ld+json">` tags, used by Google for search indexing.

**Implementation detail:**
The script queries for these tags, parses the JSON, and looks for standard Schema.org types like `Product`, `Article`, or `Recipe`.

```javascript
// Simplified extraction logic
const scripts = document.querySelectorAll('script[type="application/ld+json"]');
for (const script of scripts) {
    try {
        const data = JSON.parse(script.textContent);
        if (data["@type"] === "Product") {
            return {
                title: data.name,
                description: data.description,
                brand: data.brand?.name
            };
        }
    } catch (e) { /* ignore parse errors */ }
}
```

### Layer 2: Open Graph Metadata
**Target:** Blogs, Social Media, Content Platforms.
If JSON-LD is missing, Open Graph tags (`<meta property="og:...">`) are the next most reliable source, dictating how a page appears when shared on social media.

**Implementation detail:**
We extract `og:title`, `og:description`, `og:type`, and `og:image`.

### Layer 3: Standard Meta Tags
**Target:** Older websites, basic informational pages.
Standard HTML metadata serves as the fallback.

**Implementation detail:**
Extraction of `<title>` and `<meta name="description" content="...">`.

### Layer 4: DOM Heuristics
**Target:** Forums, raw text pages, poorly formatted sites.
If all structured data fails, we fall back to scraping visible DOM text using common semantic HTML markers.

**Implementation detail:**
*   Grab the first `<h1>` for the title.
*   Find `<article>` tags or elements with classes like `.main-content`, `.post-body`.
*   Concatenate the text of the first few `<p>` (paragraph) tags up to a character limit (e.g., 500 chars) to form a description.

## The Merge Algorithm

Data from these layers is not mutually exclusive; it is merged.
*   **Title**: Prefers JSON-LD > Open Graph > Meta > H1.
*   **Description**: Prefers JSON-LD > Open Graph > Meta > Paragraph text.
*   **Content Type**: Inferred from JSON-LD `@type` or `og:type`.

## Output Payload

The resulting object sent to the backend `/track` API looks like this:

```json
{
  "url": "https://example.com/item",
  "title": "Extracted Title",
  "description": "The most detailed description found across all 4 layers.",
  "content_type": "product",
  "source_layer": "json-ld",
  "timestamp": 1690000000
}
```

## Limitations & Edge Cases

*   **Single Page Applications (SPAs)**: SPAs that heavily use Client-Side Rendering (CSR) without updating standard head metadata might result in poor Layer 1-3 extraction. Layer 4 (Heuristics) handles this, but requires a `MutationObserver` to wait for the DOM to settle before extracting.
*   **Paywalls/Modals**: Heuristic extraction might accidentally capture the text of a "Subscribe to read" modal instead of the article.
*   **Performance**: Querying large DOMs can block the main thread. DOM queries are scoped with `document.querySelector` over `querySelectorAll` where possible, and text concatenation is strictly length-limited.

## Future: Site-Specific Adapters

To handle complex edge cases (e.g., extracting YouTube transcripts or Amazon's highly nested variant pricing), the architecture supports Site-Specific Adapters. 

If `window.location.hostname` matches a known complex domain, an adapter script runs *before* the 4-Layer cascade, allowing custom scraping logic tailored to that specific domain's unique structure.
