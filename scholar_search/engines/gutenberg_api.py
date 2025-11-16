# engines/gutenberg_api.py
# Project Gutenberg API for classic literature

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

GUTENBERG_BASE = "https://gutendex.com/books"


def search_gutenberg(query, max_results=10):
    """
    Search Project Gutenberg (via Gutendex API) for free books.
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    try:
        params = {
            "search": query,
        }
        
        logger.info(f"Project Gutenberg: Querying for {query}")
        resp = requests.get(GUTENBERG_BASE, params=params, timeout=10)
        resp.raise_for_status()
        
        data = resp.json()
        results = []
        
        for book in data.get("results", [])[:max_results]:
            title = book.get("title", "")
            
            # Get book ID for URL
            book_id = book.get("id", "")
            url = f"https://www.gutenberg.org/ebooks/{book_id}" if book_id else ""
            
            # Get author
            authors = book.get("authors", [])
            author_str = authors[0].get("name", "Unknown") if authors else "Unknown"
            
            cover_image = book.get("cover_image", "")
            
            snippet = f"By {author_str}. Classic literature free to read."
            
            if title and url:
                results.append({
                    "title": title,
                    "url": url,
                    "source": "Project Gutenberg",
                    "snippet": snippet,
                    "type": "web",
                    "cover": cover_image,  # Store cover image
                })
        
        logger.info(f"Project Gutenberg: Found {len(results)} results for '{query}'")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"Project Gutenberg: Failed - {e}")
        return []
