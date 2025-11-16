# engines/playwright_google.py
# Google search using requests-html for JavaScript rendering

from urllib.parse import quote
import logging

logger = logging.getLogger(__name__)

try:
    from requests_html import HTMLSession
    HAS_REQUESTS_HTML = True
except ImportError:
    HAS_REQUESTS_HTML = False


def search_google(query, max_results=10):
    """
    Search Google with requests-html (renders JavaScript).
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    if not HAS_REQUESTS_HTML:
        logger.error("requests-html not installed. Install with: pip install requests-html")
        return []
    
    url = f"https://www.google.com/search?q={quote(query)}&hl=en&num=20"
    
    try:
        session = HTMLSession()
        r = session.get(url, timeout=15)
        r.html.render(timeout=20)  # Render JavaScript
        
    except Exception as e:
        logger.error(f"Google: Failed to fetch/render - {e}")
        return []
    
    results = []
    
    try:
        # Extract results from rendered HTML
        for item in r.html.find('div[data-sokoban-container]'):
            link = item.find('a', first=True)
            if link and link.attrs.get('href'):
                href = link.attrs['href']
                if href.startswith('/'):
                    continue
                title = link.text.strip()
                snippet_elem = item.find('span', first=True)
                snippet = snippet_elem.text[:200].strip() if snippet_elem else ""
                
                if title:
                    results.append({
                        "title": title,
                        "url": href,
                        "source": "Google",
                        "snippet": snippet,
                        "type": "web",
                    })
                    if len(results) >= max_results:
                        break
    except Exception as e:
        logger.warning(f"Google: Error parsing results - {e}")
    
    logger.info(f"Google: Found {len(results)} results for '{query}'")
    return results[:max_results]