"""
OpenAlex API - Comprehensive research metadata
Free API without authentication. Searches for papers, authors, institutions.
"""

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

OPENALEX_BASE = "https://api.openalex.org/works"


def search_openalex(query: str, max_results: int = 10) -> list:
    """
    Search OpenAlex for research papers and publications.
    
    Args:
        query: Search query
        max_results: Maximum results to return
        
    Returns:
        List of normalized result dicts
    """
    try:
        logger.info(f"OpenAlex: Querying for {query}")
        
        # Use OpenAlex search endpoint
        params = {
            "search": query,
            "per-page": min(max_results, 50),
            "sort": "cited_by_count:desc",
        }
        
        response = requests.get(
            OPENALEX_BASE,
            params=params,
            headers={"User-Agent": "Scholar-MetaSearch/1.0 (Educational)"},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        results = []
        works = data.get("results", [])
        
        for work in works[:max_results]:
            # Extract basic metadata
            title = work.get("title", "Untitled")
            
            # Get URL (prefer PDF if available)
            url = work.get("doi", "")
            if url:
                url = f"https://doi.org/{url}"
            else:
                # Try landing page
                url = work.get("landing_page_url", "")
            
            if not url:
                continue
            
            # Build snippet
            abstract = work.get("abstract", "")
            publication_year = work.get("publication_year", "")
            cited_by = work.get("cited_by_count", 0)
            
            snippet = abstract[:200] if abstract else ""
            if publication_year:
                snippet = f"Published {publication_year}. " + snippet
            if cited_by > 0:
                snippet += f" (Cited {cited_by} times)"
            
            results.append({
                "title": title,
                "url": url,
                "source": "OpenAlex",
                "snippet": snippet,
                "type": "web",
            })
        
        logger.info(f"OpenAlex: Found {len(results)} results for '{query}'")
        return results
        
    except Exception as e:
        logger.error(f"OpenAlex error: {e}")
        return []
