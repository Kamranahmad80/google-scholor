# Scholar Meta-Search 📚

A lightweight, open-access focused meta-search engine that aggregates results from **8 free APIs** (no API keys required) and displays clean, legal links from trusted academic sources. Beautiful card-based UI with instant results.

**🌐 Live Demo:** [https://gooogle-scholor.streamlit.app/](https://gooogle-scholor.streamlit.app/)

## ✨ Features

- **8 Free APIs**: arXiv, Open Library, CrossRef, DOAJ, Project Gutenberg, NCBI PubMed, Semantic Scholar, OpenAlex
- **No Authentication**: All sources work without API keys or rate limits (for typical use)
- **Live Results**: Fetches fresh data on every search
- **Beautiful UI**: Card-based layout with source badges and colors
- **Open-Access Only**: Filters for legitimate, free materials
- **Lightning Fast**: Parallel queries across all sources (3-5 seconds)

## 🚀 Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run Locally

```bash
# Run the Streamlit app
streamlit run scholar_search/app.py
```

Open your browser to `http://localhost:8501`.

## 📚 Data Sources (8 APIs)

| Source                | Type            | Coverage                               |
| --------------------- | --------------- | -------------------------------------- |
| **arXiv**             | Academic Papers | Physics, CS, Math, etc.                |
| **Open Library**      | Books           | Millions of books with free links      |
| **CrossRef**          | Publications    | Research papers (open-access filtered) |
| **DOAJ**              | Journals        | 20,000+ open-access journals           |
| **Project Gutenberg** | Classics        | 70,000+ free books + cover images      |
| **NCBI PubMed**       | Biomedical      | Life sciences & medical research       |
| **Semantic Scholar**  | AI Search       | AI-powered academic paper search       |
| **OpenAlex**          | Metadata        | Comprehensive research metadata        |

## 📁 Project Structure

```
scholar_search/
├── app.py                      # Beautiful Streamlit UI (cards, badges)
├── config.py                   # Central configuration
├── engines/                    # 8 Free API Integrations
│   ├── arxiv_api.py
│   ├── openlibrary_api.py
│   ├── crossref_api.py
│   ├── doaj_api.py
│   ├── gutenberg_api.py
│   ├── ncbi_pubmed.py
│   ├── semantic_scholar.py
│   └── openalex_api.py
├── pipeline/                   # Result Processing
│   ├── orchestrator.py         # Parallel API dispatch
│   ├── filters.py              # Domain whitelist
│   ├── dedupe.py               # URL deduplication
│   └── ranking.py              # Relevance ranking
└── utils/
    └── http.py                 # Simple HTTP utilities
```

## 🏗️ Architecture

### Query Flow

```
User Search Query
        ↓
Orchestrator (3 pools of APIs)
        ↓
Parallel ThreadPoolExecutor (max 3 workers)
        ↓
All 8 APIs queried simultaneously
        ↓
Results aggregated → filtered → deduplicated → ranked
        ↓
Beautiful cards displayed in Streamlit
```

### Key Components

#### `engines/` - 8 Free API Integrations

Each engine:

- Takes query string and max results
- Makes HTTP request to free API (no auth required)
- Parses response (JSON/XML/Atom)
- Returns normalized results: `{title, url, source, snippet, type}`

#### `orchestrator.py`

- Manages 3 engine pools for load balancing
- Dispatches all APIs in parallel
- Collects results with timeout handling
- Chains: filters → dedupe → ranking

#### `filters.py`

- Domain whitelist (trusted sources only)
- Open-access heuristics
- Removes spam/low-quality results

#### `dedupe.py`

- Canonicalizes URLs
- Removes duplicate entries

#### `ranking.py`

- Scores by domain trust, content type, recency
- Returns sorted results

## ⚙️ Configuration

Edit `config.py`:

```python
TRUSTED_DOMAINS = [
    "arxiv.org", "openlibrary.org", "doi.org",
    "pubmed.ncbi.nlm.nih.gov", "semanticscholar.org",
    ".edu", ".org", ...
]

PDF_KEYWORDS = ["pdf", "free", "open access", "preprint", ...]
MAX_RESULTS_PER_ENGINE = 10
TIMEOUT_SECS = 10
```

## 🧪 Testing

```bash
# Test individual API
python -c "from scholar_search.engines.arxiv_api import search_arxiv; print(search_arxiv('machine learning'))"

# Test full pipeline
python -c "from scholar_search.pipeline.orchestrator import aggregate; print(aggregate('python book'))"

# Run pytest
pytest -v
```

## 🌐 Deployment

### Streamlit Cloud

```bash
# Push to GitHub, then:
# 1. Go to https://streamlit.io/cloud
# 2. Connect repo → select app.py
# 3. Deploy
```

### Docker

```bash
docker build -t scholar-search .
docker run -p 8501:8501 scholar-search
```

### Requirements

- Python 3.9+
- streamlit
- requests
- beautifulsoup4

## ⚡ Performance

- **Response Time**: 3-5 seconds for full search
- **Concurrent Requests**: 3 parallel (ThreadPoolExecutor)
- **Results per API**: 10 max (configurable)
- **No Database**: Live fetching only

## 🐛 Troubleshooting

### "0 results found"

- Normal for very specific queries
- Try: broader terms, different keywords
- Check that API sources are up (manually test URLs)

### Slow responses

- Reduce `MAX_RESULTS_PER_ENGINE` in config.py
- Reduce timeout if needed

### New API added but not showing

- Verify import in `orchestrator.py`
- Check it's added to `ENGINE_POOLS`
- Test API directly

## 🔮 Future Enhancements

- AI Classification: Semantic filtering + clustering
- User Accounts: Saved searches, custom sources
- Cover Images: Display book covers/thumbnails
- Mobile: Responsive design
- Caching: Redis cache for popular searches
- Advanced Filters: Publication year, language, author

## 📄 License

MIT

## ⚖️ Disclaimer

This tool aggregates open-access materials only. Users are responsible for verifying content legality and respecting copyright laws in their jurisdiction. All APIs used are free and publicly documented.
