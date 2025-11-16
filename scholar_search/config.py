# config.py
# Central configuration for Scholar Meta-Search

# ============================================
# HTTP & CONCURRENCY SETTINGS
# ============================================

# Timeouts (seconds)
TIMEOUT_SECS = 10  # Overall request timeout
ENGINE_TIMEOUT_SECS = 5  # Per-engine timeout
MAX_RESULTS_PER_ENGINE = 20  # Results to fetch per engine (increased from 10)

# Concurrency limits
MAX_WORKERS = 3  # Max parallel engine requests (don't exceed 4)
REQUEST_DELAYS = (0.3, 2.0)  # Min/max random delay between requests (seconds)

# ============================================
# ANTI-BOT DETECTION STRATEGIES
# ============================================

# User-Agent rotation is handled in utils/http.py (8 different browsers)
# Accept-Language rotation is handled in utils/http.py (5 locales)
# Referer rotation is handled in utils/http.py (5 sources + no-referer)
# Exponential backoff is enabled for 403/429/503 errors
# Engine rotation enabled in orchestrator.py (3 different engine pool orders)

# ============================================
# FILTERING CONFIGURATION
# ============================================

# Trusted open-access domains (whitelist)
TRUSTED_DOMAINS = [
    "arxiv.org",
    "archive.org",
    "openstax.org",
    "gutenberg.org",
    "ncbi.nlm.nih.gov",
    "doaj.org",
    "openlibrary.org",
    "doi.org",  # DOI resolver (used by CrossRef, DOAJ, OpenAlex)
    "openalex.org",  # OpenAlex direct
    "scholar.google.com",
    "researchgate.net",
    "github.com",
    "stackoverflow.com",
    "medium.com",
    "dev.to",
    "reddit.com/r/",
    ".edu",  # All .edu domains
    ".gov",  # All .gov domains
]

# Keywords indicating PDF or open-access content
PDF_KEYWORDS = [
    "pdf",
    "open access",
    "free",
    "preprint",
    "full text",
    "ebook",
    "free download",
    "free pdf",
    ".pdf",
]

# ============================================
# CACHING CONFIGURATION
# ============================================

# Caching (optional Redis/SQLite settings)
CACHE_ENABLED = False  # Set to True if Redis/SQLite available
CACHE_TTL_SECONDS = 3600  # 1 hour cache lifespan

# ============================================
# LOGGING CONFIGURATION
# ============================================

LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Configure logging for the application
import logging

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(),  # Console output
        # Optional: File logging
        # logging.FileHandler('scholar_search.log'),
    ]
)

