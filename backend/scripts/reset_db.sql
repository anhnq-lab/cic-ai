-- ============================================
-- RESET DATABASE - Use with caution!
-- This will drop all tables and start fresh
-- ============================================

-- Drop all tables (in reverse dependency order)
DROP TABLE IF EXISTS user_feedback CASCADE;
DROP TABLE IF EXISTS analytics_events CASCADE;
DROP TABLE IF EXISTS message_sources CASCADE;
DROP TABLE IF EXISTS messages CASCADE;
DROP TABLE IF EXISTS conversations CASCADE;
DROP TABLE IF EXISTS embeddings CASCADE;
DROP TABLE IF EXISTS document_chunks CASCADE;
DROP TABLE IF EXISTS documents CASCADE;
DROP TABLE IF EXISTS knowledge_bases CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Drop functions
DROP FUNCTION IF EXISTS hybrid_search CASCADE;
DROP FUNCTION IF EXISTS update_updated_at_column CASCADE;

-- Note: Extensions are not dropped as they may be used by other databases
-- To drop extensions manually:
-- DROP EXTENSION IF EXISTS vector CASCADE;
-- DROP EXTENSION IF EXISTS "uuid-ossp" CASCADE;

SELECT 'Database reset complete. Run init_db.sql to recreate schema.' AS status;
