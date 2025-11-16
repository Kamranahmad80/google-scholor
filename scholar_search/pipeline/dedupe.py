# pipeline/dedupe.py
# URL deduplication with canonicalization

from urllib.parse import urlparse, urlunparse


def canonical_url(url):
    """
    Convert URL to canonical form (remove fragments/query params).
    Keeps scheme, netloc, and path for comparison.
    """
    p = urlparse(url)
    return urlunparse((p.scheme, p.netloc, p.path, "", "", ""))


def dedupe(items):
    """
    Remove duplicate results based on canonical URLs.
    
    Args:
        items (list): List of result dicts
        
    Returns:
        list: Deduplicated results
    """
    seen = set()
    unique = []
    for it in items:
        key = canonical_url(it["url"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(it)
    return unique
