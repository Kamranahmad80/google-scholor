"""
Simple HTTP utility for making requests to APIs.
No complex anti-bot logic needed for legitimate API usage.
"""

import requests
import logging

logger = logging.getLogger(__name__)

# Basic headers for API requests
DEFAULT_HEADERS = {
    "User-Agent": "Scholar-MetaSearch/1.0 (Educational; +https://github.com)",
    "Accept-Language": "en-US,en;q=0.9",
}

TIMEOUT_SECS = 10


def fetch_json(url: str, params: dict = None, timeout: int = TIMEOUT_SECS) -> dict:
    """
    Fetch JSON from a URL.
    
    Args:
        url: The URL to fetch from
        params: Query parameters (optional)
        timeout: Request timeout in seconds
        
    Returns:
        Parsed JSON as dict, or empty dict on failure
    """
    try:
        response = requests.get(
            url,
            params=params,
            headers=DEFAULT_HEADERS,
            timeout=timeout
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return {}


def fetch_xml(url: str, params: dict = None, timeout: int = TIMEOUT_SECS) -> str:
    """
    Fetch XML/text content from a URL.
    
    Args:
        url: The URL to fetch from
        params: Query parameters (optional)
        timeout: Request timeout in seconds
        
    Returns:
        Response text, or empty string on failure
    """
    try:
        response = requests.get(
            url,
            params=params,
            headers=DEFAULT_HEADERS,
            timeout=timeout
        )
        response.raise_for_status()
        return response.text
    except Exception as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return ""
