# Advance Auto Parts Price Collection

A Python browser-automation project that turns Advance Auto Parts product listings into structured price observations, keeping regular and clearance prices separate.

## The business problem

Retailer listings often show several amounts near the same product. A collection process needs to preserve what each amount means: treating a regular price as a clearance offer can distort the information used for pricing review.

This project focuses on collecting product identifiers and prices from a configured set of listing pages, with enough structure to review the results outside the website.

## What I built

The scraper reads rendered listing cards, captures each product's title, part number and link, and records regular, clearance and effective prices in CSV files. The effective price selects a resolved clearance price when present, otherwise the regular price.

For example, a **fictional test card** with a regular price of **$42.99** and a clearance price of **$15.95** should retain both values and record **$15.95** as effective. Reversing their display order should not change that interpretation.

| Fictional part | Regular | Clearance | Effective |
| --- | ---: | ---: | ---: |
| DEMO123 | $42.99 | $15.95 | $15.95 |

This example demonstrates the extraction rule; it is not an observed offer or a measured business result.

## How it works

1. Open the configured results page in Chromium and allow a manual store or cookie-selection step.
2. Wait for product cards to appear and for their count to stabilize briefly.
3. Read each card's product information and associate visible prices with their own labels or nearby single-price wrappers.
4. Append observations to a history CSV and save a snapshot of the current run.
5. Follow the next-page control or a calculated page URL until the configured stopping conditions are reached.

The saved browser state can preserve cookies and local storage between sessions. It does not record collection progress or provide restart/resume behavior.

## Technologies and system design

| Technology | Role |
| --- | --- |
| Python | Coordinates navigation, maps extracted values, and writes CSV observations. |
| Playwright and Chromium | Load rendered listing pages and evaluate extraction logic in the browser. |
| JavaScript | Reads product-card markup and associates labels with individual price amounts. |
| CSV | Stores current-run and cumulative-history observations in a portable format. |
| Jupyter | Provides an alternative notebook interface to the same scraper code. |
| Node.js | Runs the offline JavaScript regression harness; it is not required by the scraper itself. |

The central design decision is to classify prices using local evidence. A shared container mentioning “Clearance” must not label every amount inside it as clearance. The corrected extractor also excludes hidden price elements, preserves equal regular and clearance amounts independently, and leaves ambiguous or conflicting categories blank.

## My contribution

I defined the collection requirements and the need for separate regular and clearance fields, supplied examples of the listing markup, and identified the clearance-extraction problem during development. The project evolved from an existing browser-based listing scraper into an Advance Auto Parts implementation. The current repository includes the subsequent price-association correction and offline regression checks.

Playwright supplies browser control; the project-specific work is the listing extraction, price interpretation, pagination and observation-storage workflow.

## Why it matters

Separate price fields make it possible to inspect regular and promotional observations without losing their meaning. Product links and part numbers provide a route back to the listed item, while timestamps distinguish observations made at different times.

The repository demonstrates the collection and interpretation workflow. It does not establish measured time savings, pricing accuracy across the retailer's catalog, or a production monitoring service.

## Current status and limitations

The corrected extractor passes **37 offline scenarios**, including price order, shared and separate containers, hidden elements, conflicting amounts and ambiguous labels. The tests execute the actual embedded JavaScript with a limited local DOM model. They do not establish current website compatibility or full browser behavior.

The historical default starts on **page 3** of a lift-support search and moves forward. The scraper has no product deduplication, restart/resume or automatic CSV schema migration. It does not capture store/ZIP columns or visit product-detail pages. Pagination, session handling and end-to-end live collection remain unverified for this public package.

The [implementation notes](docs/IMPLEMENTATION.md) explain the remaining behavior and reliability limits. Complete source, the matching notebook, fictional fixtures, and offline tests are included. [Project recreation documentation](docs/RECREATE.md) and [Codex continuation instructions](AGENTS.md) provide the technical setup separately. [Source provenance](docs/PROVENANCE.md) records the public-package changes.
