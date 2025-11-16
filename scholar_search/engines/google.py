# engines/google.py
# Google search engine parser (resilient to DOM changes)

from bs4 import BeautifulSoup
from urllib.parse import quote, urlparse, parse_qs
import logging

try:
    from ..utils.http import get_html
except ImportError:
    from utils.http import get_html

logger = logging.getLogger(__name__)


def extract_url_from_google(click_url):
    """Extract actual URL from Google's redirect link."""
    try:
        if "/url?q=" in click_url:
            # Extract the q parameter
            parsed = urlparse(click_url)
            params = parse_qs(parsed.query)
            if "q" in params and params["q"]:
                return params["q"][0]
    except:
        pass
    return click_url


def search_google(query, max_results=10):
    """
    Search Google and parse results.
    Uses multiple selector strategies to handle DOM changes.
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of result dicts with title, url, source, snippet, type
    """
    url = f"https://www.google.com/search?q={quote(query)}&hl=en&num=20"
    html = get_html(url)
    
    if not html:
        logger.warning("Google: Failed to fetch HTML")
        return []
    
    soup = BeautifulSoup(html, "lxml")
    results = []
    
    # Strategy 1: Look for all links in data-sokoban-container (modern Google 2024+)
    containers = soup.select("div[data-sokoban-container]")
    if containers:
        for container in containers:
            link = container.select_one("a[jsname][data-cbd]")
            if not link:
                link = container.select_one("a[href]")
            if link:
                href = link.get("href", "")
                if href and not href.startswith("/"):
                    title = link.get_text(strip=True)
                    snippet = ""
                    # Try to find snippet
                    snippet_el = container.select_one("span[data-sexp]")
                    if not snippet_el:
                        snippet_el = container.select_one("span")
                    if snippet_el:
                        snippet = snippet_el.get_text(strip=True)
                    if title:
                        results.append({
                            "title": title,
                            "url": href,
                            "source": "Google",
                            "snippet": snippet[:200] if snippet else "",
                            "type": "web",
                        })
                    if len(results) >= max_results:
                        break
    
    # Strategy 2: Fallback to legacy .g selectors
    if not results:
        for g in soup.select("div.g"):
            link = g.select_one("a[href]")
            if not link:
                continue
            href = link.get("href", "")
            if not href or href.startswith("/"):
                continue
            title_elem = g.select_one("h3")
            title = title_elem.get_text(strip=True) if title_elem else link.get_text(strip=True)
            snippet_el = g.select_one("span")
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            
            if title:
                results.append({
                    "title": title,
                    "url": href,
                    "source": "Google",
                    "snippet": snippet[:200] if snippet else "",
                    "type": "web",
                })
                if len(results) >= max_results:
                    break
    
    # Strategy 3: Find all article/div containers with links
    if not results:
        for article in soup.select("article, div[data-content-feature], div.Gd5Gd"):
            link = article.select_one("a[href]")
            if link:
                href = link.get("href", "")
                if href.startswith("http") and "google.com" not in href:
                    title = link.get_text(strip=True)
                    snippet_el = article.select_one("div")
                    snippet = snippet_el.get_text(strip=True)[:200] if snippet_el else ""
                    if title and len(title) < 300:
                        results.append({
                            "title": title,
                            "url": href,
                            "source": "Google",
                            "snippet": snippet,
                            "type": "web",
                        })
                        if len(results) >= max_results:
                            break
    
    # Strategy 4: Generic fallback - find all external links
    if not results:
        for link in soup.select("a[href]"):
            href = link.get("href", "")
            if "/url?q=" in href or (href.startswith("http") and "google.com" not in href):
                if "/url?q=" in href:
                    href = extract_url_from_google(href)
                if href and "google.com" not in href and href.startswith("http"):
                    title = link.get_text(strip=True)
                    if title and len(title) < 300:
                        results.append({
                            "title": title,
                            "url": href,
                            "source": "Google",
                            "snippet": "",
                            "type": "web",
                        })
                        if len(results) >= max_results:
                            break
    
    logger.info(f"Google: Found {len(results)} results for '{query}'")
    return results[:max_results]
