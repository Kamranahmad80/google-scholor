# pipeline/filters.py
# Filtering by trusted domains and open-access heuristics

try:
    from ..config import TRUSTED_DOMAINS, PDF_KEYWORDS
except ImportError:
    from config import TRUSTED_DOMAINS, PDF_KEYWORDS


def is_trusted(url):
    """Check if URL is from a trusted open-access domain."""
    return any(domain in url for domain in TRUSTED_DOMAINS)


def likely_open_access(title, url, snippet, source=""):
    """
    Check if content appears to be open-access based on keywords.
    
    If from trusted API source (arXiv, OpenAlex, etc), assume it's open-access.
    Otherwise, check for PDF/open-access keywords.
    """
    # These sources are known to only serve open-access content
    trusted_sources = ["arxiv", "openalex", "doaj", "ncbi", "pubmed", "gutenberg", "openlibrary", "semantic"]
    if any(src in source.lower() for src in trusted_sources):
        return True
    
    # For other sources, check keywords
    text = " ".join([title.lower(), url.lower(), (snippet or "").lower()])
    return any(k in text for k in PDF_KEYWORDS) or url.lower().endswith(".pdf")


def apply_filters(items):
    """
    Filter results to only include trusted, open-access sources.
    
    Args:
        items (list): List of result dicts
        
    Returns:
        list: Filtered results
    """
    filtered = []
    for it in items:
        # Check if URL is from trusted domain
        if is_trusted(it["url"]):
            # Check if content is open-access (pass source for context)
            if likely_open_access(
                it["title"], 
                it["url"], 
                it.get("snippet", ""),
                it.get("source", "")
            ):
                filtered.append(it)
    return filtered
