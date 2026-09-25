"""Vector Search Engine for RAG Knowledge Base.

Performs cosine similarity search between user queries and enterprise troubleshooting articles,
with keyword boosting, threshold filtering, and dynamic index loading.
"""

import os
import re
import numpy as np
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
from rag.embedding_service import load_cached_index, build_and_cache_index, INDEX_FILE

_cached_index = None


def get_or_build_index(articles: list[dict] = None) -> dict:
    """Retrieve in-memory index or load from cache."""
    global _cached_index
    if _cached_index is not None and "matrix" in _cached_index:
        return _cached_index

    _cached_index = load_cached_index(articles_fallback=articles)
    return _cached_index


def invalidate_index_cache():
    """Clear memory index and remove disk cache file on knowledge base updates."""
    global _cached_index
    _cached_index = None
    if INDEX_FILE.exists():
        try:
            os.remove(INDEX_FILE)
        except Exception:
            pass


def search_articles(
    query: str,
    articles: list[dict] = None,
    top_k: int = 2,
    min_score: float = 0.15
) -> list[dict]:
    """Retrieve top-k matching articles using vector similarity and keyword boosting.
    
    Args:
        query: User's complaint or inquiry string.
        articles: Optional list of article dictionaries if DB was queried directly.
        top_k: Maximum number of articles to return.
        min_score: Relevance threshold to prevent out-of-domain false positives.
        
    Returns:
        List of matching articles with calculated relevance `score` (0.0 to 1.0).
    """
    if not query or not query.strip():
        return []

    index_data = get_or_build_index(articles)
    if not index_data or "vectorizer" not in index_data or "matrix" not in index_data:
        return []

    vectorizer = index_data["vectorizer"]
    matrix = index_data["matrix"]
    indexed_articles = index_data.get("articles", [])

    if not indexed_articles:
        return []

    # Transform query to TF-IDF vector
    query_vec = vectorizer.transform([query])
    similarities = cosine_similarity(query_vec, matrix)[0]

    # Clean query tokens for keyword boosting
    query_tokens = set(re.findall(r"\w+", query.lower()))

    scored_results = []
    for idx, raw_score in enumerate(similarities):
        art = indexed_articles[idx]
        score = float(raw_score)

        # Keyword matching boost
        keywords_text = ""
        keywords = art.get("keywords", "")
        if isinstance(keywords, list):
            keywords_text = " ".join(keywords).lower()
        elif isinstance(keywords, str):
            keywords_text = keywords.lower()

        title_text = art.get("title", "").lower()
        matched_kw_count = sum(1 for tok in query_tokens if len(tok) >= 3 and (tok in keywords_text or tok in title_text))

        # Apply proportional boost if exact keywords are hit
        if matched_kw_count > 0:
            score += min(0.12, matched_kw_count * 0.04)

        if score >= min_score:
            art_copy = dict(art)
            art_copy["score"] = round(min(1.0, score), 4)
            scored_results.append(art_copy)

    # Sort descending by score
    scored_results.sort(key=lambda x: x["score"], reverse=True)
    return scored_results[:top_k]
