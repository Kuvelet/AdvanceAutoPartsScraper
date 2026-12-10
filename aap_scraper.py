# Advance Auto Parts listing scraper with corrected price association.
# Public packaging: see docs/PROVENANCE.md for source lineage and changes.
# Current website behavior has not been tested for this package.

# ==============================================================================
# Advance Auto Parts PLP Scraper • Titles + Part# + BOTH Regular & Clearance prices
# ==============================================================================

import os, csv, re, asyncio, random, time, urllib.parse as up
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Set
from playwright.async_api import async_playwright, TimeoutError as PWTimeoutError, Page, BrowserContext

# ------------------------- SETTINGS -------------------------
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

UA_POOL = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]
VIEWPORT_POOL = [
    {"width": 1400, "height": 900},
    {"width": 1536, "height": 864},
    {"width": 1600, "height": 900},
    {"width": 1366, "height": 768},
]

# ------------------------- SELECTORS (from your DOM) -------------------------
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

# ------------------------- Helpers -------------------------
def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def ensure_csv(path: str, headers: List[str]):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(headers)

def append_row(path: str, row: Dict[str, Any], headers: List[str]):
    write_header = not os.path.exists(path) or os.path.getsize(path) == 0
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        if write_header: w.writeheader()
        w.writerow(row)

def write_csv_atomic(path: str, headers: List[str], rows: List[Dict[str, Any]]):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = f"{path}.tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=headers); w.writeheader()
        for r in rows: w.writerow(r)
    try: os.replace(tmp, path)
    except Exception:
        if os.path.exists(path): os.remove(path)
        os.rename(tmp, path)

def parse_price(token: Optional[str]) -> Optional[float]:
    if not token: return None
    m = re.search(r'[\d,]+\.\d{2}', token or "")
    if not m: return None
    try: return float(m.group(0).replace(",",""))
    except: return None

async def read_pause():   await asyncio.sleep(random.uniform(*READ_DELAY_SEC))
async def page_pause():   await asyncio.sleep(random.uniform(*PAGE_DELAY_SEC))

# ------------------------- DOM readiness -------------------------
async def wait_for_cards(page: Page, timeout_ms: int, stable_window_ms: int):
    await page.wait_for_function(
        """(sel)=>document.querySelectorAll(sel).length>0""",
        arg=SELECTORS["card_list"],
        timeout=timeout_ms
    )
    last = -1
    stable_since = time.time()
    t0 = time.time()
    while True:
        curr = await page.evaluate("""(sel)=>document.querySelectorAll(sel).length""", SELECTORS["card_list"])
        now = time.time()
        if curr == last:
            if (now - stable_since) * 1000 >= stable_window_ms: break
        else:
            stable_since = now; last = curr
        if (now - t0) * 1000 > (timeout_ms + 5000): break
        await asyncio.sleep(0.12)

