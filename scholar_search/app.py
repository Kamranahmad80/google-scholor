# app.py
# Streamlit UI for Scholar Meta-Search with beautiful card-based layout

import sys
import os
from pathlib import Path
from urllib.parse import urlparse

# Add the scholar_search directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
from pipeline.orchestrator import aggregate

st.set_page_config(
    page_title="Scholar Meta-Search",
    page_icon="📚",
    layout="wide",
)

# Initialize session state for caching results
if "last_query" not in st.session_state:
    st.session_state.last_query = None
if "cached_results" not in st.session_state:
    st.session_state.cached_results = []

# Custom CSS for clean, readable cards
st.markdown("""
    <style>
    .result-card {
        border-left: 5px solid #3b82f6 !important;
        border-radius: 8px !important;
        padding: 1.5rem !important;
        margin: 0 0 1.5rem 0 !important;
        background-color: #1f2937 !important;
        background: linear-gradient(135deg, #1a202c 0%, #1f2937 100%) !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3) !important;
    }
    .result-card:hover {
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3) !important;
        border-left-color: #60a5fa !important;
        background: linear-gradient(135deg, #0f172a 0%, #1a202c 100%) !important;
    }
    .result-title {
        font-size: 1.15rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.75rem !important;
        color: #e5e7eb !important;
        line-height: 1.4 !important;
    }
    .result-source {
        display: inline-block !important;
        padding: 0.4rem 0.8rem !important;
        border-radius: 4px !important;
        font-size: 0.8rem !important;
        font-weight: 700 !important;
        margin-right: 0.5rem !important;
        margin-bottom: 0.75rem !important;
    }
    .source-arxiv { background-color: #1e3a8a !important; color: #93c5fd !important; }
    .source-openlibrary { background-color: #713f12 !important; color: #fcd34d !important; }
    .source-crossref { background-color: #581c87 !important; color: #e9d5ff !important; }
    .source-doaj { background-color: #064e3b !important; color: #86efac !important; }
    .source-gutenberg { background-color: #7c2d12 !important; color: #fca5a5 !important; }
    .source-ncbipubmed { background-color: #831843 !important; color: #fbcfe8 !important; }
    .source-semanticscholar { background-color: #312e81 !important; color: #c7d2fe !important; }
    .source-openalex { background-color: #0c2d5c !important; color: #93c5fd !important; }
    .result-snippet {
        font-size: 0.9rem !important;
        color: #d1d5db !important;
        line-height: 1.6 !important;
        margin: 0.75rem 0 !important;
    }
    .result-url {
        font-size: 0.8rem !important;
        color: #60a5fa !important;
        word-break: break-all !important;
        margin-top: 0.75rem !important;
        font-family: monospace !important;
    }
    .result-score {
        font-size: 0.75rem !important;
        color: #9ca3af !important;
        margin-top: 0.75rem !important;
        padding-top: 0.75rem !important;
        border-top: 1px solid #374151 !important;
    }
    .header-container {
        text-align: center;
        margin-bottom: 1.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="header-container">', unsafe_allow_html=True)
st.title("📚 Scholar Meta-Search")
st.markdown("*Search for open-access study materials from trusted academic sources*")
st.markdown('</div>', unsafe_allow_html=True)

# Search input
query = st.text_input(
    "What would you like to search for?",
    placeholder="e.g., machine learning, Python programming, thermodynamics...",
    label_visibility="collapsed",
)

# Controls
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    show_pdfs_only = st.checkbox("📄 Show PDFs only", value=False)

if query:
    # Only search if query is different from last search
    if query != st.session_state.last_query:
        with st.spinner("🔍 Searching across 8 open-access sources (arXiv, Semantic Scholar, OpenAlex, CrossRef, DOAJ, Open Library, NCBI PubMed, Project Gutenberg)..."):
            items = aggregate(query)
            
            # Cache results in session state
            st.session_state.last_query = query
            st.session_state.cached_results = items
    else:
        # Use cached results
        items = st.session_state.cached_results
        
    # Filter for PDFs if requested
    if show_pdfs_only:
        items = [i for i in st.session_state.cached_results if i["url"].lower().endswith(".pdf")]
    else:
        items = st.session_state.cached_results

    # Results section
    if items:
        st.subheader(f"✨ Found {len(items)} results (sorted by relevance)")
        
        # Display results as beautiful cards
        for idx, item in enumerate(items):
            # Build complete card as HTML
            source = item.get("source", "Unknown")
            source_lower = source.lower().replace(" ", "").replace("-", "")
            badge_class = f"source-{source_lower}" if source_lower in ["arxiv", "openlibrary", "crossref", "doaj", "gutenberg", "ncbipubmed", "semanticscholar", "openalex"] else "source-arxiv"
            
            title = item.get("title", "Untitled")
            snippet = item.get("snippet", "")
            url = item.get("url", "")
            score = item.get("relevance_score", 0)
            
            # Escape quotes in content
            title = title.replace('"', '&quot;')
            snippet = snippet.replace('"', '&quot;')
            url = url.replace('"', '&quot;')
            
            card_html = f"""
            <div class="result-card">
                <div class="result-title">{title}</div>
                <span class="result-source {badge_class}">📌 {source}</span>
                <div class="result-snippet">{snippet}</div>
                <div class="result-url"><strong>URL:</strong> {url}</div>
                <div class="result-score">Relevance: {score}/10</div>
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)
            
            # Add clickable link button below card
            col1, col2 = st.columns([0.2, 0.8])
            with col1:
                if st.button(f"🔗 Open", key=f"btn_{idx}_{url[:15]}"):
                    st.info(f"click this link: {url}")
    else:
        st.info("😔 No results found. Try a different search query.")

# Footer
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    st.markdown("**🔬 Academic Sources (8 total):**")
    st.markdown("""- 📚 **arXiv** - Physics, Math, CS papers
- 🤖 **Semantic Scholar** - AI-powered academic search
- 🎯 **OpenAlex** - Research metadata database
- 🔍 **CrossRef** - Millions of publications
- 📰 **DOAJ** - 20k+ open-access journals
- 🔬 **NCBI PubMed** - Biomedical literature""")
with col2:
    st.markdown("**📖 Books & Resources:**")
    st.markdown("""- 📖 **Open Library** - 1.7M+ free books
- 📕 **Project Gutenberg** - 70k+ classic books

**Sources Rating:**
✅ All legal & free
✅ No accounts required
✅ No paywalls
✅ Sorted by relevance""")

st.markdown("*All results are from open-access, trusted academic sources.*")
