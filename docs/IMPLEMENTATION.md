# Implementation and limitations

## Source flow

`aap_scraper.py` is self-contained. Constants define the URL, relative output paths, browser options and CSS selectors. `AAPZeroScroll` opens one Chromium context and one page, waits for listing readiness, evaluates `GRID_JS`, maps its results to CSV columns and navigates forward. `main()` owns the sequential page loop, an in-memory row list and a seen-URL guard.

The browser extractor reads `div[data-testid='dog-ear']` cards. Price candidates use the site's numeric-node class and price-box selectors. It associates visible price values with their own labels or a nearby wrapper that contains a single amount. An unrelated shared Clearance label does not classify every number. Equal regular and clearance values remain separate. Conflicting amounts within one category or unresolved shared labels yield blank categories. Fallback extraction scans dedicated single-price boxes, never the whole card.

The corrected JavaScript is embedded in the Python module and repeated exactly in the notebook. There is no separately loaded JavaScript dependency at runtime. Node.js is only the offline test execution host.

## Persistence and schema

Columns are `ts_utc`, `site`, `currency`, `itemtitle`, `part_number`, `product_url`, then raw/numeric pairs for regular, clearance and effective price. `USD` is a fixed label, not currency detection. Effective selects clearance if resolved; otherwise regular. Floating-point conversion is used for CSV numeric values, not currency arithmetic.

History appends each observation. The run snapshot is rewritten per page and after browser cleanup. The two files are not a transaction. Browser state is loaded if present and saved once after the 30-second manual step. State is not refreshed on every page or at shutdown and does not record scrape progress.

## Inherited limits retained in this package

- The default begins at page 3 and does not visit pages 1–2. It is a configured search, not a full-catalog crawl.
- No scrolling, detail-page visits, product deduplication or resume are implemented.
- Store/ZIP, stock, brand and image columns are absent. A product can have store-dependent pricing that the CSV alone does not describe.
- Class-based selectors can change. Stable card count does not prove price hydration is complete. An empty page ends the run without a retry.
- Pagination can fall back to incrementing the page query parameter. Changing URLs do not prove different product content.
- Existing history headers are never checked or migrated; schema mixing can corrupt interpretation.
- The run-snapshot fallback deletes the destination before rename if `os.replace` fails, so that fallback is not atomic.
- Cleanup happens before the final snapshot. Cleanup failure can skip the final save.
- The outer `RuntimeError` handler can enter a fallback and invoke `main()` again after an error, potentially duplicating history.
- Dedicated WAS/strikethrough selectors are not implemented. New markup may require a tested extractor change.
- Existing randomized user-agent strings and browser arguments were preserved; the repository does not claim that these prevent blocking.

## Validation boundary

The 37 synthetic cases cover both-price ordering, shared/separate containers, local labels, equal values, hidden elements, conflicting amounts and conservative fallback. Their fixtures use a fictional product and `example.invalid` links. The prices are chosen to make assertions readable, not to describe a retailer offer.

The harness uses a small DOM adapter with synthetic geometry and limited selectors. Python source compilation and notebook identity checks are also performed. No dependency installation, live browser session, session persistence or end-to-end CSV run was performed for this package. See `validation/offline-results.json` for reproducible per-case evidence.
