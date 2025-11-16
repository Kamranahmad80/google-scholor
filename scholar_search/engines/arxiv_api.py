# engines/arxiv_api.py
# arXiv API for academic papers (free, no authentication needed)

import requests
import logging
from urllib.parse import quote

logger = logging.getLogger(__name__)

ARXIV_BASE = "http://export.arxiv.org/api/query?"


def search_arxiv(query, max_results=10):
    """
    Search arXiv for papers using their free API.
    
    Args:
        query (str): Search query
        max_results (int): Maximum results to return
        
    Returns:
        list: Results with title, url, source, snippet, type
    """
    try:
        # arXiv API query format
        search_query = f"search_query=all:{quote(query)}&start=0&max_results={max_results}&sortBy=relevance&sortOrder=descending"
        url = ARXIV_BASE + search_query
        
        logger.info(f"arXiv: Querying {url}")
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        
        results = []
        
        # Parse Atom feed
        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.content)
        
        # Define namespace
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        for entry in root.findall('atom:entry', ns):
            title_elem = entry.find('atom:title', ns)
            title = title_elem.text.strip() if title_elem is not None else ""
            
            # Get arXiv ID and build PDF URL
            id_elem = entry.find('atom:id', ns)
            arxiv_id = id_elem.text.split('/abs/')[-1] if id_elem is not None else ""
            
            summary_elem = entry.find('atom:summary', ns)
            summary = summary_elem.text.strip() if summary_elem is not None else ""
            
            if title and arxiv_id:
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
                results.append({
                    "title": title,
                    "url": pdf_url,
                    "source": "arXiv",
                    "snippet": summary[:200],
                    "type": "web",
                })
        
        logger.info(f"arXiv: Found {len(results)} results for '{query}'")
        return results[:max_results]
        
    except Exception as e:
        logger.error(f"arXiv: Failed - {e}")
        return []
