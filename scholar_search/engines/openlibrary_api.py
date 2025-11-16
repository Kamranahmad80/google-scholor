# engines/openlibrary_api.py
# Open Library API for books (free, no authentication needed)

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

OPENLIBRARY_BASE = "https://openlibrary.org/search.json"


def search_openlibrary(query, max_results=10):
    """
    Search Open Library for books using their free API.
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    try:
        params = {
            "title": query,
            "limit": max_results,
            "has_fulltext": True,  # Only books with full text available
        }
        
        logger.info(f"Open Library: Querying for {query}")
        resp = requests.get(OPENLIBRARY_BASE, params=params, timeout=10)
        resp.raise_for_status()
        
        data = resp.json()
        results = []
        
        for doc in data.get("docs", []):
            title = doc.get("title", "")
            author = doc.get("author_name", ["Unknown"])[0] if doc.get("author_name") else "Unknown"
            
            # Get first edition key for read link
            edition_key = doc.get("edition_key", [None])[0]
            if edition_key:
                url = f"https://openlibrary.org/books/{edition_key}"
            else:
                key = doc.get("key", "")
                url = f"https://openlibrary.org{key}" if key else ""
            
            first_publish_year = doc.get("first_publish_year", "")
            snippet = f"By {author}. Published {first_publish_year}"
            
            if title and url:
                results.append({
                    "title": title,
                    "url": url,
                    "source": "Open Library",
                    "snippet": snippet,
                    "type": "web",
                })
        
        logger.info(f"Open Library: Found {len(results)} results for '{query}'")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"Open Library: Failed - {e}")
        return []
