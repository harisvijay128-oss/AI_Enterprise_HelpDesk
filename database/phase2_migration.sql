USE ai_enterprise_helpdesk;

-- ============================================================
-- PHASE 2 TICKET DATABASE MIGRATION
-- ============================================================

-- Add technician acceptance timestamp.
ALTER TABLE tickets
ADD COLUMN IF NOT EXISTS accepted_at TIMESTAMP NULL
AFTER updated_at;

-- Add technician work-start timestamp.
ALTER TABLE tickets
ADD COLUMN IF NOT EXISTS started_at TIMESTAMP NULL
AFTER accepted_at;

-- Composite indexes for fast query filtering
CREATE INDEX IF NOT EXISTS idx_ticket_employee_status
ON tickets (employee_id, status);

CREATE INDEX IF NOT EXISTS idx_ticket_technician_status
ON tickets (assigned_technician_id, status);

CREATE INDEX IF NOT EXISTS idx_ticket_queue_status
ON tickets (queue, status);
