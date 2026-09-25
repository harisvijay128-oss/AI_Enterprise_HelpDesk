USE ai_enterprise_helpdesk;

-- ============================================================
-- PHOENIX SOFTECH ENTERPRISE BRANDING & TECHNICIAN MIGRATION
-- ============================================================

-- Add technician affiliation type (Internal company technician vs Third-party service technician)
ALTER TABLE users
ADD COLUMN IF NOT EXISTS technician_type ENUM('INTERNAL', 'THIRD_PARTY') DEFAULT 'INTERNAL'
AFTER role;

-- Add company affiliation/organization column
ALTER TABLE users
ADD COLUMN IF NOT EXISTS organization VARCHAR(150) DEFAULT 'Phoenix Softech'
AFTER technician_type;

-- Update existing users to Phoenix Softech
UPDATE users
SET organization = 'Phoenix Softech'
WHERE organization IS NULL OR organization = '';

-- Update admin manager profile
UPDATE users
SET full_name = 'Phoenix Softech Manager (Admin)'
WHERE role = 'ADMIN' AND (full_name = 'System Administrator' OR full_name LIKE '%Admin%');

-- Create a sample third-party technician for demonstration if not exists
INSERT INTO users (full_name, email, password_hash, role, technician_type, organization, department, employee_id, status, email_verified)
SELECT 'Alex Rivera (Third-Party Tech)', 'thirdparty.alex@hardwarevendor.com', '$2b$12$K1dZ4X6wGq0o9uH5b.7D4eT0hC6N4eO9qP3yZ8vX1bW4kL5mN7oPa', 'TECHNICIAN', 'THIRD_PARTY', 'Apex Hardware Services (Vendor)', 'Hardware', 'EXT-TECH-01', 'ACTIVE', 1
WHERE NOT EXISTS (
    SELECT 1 FROM users WHERE email = 'thirdparty.alex@hardwarevendor.com'
);
