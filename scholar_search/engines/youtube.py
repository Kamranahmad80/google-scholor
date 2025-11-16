# engines/youtube.py
# YouTube search parser (basic HTML parsing, may require headless browser for stability)

from bs4 import BeautifulSoup
from urllib.parse import quote

try:
    from ..utils.http import get_html
except ImportError:
    from utils.http import get_html


def search_youtube(query, max_results=6):
    """
    Search YouTube and parse results.
    Note: YouTube relies heavily on dynamic content; basic parsing may be limited.
    Consider migrating to headless browser or API if stability is needed.
    
    Args:
        query (str): Search query
        max_results (int): Maximum number of results to return
        
    Returns:
        list: List of result dicts with title, url, source, snippet, type
    """
    url = f"https://www.youtube.com/results?search_query={quote(query)}"
    html = get_html(url)
    soup = BeautifulSoup(html, "lxml")

    results = []
    for a in soup.select("a#video-title")[:max_results]:
        title = a.get_text(strip=True)
        href = "https://www.youtube.com" + a.get("href")
        results.append({
            "title": title,
            "url": href,
            "source": "YouTube",
            "snippet": "",
            "type": "video",
        })
    return results
