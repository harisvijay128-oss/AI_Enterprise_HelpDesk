-- Migration: Add resolution_status, resolved_at, and ticket_id to chat_sessions
-- Facilitates detailed Employee Complaints Chat History and Resolution Analytics

ALTER TABLE `chat_sessions`
  ADD COLUMN `resolution_status` ENUM('ACTIVE', 'RESOLVED', 'UNRESOLVED', 'ESCALATED') NOT NULL DEFAULT 'UNRESOLVED' AFTER `status`,
  ADD COLUMN `resolved_at` TIMESTAMP NULL DEFAULT NULL AFTER `resolution_status`,
  ADD COLUMN `ticket_id` INT NULL DEFAULT NULL AFTER `resolved_at`,
  ADD KEY `idx_chat_resolution` (`resolution_status`),
  ADD KEY `idx_chat_created` (`created_at`);

ALTER TABLE `chat_sessions`
  ADD CONSTRAINT `fk_chat_session_ticket` FOREIGN KEY (`ticket_id`) REFERENCES `tickets` (`id`) ON DELETE SET NULL;
