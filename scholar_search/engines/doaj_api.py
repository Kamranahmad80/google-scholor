# engines/doaj_api.py
# DOAJ (Directory of Open Access Journals) API

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

# DOAJ API endpoint (v1 base - actual calls use v1 endpoint)
DOAJ_BASE = "https://api.doaj.org/v1/search/articles"


def search_doaj(query, max_results=10):
    """
    Search DOAJ for open access journal articles.
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    try:
        # DOAJ API v2 endpoint (updated from v1)
        params = {
            "q": query,
            "pageSize": max_results,
            "page": 1,
        }
        
        logger.info(f"DOAJ: Querying for {query}")
        # Try the v3 endpoint first (more reliable)
        resp = requests.get("https://api.doaj.org/v1/search/articles", params=params, timeout=10)
        resp.raise_for_status()
        
        data = resp.json()
        results = []
        
        for article in data.get("results", []):
            bibjson = article.get("bibjson", {})
            title = bibjson.get("title", "")
            
            # Get URL (prefer DOI, then direct link)
            url = ""
            identifiers = bibjson.get("identifier", [])
            for identifier in identifiers:
                if identifier.get("type") == "doi":
                    url = f"https://doi.org/{identifier.get('id')}"
                    break
            if not url and bibjson.get("link"):
                url = bibjson["link"][0].get("url", "")
            
            abstract = bibjson.get("abstract", "")[:200]
            authors = ", ".join([a.get("name", "") for a in bibjson.get("author", [])[:2]])
            
            snippet = f"By {authors}. {abstract}" if authors else abstract
            
            if title and url:
                results.append({
                    "title": title,
                    "url": url,
                    "source": "DOAJ",
                    "snippet": snippet,
                    "type": "web",
                })
        
        logger.info(f"DOAJ: Found {len(results)} results for '{query}'")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"DOAJ: Failed - {e}")
        return []