# ------------------------- Extraction (classify BOTH prices) -----------------
GRID_JS = r"""
// Working price extractor, authored 2026-12-09. Not recovered conversation code.
(S) => {
  const toAbs = (href) => { try { return new URL(href, location.href).toString(); } catch { return href || null; } };
  const text = (el) => (el ? (el.textContent || "").replace(/\s+/g, " ").trim() : null);
  const isVis = (el) => {
    if (!el) return false;
    const cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || cs.display === "none") return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const hidden = (el) => {
    const cs = getComputedStyle(el);
    return el.getAttribute("hidden") !== null || cs.display === "none" ||
      cs.visibility === "hidden" || cs.visibility === "collapse";
  };
  const visibleText = (node) => {
    if (node.nodeType === 3) return node.textContent || "";
    if (node.nodeType !== 1 || hidden(node)) return "";
    return Array.from(node.childNodes).map(visibleText).join("");
  };
  const visiblePrice = (el, root) => {
    for (let p = el; p; p = p.parentElement) {
      if (hidden(p)) return false;
      if (p === root) return isVis(el);
    }
    return false;
  };
  const tokens = (el) => visibleText(el).replace(/\s+/g, "").match(/\$[\d,]+\.\d{2}/g) || [];
  const amount = (el) => {
    const values = tokens(el);
    // A numeric candidate must not itself combine several prices.
    if (values.length > 1) return null;
    const aria = (el.getAttribute("aria-label") || "").trim();
    if (/^\d+(?:\.\d{2})?$/.test(aria)) return `$${Number(aria).toFixed(2)}`;
    return values.length === 1 ? values[0] : null;
  };
  const label = (el) => {
    const value = visibleText(el);
    const clearance = /\bclearance\b/i.test(value);
    const regular = /\bregular\b/i.test(value);
    if (clearance && regular) return "ambiguous";
    return clearance ? "clearance" : (regular ? "regular" : null);
  };
  const pricesFor = (root) => {
    const strict = Array.from(root.querySelectorAll(S.price_node_strict))
      .filter(n => visiblePrice(n, root));
    // Nested strict wrappers must not duplicate their own numeric descendants.
    const leaves = strict.filter(n => !strict.some(other => other !== n && n.contains(other)));
    const nearestBox = (node) => {
      for (let p = node; p && p !== root; p = p.parentElement) {
        if (p.matches(S.price_container)) return p;
      }
      return null;
    };
    const entries = leaves.map(node => {
      const box = nearestBox(node);
      let kind = label(node);
      // Borrow a sibling label only from a scope containing this price alone.
      // Never read all card text or cross the nearest explicit price-box boundary.
      if (!kind && box && box !== node) {
        for (let p = node.parentElement; p && p !== root; p = p.parentElement) {
          if (leaves.filter(n => p.contains(n)).length !== 1 || tokens(p).length > 1) break;
          kind = label(p);
          if (kind || p === box) break;
        }
      }
      return {node, box, kind, value: amount(node)};
    });
    const values = {regular: new Map(), clearance: new Map()};
    const addValue = (kind, value) => {
      if (!value || !values[kind]) return;
      // Compare equivalent money tokens without commas or leading zeroes,
      // retaining the first raw spelling. No floating-point comparison needed.
      const key = value.slice(1).replace(/,/g, "").replace(/^0+(?=\d)/, "");
      if (!values[kind].has(key)) values[kind].set(key, value);
    };
    for (const entry of entries) {
      let kind = entry.kind;
      if (!kind) {
        // An unassociated shared Clearance label cannot identify either amount.
        const boxLabel = entry.box ? label(entry.box) : null;
        const assignedClearance = entries.some(other => other.box === entry.box && other.kind === "clearance");
        if ((boxLabel === "clearance" || boxLabel === "ambiguous") && !assignedClearance) continue;
        kind = "regular";
      }
      addValue(kind, entry.value);
    }
    // A fallback can read one amount in a dedicated price box with no strict
    // numeric nodes. Do not rescan a composite box or resurrect a hidden node.
    const boxes = Array.from(root.querySelectorAll(S.price_container)).filter(b => visiblePrice(b, root));
    for (const box of boxes) {
      if (box.querySelectorAll(S.price_node_strict).length || box.matches(S.price_node_strict)) continue;
      if (boxes.some(other => other !== box && box.contains(other))) continue;
      const value = amount(box);
      const kind = label(box) || "regular";
      addValue(kind, value);
    }
    // Distinct conflicting amounts in a category are ambiguous; DOM order is
    // not a pricing rule. Equal-valued regular and clearance remain independent.
    const unique = values => values.size === 1 ? Array.from(values.values())[0] : null;
    return {regular: unique(values.regular), clearance: unique(values.clearance)};
  };

  const cards = Array.from(document.querySelectorAll(S.card_list));
  const out = [];
  for (const root of cards) {
    if (!isVis(root)) continue;

    // Title + URL
    let title = null, href = null;
    const p = root.querySelector(S.title_node);
    if (p) title = p.getAttribute("title") || text(p) || null;
    const a = root.querySelector(S.title_link);
    if (a) {
      href = toAbs(a.getAttribute("href"));
      if (!title) {
        const maybeP = a.querySelector("p") || a;
        title = maybeP.getAttribute("title") || text(maybeP) || title;
      }
    }

    const prices = pricesFor(root);
    const priceRegRaw = prices.regular;
    const priceClearRaw = prices.clearance;

    // Part number
    let part = null;
    const pnEl = root.querySelector(S.part_node);
    if (pnEl) {
      const aria = pnEl.getAttribute("aria-label") || "";
      const ariaMatch = aria.match(/Part number\s+(.+)/i);
      if (ariaMatch && ariaMatch[1]) {
        part = ariaMatch[1].replace(/\s+/g,"");
      }
      if (!part) {
        const t = (pnEl.textContent || "");
        const m = t.match(/Part\s*#\s*([A-Za-z0-9\-._\/ ]+)/i);
        if (m && m[1]) part = m[1].trim();
      }
    }

    const priceEffRaw = priceClearRaw || priceRegRaw;
    out.push({
      title: title || null,
      part_number: part || null,
      product_url: href || null,
      price_regular_raw: priceRegRaw || null,
      price_clearance_raw: priceClearRaw || null,
      price_effective_raw: priceEffRaw || null,
    });
  }
  return { mode: "cards", items: out };
}
"""

