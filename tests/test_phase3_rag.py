"""Automated Test Suite for Phase 3: Retrieval-Augmented Generation (RAG).

Validates:
1. Knowledge Base MySQL schema and database seeding.
2. Embedding Generation Pipeline and vector store caching.
3. Vector similarity search engine with keyword boosting and thresholding.
4. Admin Knowledge Base CRUD, search, and toggle management.
5. Views and helpful feedback metrics tracking.
6. Full RAG + Gemini AI response generation.
"""

import os
import sys
import unittest
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from app import app
from config import Config
from database.database import get_db
from rag.embedding_service import prepare_article_text, build_and_cache_index, load_cached_index, INDEX_FILE
from rag.vector_search import search_articles
from services.rag_service import (
    search_knowledge_base,
    format_rag_context,
    get_all_active_articles,
    record_helpful_feedback,
    refresh_knowledge_base_cache
)
from services.gemini_service import generate_troubleshooting_response


class TestPhase3RAG(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_01_database_table_and_seeding(self):
        """Verify knowledge_base table in MySQL has 14+ seeded enterprise articles."""
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()
            cursor.execute("SELECT COUNT(*) AS total FROM knowledge_base WHERE is_active = TRUE")
            count = cursor.fetchone()["total"]
            cursor.close()
            self.assertGreaterEqual(count, 14, f"Expected at least 14 seeded articles, got {count}")
            print(f"  [RAG DB Test OK] MySQL knowledge_base contains {count} active articles.")

    def test_02_embedding_generation_and_caching(self):
        """Verify TF-IDF embedding vectorizer builds and caches index to disk."""
        articles = get_all_active_articles()
        self.assertGreater(len(articles), 0)

        # Build index
        index_data = build_and_cache_index(articles)
        self.assertIn("vectorizer", index_data)
        self.assertIn("matrix", index_data)
        self.assertTrue(INDEX_FILE.exists())

        # Load index
        loaded = load_cached_index(articles)
        self.assertEqual(loaded["count"], len(articles))
        print(f"  [Embedding Test OK] Cached index verified with {loaded['count']} documents.")

    def test_03_vector_similarity_search(self):
        """Verify vector search returns correct troubleshooting articles for varied IT queries."""
        test_queries = [
            ("Wi-Fi keeps dropping no internet adapter", "Wi-Fi"),
            ("VPN client MFA authentication failed timeout", "VPN"),
            ("Printer paper jam in spooler queue", "Printer"),
            ("BitLocker blue screen asking 48 digit recovery key", "BitLocker"),
            ("Laptop fan running high speed CPU overheated lagging", "CPU"),
            ("Phishing scam email asking for passwords and wire transfer", "Phishing")
        ]

        articles = get_all_active_articles()
        for query, expected_keyword in test_queries:
            results = search_articles(query, articles=articles, top_k=2, min_score=0.10)
            self.assertGreater(len(results), 0, f"Query '{query}' returned no results")
            top_article = results[0]
            self.assertIn(expected_keyword.lower(), top_article["title"].lower(),
                          f"Expected '{expected_keyword}' in top article title '{top_article['title']}'")
            self.assertGreaterEqual(top_article["score"], 0.15)
            print(f"  [Vector Search OK] '{query[:35]}...' -> '{top_article['title'][:35]}...' (Score: {top_article['score']})")

        # Irrelevant query should return empty or zero results
        irrelevant = search_articles("What is the culinary recipe for Italian carbonara pasta?", articles=articles, top_k=2, min_score=0.20)
        self.assertEqual(len(irrelevant), 0)
        print("  [Threshold Test OK] Out-of-domain query properly rejected by relevance threshold.")

    def test_04_admin_crud_and_management(self):
        """Verify Admin can view, create, edit, toggle, and delete articles."""
        # 1. Login as Admin
        login_res = self.client.post("/auth/signin", data={
            "email": "admin@aihelpdesk.local",
            "password": "Admin@12345"
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)

        # 2. View Knowledge Base dashboard
        kb_page = self.client.get("/admin/knowledge-base")
        self.assertEqual(kb_page.status_code, 200)
        self.assertIn(b"Enterprise Knowledge Base Management", kb_page.data)
        self.assertIn(b"KB-NET-001", kb_page.data)

        # 3. Create a new article
        test_title = "Unit Test Docker Container Network Bridge Diagnostic"
        create_res = self.client.post("/admin/knowledge-base/create", data={
            "title": test_title,
            "category": "Cloud & DevOps",
            "keywords": "docker, container, bridge, network, port mapping",
            "symptoms": "Container cannot bind to port 8080.",
            "resolution_steps": "1. Run docker ps -a.\n2. Restart docker daemon.\n3. Check port conflicts with netstat.",
            "kb_code": "KB-TEST-999"
        }, follow_redirects=True)
        self.assertEqual(create_res.status_code, 200)
        self.assertIn(b"created successfully", create_res.data)

        # Verify article exists in DB
        with self.app.app_context():
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT id, is_active FROM knowledge_base WHERE kb_code = 'KB-TEST-999'")
            row = cur.fetchone()
            self.assertIsNotNone(row)
            art_id = row["id"]
            cur.close()

        # 4. Edit the article
        edit_res = self.client.post(f"/admin/knowledge-base/{art_id}/edit", data={
            "title": test_title + " (Updated)",
            "category": "Cloud & DevOps",
            "keywords": "docker, bridge, updated",
            "symptoms": "Updated symptoms",
            "resolution_steps": "1. Step 1 updated.\n2. Step 2 updated."
        }, follow_redirects=True)
        self.assertEqual(edit_res.status_code, 200)
        self.assertIn(b"updated successfully", edit_res.data)

        # 5. Toggle status
        toggle_res = self.client.post(f"/admin/knowledge-base/{art_id}/toggle", follow_redirects=True)
        self.assertEqual(toggle_res.status_code, 200)

        # 6. Delete test article
        del_res = self.client.post(f"/admin/knowledge-base/{art_id}/delete", follow_redirects=True)
        self.assertEqual(del_res.status_code, 200)
        self.assertIn(b"deleted successfully", del_res.data)
        print("  [Admin CRUD Test OK] Created, updated, toggled, and deleted test article cleanly.")

    def test_05_views_and_helpful_feedback_tracking(self):
        """Verify views_count and helpful_count increment upon retrieval and user confirmation."""
        with self.app.app_context():
            db = get_db()
            cur = db.cursor()
            cur.execute("SELECT id, views_count, helpful_count FROM knowledge_base WHERE kb_code = 'KB-VPN-002'")
            before = cur.fetchone()
            views_before = before["views_count"]
            helpful_before = before["helpful_count"]

            # Perform search which increments views
            search_knowledge_base("vpn connection failed")

            cur.execute("SELECT views_count FROM knowledge_base WHERE kb_code = 'KB-VPN-002'")
            views_after = cur.fetchone()["views_count"]
            self.assertGreater(views_after, views_before)

            # Record helpful feedback
            record_helpful_feedback(before["id"])

            cur.execute("SELECT helpful_count FROM knowledge_base WHERE kb_code = 'KB-VPN-002'")
            helpful_after = cur.fetchone()["helpful_count"]
            self.assertEqual(helpful_after, helpful_before + 1)
            cur.close()
            print(f"  [Metrics Test OK] Views ({views_before} -> {views_after}), Helpful ({helpful_before} -> {helpful_after}).")

    def test_06_rag_gemini_integration(self):
        """Verify full RAG context formatting and conversational generation."""
        articles = search_knowledge_base("laptop wifi disconnected no internet")
        context = format_rag_context(articles)
        self.assertIn("Wi-Fi", context)
        self.assertIn("Approved Resolution Steps", context)

        resp = generate_troubleshooting_response(
            employee_name="Haris",
            user_message="My office wifi keeps dropping disconnects intermittently",
            conversation_history=[],
            rag_articles=articles
        )
        self.assertTrue(len(resp) > 60)
        print(f"  [RAG+Gemini Test OK] Response generated ({len(resp)} chars).")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("RUNNING PHASE 3 RAG AUTOMATED TEST SUITE")
    print("=" * 80)
    unittest.main(verbosity=2)
