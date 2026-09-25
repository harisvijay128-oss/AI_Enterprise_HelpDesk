USE ai_enterprise_helpdesk;

-- ============================================================
-- PHASE 3 RAG KNOWLEDGE BASE MIGRATION
-- ============================================================

CREATE TABLE IF NOT EXISTS knowledge_base (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kb_code VARCHAR(50) NOT NULL UNIQUE,
    title VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    keywords VARCHAR(500) DEFAULT NULL,
    symptoms TEXT DEFAULT NULL,
    resolution_steps JSON NOT NULL,
    views_count INT DEFAULT 0,
    helpful_count INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_kb_category (category),
    INDEX idx_kb_active (is_active),
    INDEX idx_kb_code (kb_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
