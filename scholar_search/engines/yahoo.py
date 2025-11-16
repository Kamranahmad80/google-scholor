# engines/yahoo.py
# Yahoo search engine parser

from bs4 import BeautifulSoup
from urllib.parse import quote
import logging

try:
    from ..utils.http import get_html
except ImportError:
    from utils.http import get_html

logger = logging.getLogger(__name__)


def search_yahoo(query, max_results=10):
    """
    Search Yahoo and parse results.
    Yahoo is less aggressive with bot detection, good fallback.
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of result dicts with title, url, source, snippet, type
    """
    url = f"https://search.yahoo.com/search?p={quote(query)}&pz=10"
    html = get_html(url)
    
    if not html:
        logger.warning("Yahoo: Failed to fetch HTML")
        return []
    
    soup = BeautifulSoup(html, "lxml")
    results = []
    
    # Strategy 1: Yahoo uses ol.searchCenterMiddle li structure
    for item in soup.select("ol.searchCenterMiddle li"):
        link = item.select_one("a[href]")
        if not link:
            continue
        
        title = link.get_text(strip=True)
        href = link.get("href", "")
        
        # Skip Yahoo internal links
        if not href or "yahoo.com" in href:
            continue
        
        # Find snippet
        snippet_el = item.select_one("div")
        snippet = ""
        if snippet_el:
            # Get text from div but exclude the title
            snippet_text = snippet_el.get_text(strip=True)
            # Remove title if it's in the snippet
            if snippet_text.startswith(title):
                snippet_text = snippet_text[len(title):].strip()
            snippet = snippet_text[:200]
        
        if title and href:
            results.append({
                "title": title,
                "url": href,
                "source": "Yahoo",
                "snippet": snippet,
                "type": "web",
            })
            if len(results) >= max_results:
                break
    
    # Strategy 2: Alternative Yahoo layout with .s structure
    if not results:
        for item in soup.select("div.s"):
            link = item.select_one("a.yschttl[href]")
            if not link:
                link = item.select_one("a[href]")
            if not link:
                continue
            
            title = link.get_text(strip=True)
            href = link.get("href", "")
            
            if href and "yahoo.com" not in href:
                snippet_el = item.select_one("p")
                snippet = snippet_el.get_text(strip=True)[:200] if snippet_el else ""
                results.append({
                    "title": title,
                    "url": href,
                    "source": "Yahoo",
                    "snippet": snippet,
                    "type": "web",
                })
                if len(results) >= max_results:
                    break
    
    # Strategy 3: Generic fallback
    if not results:
        for link in soup.select("a[href]"):
            href = link.get("href", "")
            if href.startswith("http") and "yahoo.com" not in href:
                title = link.get_text(strip=True)
                if title and len(title) > 3 and len(title) < 300:
                    results.append({
                        "title": title,
                        "url": href,
                        "source": "Yahoo",
                        "snippet": "",
                        "type": "web",
                    })
                    if len(results) >= max_results:
                        break
    
    logger.info(f"Yahoo: Found {len(results)} results for '{query}'")
    return results[:max_results]
