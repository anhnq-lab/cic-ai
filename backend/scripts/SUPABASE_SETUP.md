# Supabase Database Setup Guide

## Phase 02: Database Schema Implementation

This guide walks you through setting up the database schema for the AI Chatbot Platform in Supabase.

---

## Prerequisites

- Supabase account (free tier is sufficient)
- Supabase Project created
- Access to Supabase SQL Editor

---

## Setup Steps

### 1. Get Supabase Credentials

1. Go to https://supabase.com/dashboard
2. Create a new project (if you haven't already)
3. Under **Project Settings** > **API**, copy:
   - `Project URL` → This is your `SUPABASE_URL`
   - `anon public` key → This is your `SUPABASE_KEY`
   - `service_role` key → This is your `SUPABASE_SERVICE_KEY`

4. Update `backend/.env`:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_role_key
```

---

### 2. Run Database Schema

1. Open Supabase SQL Editor:
   - Dashboard → **SQL Editor** → **New query**

2. Copy contents from `backend/scripts/init_db.sql`

3. Click **Run** or press `Ctrl+Enter`

4. Verify tables created:
```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public'
ORDER BY table_name;
```

Expected tables:
- `users`
- `knowledge_bases`
- `documents`
- `document_chunks`
- `embeddings`
- `conversations`
- `messages`
- `message_sources`
- `analytics_events`
- `user_feedback`

---

### 3. Verify pgvector Extension

```sql
SELECT * FROM pg_extension WHERE extname = 'vector';
```

Should return 1 row showing vector extension is installed.

---

### 4. Load Seed Data (Optional)

For testing purposes:

1. Open new SQL Editor tab
2. Copy contents from `backend/scripts/seed_data.sql`
3. Run the script
4. Verify data:

```sql
-- Check users
SELECT * FROM users;

-- Check documents
SELECT * FROM documents;

-- Check chunks
SELECT * FROM document_chunks;
```

---

### 5. Test Hybrid Search Function

```sql
-- Test keyword search (without embeddings)
SELECT * FROM hybrid_search(
    'password reset',                    -- search query
    array_fill(0.0, ARRAY[768])::vector(768),  -- dummy embedding
    5,                                   -- match_count
    1.0                                  -- alpha (1.0 = pure keyword search)
);
```

Expected: Should return chunks containing "password reset"

---

### 6. Configure Row Level Security (RLS)

RLS policies are already created in `init_db.sql`, but you need to configure Supabase Auth:

1. Dashboard → **Authentication** → **Settings**
2. Enable email authentication
3. (Optional) Configure OAuth providers

---

## Testing the Setup

### Test 1: Insert a user
```sql
INSERT INTO users (email, full_name, role)
VALUES ('test@example.com', 'Test User', 'user');
```

### Test 2: Create a conversation
```sql
INSERT INTO conversations (user_id, channel, use_case)
SELECT id, 'web', 'customer_support'
FROM users WHERE email = 'test@example.com';
```

### Test 3: Check vector index
```sql
EXPLAIN ANALYZE
SELECT * FROM embeddings 
ORDER BY embedding <=> array_fill(0.1, ARRAY[768])::vector(768)
LIMIT 10;
```

Should show HNSW index scan.

---

## Common Issues

### Issue 1: pgvector extension not found
**Solution:** 
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

If error persists, contact Supabase support to enable pgvector on your project.

### Issue 2: RLS blocks all queries
**Solution:** Temporarily disable RLS for testing:
```sql
ALTER TABLE users DISABLE ROW LEVEL SECURITY;
-- Remember to re-enable after testing
```

### Issue 3: Hybrid search returns no results
**Cause:** No embeddings in database yet  
**Solution:** Either:
- Use `alpha=1.0` for pure keyword search
- Run backend RAG ingestion service to generate embeddings

---

## Next Steps

After database setup is complete:
- ✅ Phase 02 complete
- ➡️ Continue to Phase 03: Backend Core API
- Add Gemini API key to `backend/.env`
- Start implementing RAG ingestion service

---

## Useful Queries

### View all constraints
```sql
SELECT conname, contype 
FROM pg_constraint 
WHERE conrelid::regclass::text LIKE '%your_table%';
```

### View all indexes
```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY tablename, indexname;
```

### Check table sizes
```sql
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

---

For more information, see:
- [Supabase SQL Documentation](https://supabase.com/docs/guides/database)
- [pgvector Documentation](https://github.com/pgvector/pgvector)
