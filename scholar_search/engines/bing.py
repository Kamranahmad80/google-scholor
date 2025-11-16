# engines/bing.py
# Bing search engine parser

from bs4 import BeautifulSoup
from urllib.parse import quote
import logging

try:
    from ..utils.http import get_html
except ImportError:
    from utils.http import get_html

logger = logging.getLogger(__name__)


def search_bing(query, max_results=10):
    """
    Search Bing and parse results.
    Uses multiple selector strategies for DOM resilience.
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of result dicts with title, url, source, snippet, type
    """
    url = f"https://www.bing.com/search?q={quote(query)}&count=30"
    html = get_html(url)
    
    if not html:
        logger.warning("Bing: Failed to fetch HTML")
        return []
    
    soup = BeautifulSoup(html, "lxml")
    results = []
    
    # Strategy 1: Modern Bing layout (li.b_algo h2 a)
    for a in soup.select("li.b_algo h2 a"):
        title = a.get_text(strip=True)
        href = a.get("href")
        if title and href:
            parent_li = a.find_parent("li")
            snippet_el = parent_li.select_one("div.b_caption p") if parent_li else None
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            results.append({
                "title": title,
                "url": href,
                "source": "Bing",
                "snippet": snippet[:200] if snippet else "",
                "type": "web",
            })
            if len(results) >= max_results:
                break
    
    # Strategy 2: Alternative Bing layout
    if not results:
        for item in soup.select("ol li"):
            link = item.select_one("a[href]")
            if link:
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and href and "bing.com" not in href:
                    snippet_el = item.select_one("p")
                    snippet = snippet_el.get_text(strip=True)[:200] if snippet_el else ""
                    results.append({
                        "title": title,
                        "url": href,
                        "source": "Bing",
                        "snippet": snippet,
                        "type": "web",
                    })
                    if len(results) >= max_results:
                        break
    
    # Strategy 3: Fallback to generic link extraction
    if not results:
        for link in soup.select("a[href]"):
            href = link.get("href", "")
            if href.startswith("http") and "bing.com" not in href:
                title = link.get_text(strip=True)
                if title and len(title) > 3 and len(title) < 300:
                    results.append({
                        "title": title,
                        "url": href,
                        "source": "Bing",
                        "snippet": "",
                        "type": "web",
                    })
                    if len(results) >= max_results:
                        break
    
    logger.info(f"Bing: Found {len(results)} results for '{query}'")
    return results[:max_results]
