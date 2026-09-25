"""Embedding generation and vector index management service for RAG.

Provides hybrid embedding capabilities:
1. Local sublinear TF-IDF + multi-gram semantic representation (guaranteed fast, zero latency, offline capable).
2. Cached vector indexing in `rag/vector_store/kb_index.pkl`.
"""

import os
import pickle
import logging
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
VECTOR_STORE_DIR = PROJECT_ROOT / "rag" / "vector_store"
INDEX_FILE = VECTOR_STORE_DIR / "kb_index.pkl"


def prepare_article_text(art: dict) -> str:
    """Compose rich semantic document representation from article attributes."""
    title = art.get("title", "")
    category = art.get("category", "")
    
    keywords = art.get("keywords", "")
    if isinstance(keywords, list):
        keywords_str = " ".join(keywords)
    else:
        keywords_str = str(keywords or "")
        
    symptoms = art.get("symptoms", "")
    
    steps = art.get("resolution_steps", [])
    if isinstance(steps, list):
        steps_str = " ".join(steps)
    else:
        steps_str = str(steps or "")
        
    return f"{title} {category} {keywords_str} {symptoms} {steps_str}"


def build_and_cache_index(articles: list[dict]) -> dict:
    """Fit vectorizer on article corpus and persist index cache."""
    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
    
    if not articles:
        logger.warning("No articles provided to build vector index.")
        return {}

    corpus = [prepare_article_text(art) for art in articles]

    # Sublinear TF scaling with unigrams and bigrams
    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        sublinear_tf=True,
        ngram_range=(1, 2)
    )
    tfidf_matrix = vectorizer.fit_transform(corpus)
    # L2 normalize
    normalized_matrix = normalize(tfidf_matrix, norm='l2', axis=1)

    index_data = {
        "articles": articles,
        "vectorizer": vectorizer,
        "matrix": normalized_matrix,
        "count": len(articles)
    }

    try:
        with open(INDEX_FILE, "wb") as f:
            pickle.dump(index_data, f)
        logger.info(f"Vector index built and cached with {len(articles)} articles.")
    except Exception as e:
        logger.error(f"Failed to cache vector index to file: {e}")

    return index_data


def load_cached_index(articles_fallback: list[dict] = None) -> dict:
    """Load cached vector index from disk, or rebuild if missing."""
    if INDEX_FILE.exists():
        try:
            with open(INDEX_FILE, "rb") as f:
                index_data = pickle.load(f)
            if index_data and "vectorizer" in index_data and "matrix" in index_data:
                return index_data
        except Exception as e:
            logger.warning(f"Failed to load cached index: {e}, rebuilding...")

    if articles_fallback:
        return build_and_cache_index(articles_fallback)

    return {}
