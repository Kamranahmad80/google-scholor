# engines/duckduckgo.py
# DuckDuckGo search engine parser

from bs4 import BeautifulSoup
from urllib.parse import quote
import logging

try:
    from ..utils.http import get_html
except ImportError:
    from utils.http import get_html

logger = logging.getLogger(__name__)


def search_duckduckgo(query, max_results=10):
    """
    Search DuckDuckGo and parse results.
    Note: DDG doesn't have public APIs, uses /html/ endpoint (use with caution).
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of result dicts with title, url, source, snippet, type
    """
    # Use lite version for better parsing without JavaScript
    url = f"https://duckduckgo.com/html/?q={quote(query)}&ia=web"
    html = get_html(url)
    
    if not html:
        logger.warning("DuckDuckGo: Failed to fetch HTML")
        return []
    
    soup = BeautifulSoup(html, "lxml")
    results = []
    
    # DDG HTML results use article tags and .result_title, .result_snippet
    for result in soup.select("div.result"):
        title_elem = result.select_one(".result_title a")
        snippet_elem = result.select_one(".result_snippet")
        
        if title_elem and title_elem.get("href"):
            title = title_elem.get_text(strip=True)
            url_result = title_elem.get("href", "")
            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ""
            
            if title and url_result:
                results.append({
                    "title": title,
                    "url": url_result,
                    "source": "DuckDuckGo",
                    "snippet": snippet[:200] if snippet else "",
                    "type": "web",
                })
                if len(results) >= max_results:
                    break
    
    # Fallback: Look for any clickable links in results
    if not results:
        for link in soup.select("a[href]"):
            href = link.get("href", "")
            if href and href.startswith("http") and "duckduckgo.com" not in href:
                title = link.get_text(strip=True)
                if title and len(title) > 3 and len(title) < 300:
                    results.append({
                        "title": title,
                        "url": href,
                        "source": "DuckDuckGo",
                        "snippet": "",
                        "type": "web",
                    })
                    if len(results) >= max_results:
                        break
    
    logger.info(f"DuckDuckGo: Found {len(results)} results for '{query}'")
    return results[:max_results]
