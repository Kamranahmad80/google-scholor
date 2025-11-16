"""
NCBI PubMed API - Biomedical and life sciences literature
Free API without authentication. Searches PubMed Central for open-access articles.
"""

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

# NCBI asks for email and tool name in requests
NCBI_EMAIL = "scholar_search@research.edu"
NCBI_TOOL = "Scholar_MetaSearch"
NCBI_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


def search_ncbi_pubmed(query: str, max_results: int = 10) -> list:
    """
    Search NCBI PubMed for biomedical articles.
    Returns only open-access articles when possible.
    
    Args:
        query: Search query
        max_results: Maximum results to return
        
    Returns:
        List of normalized result dicts
    """
    try:
        logger.info(f"NCBI PubMed: Querying for {query}")
        
        # Add filter for open-access articles
        search_query = f'("{query}") AND ("open access"[Filter] OR free full text[sb])'
        
        # Step 1: Search to get UIDs
        search_url = f"{NCBI_BASE}/esearch.fcgi"
        search_params = {
            "db": "pubmed",
            "term": search_query,
            "retmax": min(max_results, 20),
            "rettype": "json",
            "email": NCBI_EMAIL,
            "tool": NCBI_TOOL,
        }
        
        search_resp = requests.get(search_url, params=search_params, timeout=10)
        search_resp.raise_for_status()
        search_data = search_resp.json()
        
        uids = search_data.get("esearchresult", {}).get("idlist", [])
        if not uids:
            logger.info(f"NCBI PubMed: Found 0 results for '{query}'")
            return []
        
        # Step 2: Fetch full records
        fetch_url = f"{NCBI_BASE}/efetch.fcgi"
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(uids[:max_results]),
            "rettype": "json",
            "email": NCBI_EMAIL,
            "tool": NCBI_TOOL,
        }
        
        fetch_resp = requests.get(fetch_url, params=fetch_params, timeout=10)
        fetch_resp.raise_for_status()
        fetch_data = fetch_resp.json()
        
        results = []
        articles = fetch_data.get("result", {}).get("uids", [])
        
        for uid in articles[:max_results]:
            if uid == "uids":  # Skip metadata key
                continue
            
            article = fetch_data["result"].get(uid, {})
            
            # Extract basic info
            title = article.get("title", "Untitled")
            abstract = article.get("abstract", "")
            authors = article.get("authors", [])
            
            # Build snippet from abstract or authors
            snippet = abstract[:200] if abstract else ""
            if authors:
                snippet = f"By {', '.join([a.get('name', '')[:20] for a in authors[:2]])}. {snippet}"
            
            # Try to find PubMed Central link (free full text)
            pmcid = article.get("pmcid", "")
            url = f"https://www.ncbi.nlm.nih.gov/pubmed/{uid}"
            
            if pmcid:
                # PMC articles are always free
                url = f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}"
            
            results.append({
                "title": title,
                "url": url,
                "source": "NCBI PubMed",
                "snippet": snippet,
                "type": "web",
            })
        
        logger.info(f"NCBI PubMed: Found {len(results)} results for '{query}'")
        return results
        
    except Exception as e:
        logger.error(f"NCBI PubMed error: {e}")
        return []
