# pipeline/orchestrator.py
# Orchestrates parallel queries across multiple search engines with load balancing

from concurrent.futures import ThreadPoolExecutor, as_completed
import sys
import os
from pathlib import Path
import logging
import random

# Add parent directory to path for sibling package imports
parent_dir = str(Path(__file__).parent.parent)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Handle both relative and absolute imports
try:
    from ..engines.arxiv_api import search_arxiv
    from ..engines.openlibrary_api import search_openlibrary
    from ..engines.crossref_api import search_crossref
    from ..engines.doaj_api import search_doaj
    from ..engines.gutenberg_api import search_gutenberg
    from ..engines.ncbi_pubmed import search_ncbi_pubmed
    from ..engines.semantic_scholar import search_semantic_scholar
    from ..engines.openalex_api import search_openalex
    from .filters import apply_filters
    from .dedupe import dedupe
    from .ranking import rank
    from ..config import MAX_RESULTS_PER_ENGINE
except ImportError:
    from engines.arxiv_api import search_arxiv
    from engines.openlibrary_api import search_openlibrary
    from engines.crossref_api import search_crossref
    from engines.doaj_api import search_doaj
    from engines.gutenberg_api import search_gutenberg
    from engines.ncbi_pubmed import search_ncbi_pubmed
    from engines.semantic_scholar import search_semantic_scholar
    from engines.openalex_api import search_openalex
    from pipeline.filters import apply_filters
    from pipeline.dedupe import dedupe
    from pipeline.ranking import rank
    from config import MAX_RESULTS_PER_ENGINE

logger = logging.getLogger(__name__)

# Engine rotation strategies - 8 free APIs, all reliable and legal
ENGINE_POOLS = [
    # Pool 1: Academic papers focus
    [
        lambda q: search_arxiv(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_semantic_scholar(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_crossref(q, MAX_RESULTS_PER_ENGINE),
    ],
    # Pool 2: Books and biomedical focus
    [
        lambda q: search_openlibrary(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_ncbi_pubmed(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_gutenberg(q, MAX_RESULTS_PER_ENGINE),
    ],
    # Pool 3: Open access and metadata focus
    [
        lambda q: search_doaj(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_openalex(q, MAX_RESULTS_PER_ENGINE),
        lambda q: search_semantic_scholar(q, MAX_RESULTS_PER_ENGINE),
    ],
]


def aggregate(query, use_rotation=True):
    """
    Query multiple search engines in parallel with load balancing.
    Rotates engine selection to avoid repeating same source patterns.
    
    Args:
        query (str): User search query
        use_rotation (bool): Whether to rotate engine pool selection
        
    Returns:
        list: Ranked, deduplicated, filtered results from all engines
    """
    # Select which engine pool to use
    if use_rotation:
        funcs = random.choice(ENGINE_POOLS)
    else:
        funcs = ENGINE_POOLS[0]  # Default to primary pool
    
    logger.info(f"Querying {len(funcs)} search engines for: {query}")
    
    results = []
    errors = []
    
    # Use ThreadPoolExecutor with max 3 concurrent workers
    # This prevents overwhelming target servers
    with ThreadPoolExecutor(max_workers=3) as ex:
        futures = {}
        for i, f in enumerate(funcs):
            futures[ex.submit(f, query)] = f.__name__
        
        completed = 0
        for fut in as_completed(futures):
            completed += 1
            engine_name = futures[fut]
            try:
                engine_results = fut.result()
                if engine_results:
                    results.extend(engine_results)
                    logger.info(f"  {engine_name}: {len(engine_results)} results")
                else:
                    logger.warning(f"  {engine_name}: 0 results (possible block/empty results)")
            except Exception as e:
                error_msg = f"{engine_name}: {str(e)}"
                errors.append(error_msg)
                logger.error(f"  {error_msg}")

    logger.info(f"Total results before filtering: {len(results)}")
    
    filtered = apply_filters(results)
    logger.info(f"Results after filtering: {len(filtered)}")
    
    unique = dedupe(filtered)
    logger.info(f"Results after dedup: {len(unique)}")
    
    ranked = rank(unique)
    logger.info(f"Final ranked results: {len(ranked)}")
    
    return ranked
