# pipeline/ranking.py
# Comprehensive relevance ranking with multi-factor scoring

def score_item(item):
    """
    Score a result for ranking by relevance.
    Higher score = higher relevance and trust.
    
    Scoring factors:
    - Source trust: arXiv/NCBI/PubMed (+4), OpenAlex/Semantic Scholar (+3), others (+1-2)
    - Content type: PDF (+2), research paper (+3)
    - URL quality: short and descriptive URLs (+1)
    - Title quality: concise titles without noise (+2)
    """
    score = 0.0
    url = item["url"].lower()
    source = item.get("source", "").lower()
    title = item.get("title", "").lower()
    
    # ========== SOURCE TRUST SCORING ==========
    # Primary academic sources (highest trust)
    if "arxiv" in source:
        score += 4.0
    elif "ncbi" in source or "pubmed" in source:
        score += 4.0
    elif "semantic" in source:
        score += 3.5
    elif "openalex" in source:
        score += 3.5
    elif "crossref" in source:
        score += 3.0
    elif "doaj" in source:
        score += 3.0
    elif "openlibrary" in source:
        score += 2.5
    elif "gutenberg" in source:
        score += 2.0
    else:
        score += 1.0
    
    # ========== CONTENT TYPE SCORING ==========
    # PDF documents (usually full papers)
    if url.endswith(".pdf"):
        score += 2.0
    
    # Research indicators in URL
    if any(x in url for x in ["paper", "research", "study", "publication", "article"]):
        score += 1.5
    
    # ========== URL QUALITY SCORING ==========
    # Shorter, cleaner URLs are usually better
    url_length = len(url)
    if url_length < 80:
        score += 1.0
    elif url_length > 200:
        score -= 0.5
    
    # Avoid query parameters (often less reliable)
    if "?" in url and len(url.split("?")[1]) > 50:
        score -= 1.0
    
    # ========== TITLE QUALITY SCORING ==========
    title_len = len(title)
    
    # Ideal title length: 30-120 characters
    if 30 <= title_len <= 120:
        score += 1.5
    elif title_len > 200:
        score -= 1.0  # Suspiciously long titles
    elif title_len < 10:
        score -= 0.5  # Too short/vague
    
    # Penalize noise words
    noise_words = ["click here", "view pdf", "download", "error", "404", "not found"]
    if any(word in title for word in noise_words):
        score -= 2.0
    
    # ========== RELEVANCE BOOSTERS ==========
    # Boost academic/research indicators
    research_keywords = ["research", "study", "analysis", "review", "survey", "method"]
    keyword_count = sum(1 for word in research_keywords if word in title)
    score += (keyword_count * 0.5)
    
    # Store score for display (0-10 scale)
    normalized_score = min(10, max(0, score))
    item["relevance_score"] = round(normalized_score, 1)
    
    return score


def rank(items):
    """
    Sort results by relevance score (descending).
    
    Args:
        items (list): List of result dicts
        
    Returns:
        list: Ranked results (highest first)
    """
    # Score all items
    for item in items:
        score_item(item)
    
    # Sort by score descending
    return sorted(items, key=lambda x: x.get("relevance_score", 0), reverse=True)
