"""Settings reference only: this file is NOT loaded by the scraper.
Edit matching constants in aap_scraper.py and run tools/sync_notebook.py.
These preserve historical defaults, including page=3 and MAX_PAGES=500.
"""


START_URL = "https://shop.advanceautoparts.com/web/SearchResults?searchTerm=lift+support&filterValue=nVariant_categoryPath%3AP800%7CUser+Navigation%3ED20304%7CHoods%3E565%7CLift+Support&autoSuggest=true&recentSearch=false&popularSearch=false&docType=TOP_SEARCH_QUERIES&storeId=10151&catalogId=10051&langId=-1&page=3"

HEADLESS  = False

SITE_NAME = "advanceautoparts"

CURRENCY  = "USD"

WAIT_TIMEOUT_MS      = 30000

DOM_STABLE_WINDOW_MS = 900

READ_DELAY_SEC       = (1.0, 1.8)

PAGE_DELAY_SEC       = (3.1, 6.1)

MAX_PAGES          = 500

HISTORY_CSV        = "aap_parts_history.csv"

RUN_CSV            = "aap_parts_run.csv"

STORAGE_STATE_PATH = "aap_state.json"

ENABLE_DIAGNOSTICS = True

SELECTORS = {
    "card_list": "div[data-testid='dog-ear']",

    # Title
    "title_link": ".css-1bwgs0x a.css-1my37vd",
    "title_node": ".css-1bwgs0x p.css-tc4f3w",

    # Prices
    # Strict numeric nodes that carry the aria-label with the number (includes clearance & regular)
    "price_node_strict": "div.css-iib095",
    # Broader container around the price (often holds the 'Clearance' label)
    "price_container": "[data-testid='price-box'], .css-1qa1a31",

    # Part number
    "part_node": "span.css-scvhiv,[aria-label^='Part number']",

    # Next page
    "next_button": "a[rel='next'], a[aria-label*='Next']:not([aria-disabled='true']), button[aria-label*='Next']:not([disabled])",
}
