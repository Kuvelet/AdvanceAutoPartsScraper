# Source provenance and public-package adaptations

Prepared December 10, 2026. The canonical script is based on the complete local working price-classification correction authored December 9, 2026. That correction was developed separately from the preserved AAP-S05 historical baseline. This public package does not depend on the private archive.

`source-manifest.json` records relative source input names and SHA-256 values. Private chat IDs, personal workspace paths and historical transcripts are intentionally absent. The public source is original project code plus the already documented working correction; missing historical code was not invented.

## Changes made for this package

1. Replace the private-archive provenance header with references to public documentation. The canonical Python AST is identical to the existing corrected working source. The collection algorithm, constants, selectors, output schema and runner are unchanged.
2. Place that source at the repository root as `aap_scraper.py`. Regenerate an unexecuted `AdvanceAutoPartsScraper.ipynb` containing the same code and a public-facing introductory cell.
3. Add launchers that select the repository root as the current directory, a setup helper and notebook opener. Runtime output basenames remain unchanged. The new `run.py` entrypoint delegates to the complete canonical script.
4. Replace public test product titles, part identifiers and product/store URLs with a fictional product (`DEMO123`) and `example.invalid` links. Preserve all 37 regression scenario definitions. The original supplied retailer card is not published; the regular-card scenario now uses a clearly synthetic minimal card.
5. Extract the HTML-tree helpers and scenario builders needed by the offline suite. Keep the existing JavaScript DOM adapter unchanged. Replace private-archive preservation assertions with independent public source/notebook consistency checks.
6. Add a portfolio README, recreation and implementation documentation, dependency declarations, sample output, settings reference, ignore rules and this source manifest. These are newly authored supporting files.

## Sanitization

The selected scraper source contains no personal absolute paths, credentials or company databases. It retains public retailer URLs, CSS selectors and the historical search parameters. Synthetic fixtures remove the original selected-store product link and real product identity. Public samples contain only fictional observations. No browser state, runtime output, raw diagnostic HTML, personal environment, chat archive, secret or company dataset is bundled.

The local original source, working notebook, fixtures and archive were read only. `source-manifest.json` records their hashes for audit; offline preparation separately confirmed they were unchanged.

## Version and validation honesty

The source's original Python/package versions were unavailable. Dependency declarations are intentionally unpinned; no recovered or tested lockfile is claimed. Offline checks establish local syntax and fixture behavior, not current-site compatibility. The public README separates functional examples from measured business impact.
