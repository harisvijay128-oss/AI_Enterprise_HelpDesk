"""Retrieval-Augmented Generation (RAG) Service.

Searches enterprise knowledge base articles using vector similarity and keyword boosting.
Supports MySQL persistent storage with automatic JSON fallback and index caching.
"""

from pathlib import Path
import json
import logging
from rag.vector_search import search_articles, invalidate_index_cache
from rag.embedding_service import build_and_cache_index

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
KB_JSON_PATH = PROJECT_ROOT / "rag" / "knowledge_base" / "knowledge_base.json"


def _fetch_articles_from_db() -> list[dict] | None:
    """Fetch active knowledge base articles from MySQL if connection available."""
    try:
        from database.database import get_db
        db = get_db()
        if not db:
            return None

        cursor = db.cursor()
        cursor.execute("""
            SELECT id, kb_code, title, category, keywords, symptoms, resolution_steps, views_count, helpful_count, is_active
            FROM knowledge_base
            WHERE is_active = TRUE
            ORDER BY id ASC
        """)
        rows = cursor.fetchall()
        cursor.close()

        if not rows:
            return None

        articles = []
        for r in rows:
            steps = r.get("resolution_steps")
            if isinstance(steps, str):
                try:
                    steps = json.loads(steps)
                except Exception:
                    steps = [steps]
            elif not isinstance(steps, list):
                steps = []

            articles.append({
                "id": r.get("id"),
                "kb_code": r.get("kb_code"),
                "title": r.get("title", ""),
                "category": r.get("category", ""),
                "keywords": r.get("keywords") or "",
                "symptoms": r.get("symptoms") or "",
                "resolution_steps": steps,
                "views_count": r.get("views_count", 0),
                "helpful_count": r.get("helpful_count", 0),
                "is_active": bool(r.get("is_active", True))
            })
        return articles
    except Exception as e:
        logger.debug(f"MySQL KB fetch unavailable: {e}")
        return None


def _load_articles_from_json() -> list[dict]:
    """Load articles from local JSON file as reliable fallback."""
    if not KB_JSON_PATH.exists():
        return []
    try:
        with open(KB_JSON_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Normalize schema
            for item in data:
                if "id" in item and "kb_code" not in item:
                    item["kb_code"] = item["id"]
            return data
    except Exception as e:
        logger.error(f"Error loading knowledge base JSON: {e}")
        return []


def get_all_active_articles() -> list[dict]:
    """Retrieve all active knowledge base articles from DB or JSON fallback."""
    db_articles = _fetch_articles_from_db()
    if db_articles:
        return db_articles
    return _load_articles_from_json()


def increment_article_views(articles: list[dict]):
    """Increment views_count in MySQL for matched articles."""
    if not articles:
        return
    try:
        from database.database import get_db
        db = get_db()
        if not db:
            return
        cursor = db.cursor()
        for art in articles:
            art_id = art.get("id")
            kb_code = art.get("kb_code") or art_id
            cursor.execute(
                "UPDATE knowledge_base SET views_count = views_count + 1 WHERE id = %s OR kb_code = %s",
                (art_id, str(kb_code))
            )
        db.commit()
        cursor.close()
    except Exception:
        pass


def record_helpful_feedback(article_id) -> bool:
    """Increment helpful_count in MySQL when employee confirms resolution."""
    try:
        from database.database import get_db
        db = get_db()
        if not db:
            return False
        cursor = db.cursor()
        cursor.execute(
            "UPDATE knowledge_base SET helpful_count = helpful_count + 1 WHERE id = %s OR kb_code = %s",
            (article_id, str(article_id))
        )
        db.commit()
        cursor.close()
        return True
    except Exception as e:
        logger.warning(f"Failed to record helpful count: {e}")
        return False


def search_knowledge_base(query: str, top_k: int = 2) -> list[dict]:
    """Retrieve top-k relevant troubleshooting articles matching user query.
    
    Uses vector similarity with keyword bonus and relevance filtering.
    """
    if not query or not query.strip():
        return []

    articles = get_all_active_articles()
    if not articles:
        return []

    # Run vector search
    matched = search_articles(query, articles=articles, top_k=top_k, min_score=0.10)

    # Increment view count in background
    if matched:
        increment_article_views(matched)

    return matched


def format_rag_context(articles: list[dict]) -> str:
    """Format retrieved knowledge articles into structured markdown context for Gemini AI."""
    if not articles:
        return "No specific internal troubleshooting documents matched this issue."

    lines = ["Relevant Enterprise Knowledge Base Articles:"]
    for i, art in enumerate(articles, 1):
        lines.append(f"\n[Article {i}: {art.get('title')}] (Category: {art.get('category')})")
        if art.get("symptoms"):
            lines.append(f"Symptoms: {art.get('symptoms')}")
        lines.append("Approved Resolution Steps:")
        for step in art.get("resolution_steps", []):
            lines.append(f"  - {step}")

    return "\n".join(lines)


def refresh_knowledge_base_cache():
    """Rebuild vector index cache when articles are added/modified/deleted in admin."""
    invalidate_index_cache()
    articles = get_all_active_articles()
    if articles:
        build_and_cache_index(articles)
