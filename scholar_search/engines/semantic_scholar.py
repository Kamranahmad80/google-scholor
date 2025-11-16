"""
Semantic Scholar API - AI-powered academic paper search
Free API without authentication. Returns high-quality academic papers.
"""

import requests
import logging

logger = logging.getLogger(__name__)

SEMANTIC_SCHOLAR_BASE = "https://api.semanticscholar.org/graph/v1/paper/search"


def search_semantic_scholar(query: str, max_results: int = 10) -> list:
    """
    Search Semantic Scholar for academic papers.
    Prioritizes papers with open-access PDF links.
    
    Args:
        query: Search query
        max_results: Maximum results to return
        
    Returns:
        List of normalized result dicts
    """
    try:
        logger.info(f"Semantic Scholar: Querying for {query}")
        
        params = {
            "query": query,
            "limit": min(max_results, 100),
            "fields": "paperId,title,abstract,url,openAccessPdf,year,authors",
        }
        
        response = requests.get(
            SEMANTIC_SCHOLAR_BASE,
            params=params,
            headers={"User-Agent": "Scholar-MetaSearch/1.0"},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        
        results = []
        papers = data.get("data", [])
        
        for paper in papers[:max_results]:
            title = paper.get("title", "Untitled")
            
            # Prefer open-access PDF link
            pdf_info = paper.get("openAccessPdf", {})
            url = pdf_info.get("url") if pdf_info else None
            
            if not url:
                # Fallback to paper URL
                url = paper.get("url", "")
            
            if not url:
                continue
            
            # Build snippet
            abstract = paper.get("abstract", "")
            year = paper.get("year", "")
            authors = paper.get("authors", [])
            
            snippet = abstract[:200] if abstract else ""
            if authors:
                author_names = ", ".join([a.get("name", "")[:20] for a in authors[:2]])
                snippet = f"By {author_names}"
                if year:
                    snippet += f" ({year})"
            
            results.append({
                "title": title,
                "url": url,
                "source": "Semantic Scholar",
                "snippet": snippet,
                "type": "web",
            })
        
        logger.info(f"Semantic Scholar: Found {len(results)} results for '{query}'")
        return results
        
    except Exception as e:
        logger.error(f"Semantic Scholar error: {e}")
        return []
