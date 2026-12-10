# Advance Auto Parts Product & Price Scraping

A retailer's listing can show several prices for one product. Pricing review needs to distinguish a regular price from a clearance offer; an amount alone can produce a misleading comparison.

I developed this collection workflow to turn Advance Auto Parts listings into structured product and price observations. It keeps regular and clearance prices separate, preserves the listed product's identity and link, and produces CSV files for review outside the website.

## Preserving what a price means

The scraper records the product title, part number and source link alongside text and numeric values for three price fields:

| Price field | Meaning |
|---|---|
| Regular | The amount classified as the listing's regular price. |
| Clearance | A separately resolved clearance amount, when present. |
| Effective | The resolved clearance amount first; otherwise the regular amount. |

An existing fictional test card illustrates the rule: a product with a **$42.99 regular price** and **$15.95 clearance price** retains both values and records **$15.95** as effective. Reversing their display order must not change that interpretation.

A container mentioning "Clearance" may also contain the regular price. The extraction therefore associates labels with individual amounts, rather than applying one label to every number in a container.

## How the workflow operates

1. Open the configured results page in Chromium and allow manual store or cookie selection.
2. Wait for listing cards to appear and their count to stabilize briefly.
3. Read each card's identifiers and associate visible amounts with their own labels or a nearby wrapper containing a single price.
4. Add timestamps, convert price values, append observations to history and refresh the current-run snapshot.
5. Follow the next-page control or calculate the next page URL until a stopping condition is reached.

The corrected extractor excludes hidden price elements and keeps equal regular and clearance amounts as separate categories. Unresolved shared labels or conflicting amounts within a category produce blank fields instead of an arbitrary choice based on display order.

## Technologies and design

| Technology | Role |
|---|---|
| Python | Coordinates navigation, maps extracted fields and writes observations. |
| Playwright and Chromium | Load the rendered listings and maintain the browser session. |
| JavaScript | Reads product-card elements and applies the price-association rules. |
| CSV | Preserves the current run and cumulative observation history. |
| Jupyter | Presents the same scraper source in a notebook. |
| Node.js | Executes the existing offline JavaScript regression checks. |

JavaScript extraction is embedded in the Python source. One browser context and page handle sequential collection; saved browser state retains cookies and preferences.

## My contribution and practical value

I defined the collection requirements and separate price fields, supplied listing-markup examples, and identified the clearance-extraction problem during development. The project adapted an existing browser-based listing workflow to Advance Auto Parts, followed by the price-association correction.

The resulting table lets a reviewer examine regular and promotional observations independently, revisit the source product, and distinguish collection times. It preserves context needed for a pricing decision.

## Current scope

The repository contains the complete corrected source, matching notebook, fictional fixtures and existing verification evidence. **37 offline scenarios** cover price order, shared and separate containers, hidden elements, equal values and ambiguous labels. These exercise the actual extraction JavaScript through a limited local page-element model; they do not establish current live-site compatibility or measured business impact.

Collection covers the configured listing pages—the preserved default starts on page 3 of a lift-support search. Store selection is not recorded in the output, and history appends observations without product deduplication or restart checkpoints. Public-package adaptations remove private provenance and replace example records; the corrected collection logic is preserved.

## Implementation references

- [Collection source](aap_scraper.py) and [notebook](AdvanceAutoPartsScraper.ipynb)
- [Price rules, architecture and detailed behavior](docs/IMPLEMENTATION.md)
- [Recorded verification results](validation/offline-results.json) and [scenario definitions](tools/pricing_cases.py)
- [Source provenance and public-package changes](docs/PROVENANCE.md)
