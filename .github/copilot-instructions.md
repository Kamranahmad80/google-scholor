# AI Coding Agent Instructions for Scholar Meta-Search

## Project Overview

**Scholar Meta-Search** is a lightweight, open-access focused meta-search engine that aggregates results from multiple search engines (DuckDuckGo, Bing, Google) without using APIs. It filters and ranks results to show only trusted, open-access materials through a Streamlit UI.

**Core Values**: No APIs, live fetching, ethical automation (polite headers/delays), open-access only.

---

## Architecture: The Four Layers

### Layer 1: Search Engines (`engines/`)

Each engine independently queries a search provider and parses results into a normalized schema:

```python
{
    "title": str,
    "url": str,
    "source": str,  # "DuckDuckGo", "Bing", "Google", "YouTube"
    "snippet": str,
    "type": str,    # "web" or "video"
}
```

**Critical Pattern**: Engine selectors are brittle. Use BeautifulSoup CSS selectors but always be prepared for DOM changes (see `engines/google.py` comments). Each engine should log selector mismatches for monitoring.

### Layer 2: Pipeline (`pipeline/orchestrator.py`)

Orchestrates parallel queries:

1. Dispatches all engines simultaneously via `ThreadPoolExecutor` (max 3 workers)
2. Collects results with exception handling (failing engines don't block others)
3. Chains results through: **filters → dedupe → ranking**

**Why this order**: Filter first (cheapest, removes noise), then dedupe (prevents duplicate work), then rank (final scoring).

### Layer 3: Post-Processing (`pipeline/{filters.py, dedupe.py, ranking.py}`)

- **Filters**: Whitelist-based (`config.TRUSTED_DOMAINS`) + heuristic checks (`likely_open_access()`)
- **Dedupe**: Canonicalize URLs (strip query/fragments), remove duplicates by canonical form
- **Ranking**: Simple scoring (domain trust +3, PDF +2, title conciseness +bonus)

### Layer 4: UI (`app.py`)

Streamlit renders tabs for Books/Papers and Videos. Filters apply post-aggregation if user checks "PDFs only".

---

## Data Flow: From Query to Display

```
User Query
    ↓
orchestrator.aggregate(query)
    ↓
Parallel threads to 3 engines
    ↓
Collect all results (with fallback on failures)
    ↓
apply_filters() → is_trusted() + likely_open_access()
    ↓
dedupe() → canonicalize URLs, remove duplicates
    ↓
rank() → score by domain/content/title
    ↓
Return ranked list
    ↓
Streamlit renders [title](url) links
```

**Key Decision**: Filtering before deduping is intentional—it's cheaper to filter before canonicalizing.

---

## Configuration: The Source of Truth

**File**: `config.py`

All environment-like settings live here:

- `TRUSTED_DOMAINS`: Whitelist of safe open-access domains (e.g., arxiv.org, .edu)
- `PDF_KEYWORDS`: Words in title/URL/snippet that hint at open-access content
- `USER_AGENT`, `TIMEOUT_SECS`, `ENGINE_TIMEOUT_SECS`: HTTP behavior
- `MAX_RESULTS_PER_ENGINE`: Cap per engine to control scale
- `CACHE_ENABLED`, `CACHE_TTL_SECONDS`: Optional caching (for future use)

**Convention**: All constants are uppercase. Booleans default to `False` for production safety (caching off by default).

---

## Polite Automation Practices

### HTTP Layer (`utils/http.py`)

Every request includes:

1. **Realistic User-Agent**: Mozilla-style string to avoid immediate bot detection
2. **Accept-Language**: "en-US,en;q=0.9"
3. **Random delay** (0.2–0.6s per request): Breaks bot patterns
4. **Per-request timeout** (10s): Prevents hangs

**Never**: Modify headers mid-stream or skip delays. This is a contract with search engines to remain respectful.

---

## Common Workflows

### Adding a New Search Engine

1. Create `engines/newengine.py` with a `search_newengine(query, max_results=10)` function
2. Return list of normalized dicts (see schema above)
3. Add to `orchestrator.aggregate()` in the `funcs` list
4. Update `config.py` if engine needs special selectors or timeout

**Example**: Adding DuckDuckGo took ~30 lines. Follow the pattern in `engines/duckduckgo.py`.

### Handling Selector Breakage

When a SERP parser fails:

1. **Log the failure** in your engine: `print(f"Engine query failed: {e}")`
2. **Check if it's temporary** (site down) or permanent (DOM changed)
3. **Update selectors** in the relevant `engines/` file
4. **Test locally**: `python -c "from engines.google import search_google; print(search_google('test'))"`
5. **Add fallback selectors** as comments for the next developer

### Tuning Filtering & Ranking

Edit `config.py` to:

- Add trusted domains (e.g., `"mit.edu"`)
- Add PDF keywords (e.g., `"lecture notes"`)
- Adjust scoring in `pipeline/ranking.py` (e.g., prefer arxiv over .edu)

**Rule of thumb**: Changes to `config.py` take effect immediately. Changes to ranking/filtering pipeline require local testing.

---

## Key Patterns & Conventions

### 1. Normalized Result Schema

All engines output: `{title, url, source, snippet, type}`. This contract is enforced nowhere; respect it anyway.

### 2. Exception Handling in Orchestrator

Engines that fail are silently skipped (try/except in `as_completed()` loop). Results aren't empty on one engine failure; the others fill the gap.

### 3. Canonicalization for Dedup

URLs like `https://arxiv.org/pdf/2401.12345` and `https://arxiv.org/pdf/2401.12345?v=1` are the same. `canonical_url()` removes query/fragments so dedup catches duplicates.

### 4. Domain Whitelist as Security Boundary

`config.TRUSTED_DOMAINS` is the primary filter. Only results matching these domains survive. If a new trusted source exists, add it here. **Do not bypass this in code.**

### 5. Optional Caching for Future

`CACHE_ENABLED` and `CACHE_TTL_SECONDS` are configured but not implemented. When adding caching (Redis/SQLite), cache the result of `aggregate()` with query as key, not individual engine calls (caching later in the pipeline is more efficient).

---

## Testing & Validation

### Manual Testing

```bash
# Test a single engine
python -c "from engines.duckduckgo import search_duckduckgo; print(search_duckduckgo('python book'))"

# Test the full pipeline
python -c "from pipeline.orchestrator import aggregate; print(aggregate('machine learning pdf'))"

# Run Streamlit UI
streamlit run scholar_search/app.py
```

### Unit Test Examples

```python
# tests/test_filters.py
from pipeline.filters import is_trusted, likely_open_access

def test_is_trusted():
    assert is_trusted("https://arxiv.org/paper.pdf")
    assert is_trusted("https://example.edu/resource")
    assert not is_trusted("https://piracy.com/books")

def test_likely_open_access():
    assert likely_open_access("Free PDF", "file.pdf", "")
    assert likely_open_access("", "", "open access content")
    assert not likely_open_access("Paywalled Article", "", "behind paywall")

# tests/test_dedupe.py
from pipeline.dedupe import canonical_url, dedupe

def test_canonical_url():
    url1 = "https://arxiv.org/pdf/2401.12345"
    url2 = "https://arxiv.org/pdf/2401.12345?v=1#page=2"
    assert canonical_url(url1) == canonical_url(url2)

def test_dedupe():
    items = [
        {"title": "Paper A", "url": "https://arxiv.org/a"},
        {"title": "Paper A v2", "url": "https://arxiv.org/a?v=1"},
        {"title": "Paper B", "url": "https://arxiv.org/b"},
    ]
    deduped = dedupe(items)
    assert len(deduped) == 2
```

---

## Troubleshooting & Edge Cases

### Selector Mismatches

If `engines/google.py` returns 0 results:

1. Check if Google SERP has changed (manually visit `https://google.com/search?q=test`)
2. Open browser DevTools, inspect CSS selectors: `.g`, `h3`, `a` elements
3. Update selectors in the engine file
4. Test with `python -c "from engines.google import search_google; print(search_google('test'))"`

### Results After Filtering = 0

This is often correct (no open-access matches), but debug with:

```python
from pipeline.orchestrator import aggregate
from pipeline.filters import apply_filters

items = aggregate("query")  # Before filtering
print(f"Total: {len(items)}")
for it in items:
    print(f"  {it['url']} - trusted: {is_trusted(it['url'])}, oa: {likely_open_access(...)}")
```

### Timeout or Slow Queries

- Check `TIMEOUT_SECS` (default 10s per request)
- Reduce `MAX_RESULTS_PER_ENGINE` (default 10) to speed up parsing
- Verify network connectivity (test one engine in isolation)

### YouTube Parser Breaking

YouTube relies heavily on client-side rendering. If `search_youtube()` returns 0 results:

- YouTube may have blocked basic HTML parsing
- Consider migrating to headless browser (Selenium/Puppeteer) or YouTube Data API
- For now, gracefully degrade: `aggregate_videos()` catches all exceptions

---

## Performance & Scalability Decisions

### No Database

- Results are fetched live per query (no persistent storage)
- Optional caching layer can store popular queries (e.g., "Python book" searched 100 times/day)
- Cache misses trigger fresh engine queries

### Parallelism Cap (3 Engines)

- ThreadPoolExecutor with `max_workers=3` limits concurrent requests
- Prevents overwhelming target sites and our own bandwidth
- Adding 4th engine? Increase to 4 workers (but test responsibly)

### Per-Engine Result Limit

- `MAX_RESULTS_PER_ENGINE=10` (default) means each engine sends max 10 results
- Reduces parsing time; most users don't scroll past first page
- Adjust in `config.py` if needed

### No Pagination

- UI doesn't paginate results (shows up to ~30 combined, filtered)
- If users demand pagination, implement in `app.py` + add new results fetch on "Load More"

---

## Deployment Checklist

- [ ] Set `CACHE_ENABLED=False` in production (enable only if Redis/SQLite is available)
- [ ] Verify `USER_AGENT` is realistic (don't use "bot" or "scraper")
- [ ] Test all engines manually before deploying
- [ ] Monitor selector mismatches (log every failed parse)
- [ ] Respect robots.txt on target sites (we do via delays + realistic headers)
- [ ] Document any SERP selector changes for future maintainers
- [ ] Deploy to Streamlit Cloud, Render, or Docker (see README.md)

---

## Quick Reference: Key Files

| File                       | Purpose                                           |
| -------------------------- | ------------------------------------------------- |
| `config.py`                | All configuration (domains, timeouts, keywords)   |
| `app.py`                   | Streamlit UI entry point                          |
| `engines/*.py`             | Individual search engine parsers                  |
| `pipeline/orchestrator.py` | Parallel dispatch & aggregation                   |
| `pipeline/filters.py`      | Whitelist + open-access heuristics                |
| `pipeline/dedupe.py`       | URL deduplication                                 |
| `pipeline/ranking.py`      | Result scoring & sorting                          |
| `utils/http.py`            | Shared HTTP utilities (headers, delays, timeouts) |

---

## Future Enhancements

- **Semantic filtering**: Use `sentence-transformers` to classify relevance and cluster results
- **Direct source endpoints**: Integrate arXiv, DOAJ, Internet Archive APIs (complementary to scrapers)
- **User accounts**: Saved lists, custom whitelists, alerts
- **Headless browser fallback**: For YouTube/JavaScript-heavy sites, use Selenium/Puppeteer
- **Redis caching**: Cache popular queries to reduce scraping load
- **Responsive UI**: Mobile-friendly Streamlit layout

---

## Questions for Developers

**When adding a feature, ask yourself:**

1. Does it respect `config.TRUSTED_DOMAINS`? (Security boundary)
2. Does it fit into the pipeline (engines → filters → dedupe → rank → UI)? (Architectural consistency)
3. Have I tested it with live queries? (Real SERP changes are frequent)
4. Does it include fallback/error handling? (Sites change; engines can fail gracefully)
5. Is it documented in `config.py` or code comments? (Future maintainer clarity)

---

**Last Updated**: November 2025  
**Maintainers**: AI Agents & Human Contributors