# Next detection or page=++
NEXT_HREF_JS = r"""
(S) => {
  const a = document.querySelector(S.next_button);
  if (a) {
    if (a.tagName.toLowerCase() === "a") {
      try { return new URL(a.getAttribute("href"), location.href).toString(); }
      catch { return a.getAttribute("href"); }
    }
    return "__CLICK__";
  }
  return null;
}
"""

# ------------------------- Diagnostics ---------------------------------------
async def dump_diag_cards(page: Page):
    if not ENABLE_DIAGNOSTICS:
        return
    try:
        html = await page.evaluate("""
        (sel) => {
          const cards = Array.from(document.querySelectorAll(sel))
            .slice(0, 5)
            .map(el => el.outerHTML);
          return cards.join('\\n\\n<!-- === sep === -->\\n\\n');
        }
        """, SELECTORS["card_list"])
        with open("diag_cards.html","w",encoding="utf-8") as f:
            f.write(html)
        print("[DIAG] Wrote diag_cards.html (first cards).")
    except Exception as e:
        print(f"[DIAG] Could not write diag_cards.html: {e}")

# ------------------------- Scraper class & Runner ----------------------------
class AAPZeroScroll:
    def __init__(self, headless=True):
        self.headless = headless
        self._pw = None
        self._browser = None
        self.ctx: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def _new_context(self):
        if self.ctx: await self.ctx.close()
        ua = random.choice(UA_POOL)
        vp = random.choice(VIEWPORT_POOL)
        storage = STORAGE_STATE_PATH if os.path.exists(STORAGE_STATE_PATH) else None
        self.ctx = await self._browser.new_context(
            user_agent=ua,
            viewport=vp,
            timezone_id="America/New_York",
            locale="en-US",
            extra_http_headers={"Accept-Language":"en-US,en;q=0.9"},
            storage_state=storage,
            ignore_https_errors=True
        )
        self.page = await self.ctx.new_page()
        await self.page.add_init_script("() => { Object.defineProperty(navigator,'webdriver',{get:()=>false}); }")

    async def start(self):
        self._pw = await async_playwright().start()
        self._browser = await self._pw.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled","--no-sandbox"]
        )
        await self._new_context()

        print("\n" + "="*78)
        print("Manual step: accept cookies / set ZIP or store (30 seconds).")
        print("="*78 + "\n")

        await self.page.goto(START_URL, wait_until="domcontentloaded", timeout=60000)
        await asyncio.sleep(30)
        try: await self.ctx.storage_state(path=STORAGE_STATE_PATH)
        except: pass

    async def stop(self):
        if self.ctx: await self.ctx.close()
        if self._browser: await self._browser.close()
        if self._pw: await self._pw.stop()

    async def scrape_current_page(self) -> List[Dict[str, Any]]:
        try:
            await wait_for_cards(self.page, WAIT_TIMEOUT_MS, DOM_STABLE_WINDOW_MS)
        except PWTimeoutError:
            print("[WARN] No product cards detected within timeout.")

        await read_pause()
        payload = await self.page.evaluate(GRID_JS, SELECTORS)
        await dump_diag_cards(self.page)

        items = payload.get("items", [])
        print(f"[INFO] Items on page: {len(items)}")

        out: List[Dict[str, Any]] = []
        for r in items:
            out.append({
                "ts_utc": utc_now_iso(),
                "site": SITE_NAME,
                "currency": CURRENCY,
                "itemtitle": r.get("title"),
                "part_number": r.get("part_number"),
                "product_url": r.get("product_url"),

                "price_regular_raw": r.get("price_regular_raw"),
                "price_regular_numeric": parse_price(r.get("price_regular_raw")),
                "price_clearance_raw": r.get("price_clearance_raw"),
                "price_clearance_numeric": parse_price(r.get("price_clearance_raw")),
                "price_effective_raw": r.get("price_effective_raw"),
                "price_effective_numeric": parse_price(r.get("price_effective_raw")),
            })
        return out

    async def find_next(self) -> Optional[str]:
        try:
            nxt = await self.page.evaluate(NEXT_HREF_JS, SELECTORS)
            if nxt: return nxt
        except Exception:
            pass
        # Fallback: increment page= param
        try:
            url = up.urlsplit(self.page.url)
            qs = dict(up.parse_qsl(url.query))
            curr = int(qs.get("page", "1"))
            qs["page"] = str(curr + 1)
            new_qs = up.urlencode(qs, doseq=True)
            next_url = up.urlunsplit((url.scheme, url.netloc, url.path, new_qs, url.fragment))
            return next_url
        except Exception:
            return None

    async def go_next(self, next_token: str) -> bool:
        old_url = self.page.url
        try:
            if next_token == "__CLICK__":
                link = self.page.locator(SELECTORS["next_button"]).first
                await link.wait_for(state="visible", timeout=2500)
                await read_pause()
                await link.click(timeout=2500, force=False)
                await self.page.wait_for_url(lambda u: u != old_url, timeout=6000)
                return True
            elif isinstance(next_token, str) and next_token:
                await page_pause()
                await self.page.goto(next_token, wait_until="domcontentloaded", timeout=60000)
                return self.page.url != old_url
        except Exception:
            return False
        return False

