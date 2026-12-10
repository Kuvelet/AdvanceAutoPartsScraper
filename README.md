# Advance Auto Parts Product & Price Scraping

Python scraper for collecting product details and prices from Advance Auto Parts listing pages. The repository contains the corrected price extractor and a matching notebook.

## Input and output

The input is a configured results URL. The preserved default starts on page 3 of a lift-support search.

Output includes the product title, part number, link, UTC timestamp, site, currency label, and text/numeric pairs for regular, clearance, and effective prices. Effective price uses a resolved clearance amount first; otherwise it uses the regular amount.

History appends each observation, and a current-run CSV is refreshed after each page. Store selection is not recorded in the output. There is no product deduplication or restart checkpoint.

## Implementation

The browser loads saved state when available and allows 30 seconds for manual store or cookie selection. It reads listing cards and follows pagination sequentially. Browser state stores cookies and preferences, not collection progress.

The extractor associates each visible amount with its own label or a nearby wrapper containing one amount. Hidden price elements are excluded. Equal regular and clearance values remain separate; unresolved labels or conflicting amounts within a category leave that category blank.

| Technology | Use |
|---|---|
| Python | Page processing, field mapping, and CSV writes. |
| Playwright / Chromium | Rendered listings, browser state, and pagination. |
| JavaScript | Product-card extraction and price classification. |
| CSV / Jupyter | Output tables and a notebook interface. |
| Node.js | Offline extraction checks only. |

## My work

I defined the collection requirements and separate price fields, supplied listing markup, and identified the clearance-classification problem. Development used AI coding assistance to adapt the listing workflow and refine the price-association rules.

## Verification

The recorded suite passed 37 offline scenarios covering price order, shared containers, hidden elements, equal values, and ambiguous labels. It exercises the extraction JavaScript through a limited local page-element model. These checks do not establish current live-site compatibility.

## References

- [Python source](aap_scraper.py) and [notebook](AdvanceAutoPartsScraper.ipynb)
- [Price rules, architecture, and known behavior](docs/IMPLEMENTATION.md)
- [Recorded verification results](validation/offline-results.json) and [scenario definitions](tools/pricing_cases.py)
- [Source provenance and public-package changes](docs/PROVENANCE.md)
