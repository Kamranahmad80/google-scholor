# engines/crossref_api.py
# CrossRef API for research publications (free, no authentication needed)

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

CROSSREF_BASE = "https://api.crossref.org/v1/works"


def search_crossref(query, max_results=10):
    """
    Search CrossRef for research publications using their free API.
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    try:
        params = {
            "query": query,
            "rows": max_results,
            "sort": "relevance",
            "order": "desc",
        }
        
        # Add polite user agent as per CrossRef guidelines
        headers = {
            "User-Agent": "Scholar Meta-Search (mailto:scholar@example.com)"
        }
        
        logger.info(f"CrossRef: Querying for {query}")
        resp = requests.get(CROSSREF_BASE, params=params, headers=headers, timeout=10)
        resp.raise_for_status()
        
        data = resp.json()
        results = []
        
        for item in data.get("message", {}).get("items", []):
            title_list = item.get("title", [])
            title = title_list[0] if title_list else ""
            
            # Get DOI URL
            doi = item.get("DOI", "")
            url = f"https://doi.org/{doi}" if doi else ""
            
            # Get authors
            authors = item.get("author", [])
            author_str = ", ".join([f"{a.get('given', '')} {a.get('family', '')}".strip() for a in authors[:2]])
            
            # Get published date
            published = item.get("published-online", {}).get("date-parts", [[""]])[0][0]
            snippet = f"By {author_str}. Published {published}" if author_str else f"Published {published}"
            
            # Filter to only open access content
            is_open = item.get("is-open-access", False)
            
            if title and url and is_open:
                results.append({
                    "title": title,
                    "url": url,
                    "source": "CrossRef",
                    "snippet": snippet,
                    "type": "web",
                })
        
        logger.info(f"CrossRef: Found {len(results)} open-access results for '{query}'")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"CrossRef: Failed - {e}")
        return []