async def main():
    headers = [
        "ts_utc","site","currency",
        "itemtitle","part_number","product_url",
        "price_regular_raw","price_regular_numeric",
        "price_clearance_raw","price_clearance_numeric",
        "price_effective_raw","price_effective_numeric"
    ]
    ensure_csv(HISTORY_CSV, headers)
    ensure_csv(RUN_CSV, headers)

    scraper = AAPZeroScroll(headless=HEADLESS)
    results: List[Dict[str, Any]] = []
    seen_urls: Set[str] = set()

    try:
        await scraper.start()

        page_idx = 1
        while page_idx <= MAX_PAGES:
            curr_url = scraper.page.url
            if curr_url in seen_urls:
                print(f"[STOP] URL already seen (loop safeguard): {curr_url}")
                break
            seen_urls.add(curr_url)

            print(f"\n===== Page {page_idx} | {curr_url} =====")
            batch = await scraper.scrape_current_page()

            for rec in batch:
                results.append(rec)
                append_row(HISTORY_CSV, rec, headers)
            write_csv_atomic(RUN_CSV, headers, results)

            print(f"[INFO] Page {page_idx}: captured {len(batch)} items. Total so far: {len(results)}.")

            if len(batch) == 0:
                print("[STOP] 0 items on page; assuming end of results.")
                break

            next_token = await scraper.find_next()
            if not next_token:
                print("[STOP] No Next detected and could not compute next URL. Done.")
                break

            changed = await scraper.go_next(next_token)
            if not changed:
                print("[STOP] Could not navigate to next page (URL unchanged). Done.")
                break

            page_idx += 1
            await page_pause()

        print(f"[INFO] Extracted {len(results)} total items across {page_idx} page(s).")

    finally:
        await scraper.stop()
        write_csv_atomic(RUN_CSV, headers, results)
        print(f"\nScraping complete. {len(results)} rows written to {RUN_CSV}.")

# Jupyter/script-safe runner
if __name__ == "__main__":
    import sys, asyncio
    try:
        if "ipykernel" in sys.modules:
            try:
                import nest_asyncio; nest_asyncio.apply()
            except Exception: pass
            asyncio.get_event_loop().run_until_complete(main())
        else:
            asyncio.run(main())
    except RuntimeError:
        import nest_asyncio; nest_asyncio.apply()
        asyncio.get_event_loop().run_until_complete(main())
