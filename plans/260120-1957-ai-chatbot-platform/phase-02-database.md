# Phase 02: Database Schema & Migrations

**Status:** ✅ Complete  
**Dependencies:** Phase 01  
**Estimated Time:** 2-3 days

---

## 🎯 Objective

Thiết kế và triển khai database schema hoàn chỉnh cho AI Chatbot Platform, bao gồm:
- User management
- Conversation history
- Knowledge base (documents + chunks + embeddings)
- Analytics
- Settings

---

## 📋 Requirements

### Functional:
- [ ] User authentication schema
- [ ] Conversation & message storage
- [ ] Vector embeddings for RAG
- [ ] Document management
- [ ] Analytics tracking  
- [ ] Session management

### Non-Functional:
- [ ] **Performance:** Vector search < 100ms
- [ ] **Scalability:** Support 10K+ documents
- [ ] **Data Integrity:** Foreign keys, constraints
- [ ] **Security:** RLS (Row Level Security) enabled

---

## 🏗️ Database Design

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ CONVERSATIONS : has
    USERS ||--o{ DOCUMENTS : uploads
    CONVERSATIONS ||--o{ MESSAGES : contains
    MESSAGES ||--o{ MESSAGE_SOURCES : cites
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : split_into
    DOCUMENT_CHUNKS ||--|| EMBEDDINGS : has
    KNOWLEDGE_BASES ||--o{ DOCUMENTS : contains
    
    USERS {
        uuid id PK
        string email
        string full_name
        string role
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }
    
    CONVERSATIONS {
        uuid id PK
        uuid user_id FK
        string channel
        string use_case
        jsonb metadata
        timestamp created_at
        timestamp updated_at
    }
    
    MESSAGES {
        uuid id PK
        uuid conversation_id FK
        string role
        text content
        jsonb metadata
        float response_time_ms
        timestamp created_at
    }
    
    MESSAGE_SOURCES {
        uuid id PK
        uuid message_id FK
        uuid chunk_id FK
        float relevance_score
    }
    
    KNOWLEDGE_BASES {
        uuid id PK
        string name
        string description
        jsonb config
        timestamp created_at
    }
    
    DOCUMENTS {
        uuid id PK
        uuid knowledge_base_id FK
        uuid uploaded_by FK
        string title
        string file_type
        string storage_path
        text metadata
        string status
        timestamp created_at
    }
    
    DOCUMENT_CHUNKS {
        uuid id PK
        uuid document_id FK
        text content
        int chunk_index
        jsonb metadata
        timestamp created_at
    }
    
    EMBEDDINGS {
        uuid id PK
        uuid chunk_id FK
        vector embedding
        string model_name
        timestamp created_at
    }
```

---

## 🔧 Implementation Steps

### 1. Enable pgvector Extension

```sql
-- Run in Supabase SQL Editor
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

---

### 2. Create Core Tables

#### 2.1 Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'user', -- 'admin', 'user'
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Index
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- Updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

#### 2.2 Knowledge Bases Table
```sql
CREATE TABLE knowledge_bases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    config JSONB DEFAULT '{}', -- RAG config, chunking strategy, etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TRIGGER update_knowledge_bases_updated_at BEFORE UPDATE ON knowledge_bases
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

#### 2.3 Documents Table
```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    knowledge_base_id UUID REFERENCES knowledge_bases(id) ON DELETE CASCADE,
    uploaded_by UUID REFERENCES users(id) ON DELETE SET NULL,
    title VARCHAR(500) NOT NULL,
    file_type VARCHAR(50), -- 'pdf', 'docx', 'txt', 'web'
    storage_path VARCHAR(1000), -- URL in Supabase Storage or S3
    metadata JSONB DEFAULT '{}', -- original filename, size, hash, etc.
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'processing', 'completed', 'failed'
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_documents_knowledge_base ON documents(knowledge_base_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);

CREATE TRIGGER update_documents_updated_at BEFORE UPDATE ON documents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

#### 2.4 Document Chunks Table
```sql
CREATE TABLE document_chunks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    chunk_index INT NOT NULL,
    metadata JSONB DEFAULT '{}', -- page number, section, etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_chunks_document ON document_chunks(document_id);
CREATE INDEX idx_chunks_index ON document_chunks(chunk_index);

-- Full text search index
CREATE INDEX idx_chunks_content_fts ON document_chunks USING GIN(to_tsvector('english', content));
```

#### 2.5 Embeddings Table (pgvector)
```sql
CREATE TABLE embeddings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chunk_id UUID UNIQUE REFERENCES document_chunks(id) ON DELETE CASCADE,
    embedding VECTOR(768), -- Gemini embedding dimension
    model_name VARCHAR(100) DEFAULT 'models/embedding-001',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Vector similarity index (HNSW for fast ANN search)
CREATE INDEX idx_embeddings_vector ON embeddings 
    USING hnsw (embedding vector_cosine_ops);

-- Regular index
CREATE INDEX idx_embeddings_chunk ON embeddings(chunk_id);
```

#### 2.6 Conversations Table
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    channel VARCHAR(50) NOT NULL, -- 'web', 'telegram'
    use_case VARCHAR(50), -- 'customer_support', 'hr', 'it_support', 'sales'
    metadata JSONB DEFAULT '{}', -- Telegram chat_id, etc.
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_conversations_user ON conversations(user_id);
CREATE INDEX idx_conversations_channel ON conversations(channel);
CREATE INDEX idx_conversations_use_case ON conversations(use_case);
CREATE INDEX idx_conversations_created_at ON conversations(created_at DESC);

CREATE TRIGGER update_conversations_updated_at BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

#### 2.7 Messages Table
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL, -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}', -- sources, model used, tokens, etc.
    response_time_ms FLOAT, -- For analytics
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_messages_created_at ON messages(created_at DESC);
```

#### 2.8 Message Sources (RAG Citations)
```sql
CREATE TABLE message_sources (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    message_id UUID REFERENCES messages(id) ON DELETE CASCADE,
    chunk_id UUID REFERENCES document_chunks(id) ON DELETE CASCADE,
    relevance_score FLOAT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_message_sources_message ON message_sources(message_id);
CREATE INDEX idx_message_sources_chunk ON message_sources(chunk_id);
```

---

### 3. Analytics Tables

#### 3.1 Analytics Events
```sql
CREATE TABLE analytics_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL, -- 'query', 'document_upload', 'feedback'
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_analytics_type ON analytics_events(event_type);
CREATE INDEX idx_analytics_user ON analytics_events(user_id);
CREATE INDEX idx_analytics_created_at ON analytics_events(created_at DESC);
```

#### 3.2 User Feedback
```sql
CREATE TABLE user_feedback (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    message_id UUID REFERENCES messages(id) ON DELETE CASCADE,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    feedback_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_feedback_message ON user_feedback(message_id);
CREATE INDEX idx_feedback_rating ON user_feedback(rating);
```

---

### 4. Row Level Security (RLS)

```sql
-- Enable RLS on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;

-- Example: Users can only see their own conversations
CREATE POLICY "Users can view own conversations" ON conversations
    FOR SELECT
    USING (auth.uid() = user_id);

CREATE POLICY "Users can create own conversations" ON conversations
    FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- Admins can see everything
CREATE POLICY "Admins can view all conversations" ON conversations
    FOR ALL
    USING (
        EXISTS (
            SELECT 1 FROM users
            WHERE users.id = auth.uid() AND users.role = 'admin'
        )
    );
```

---

### 5. Utility Functions

#### 5.1 Hybrid Search Function
```sql
CREATE OR REPLACE FUNCTION hybrid_search(
    query_text TEXT,
    query_embedding VECTOR(768),
    match_count INT DEFAULT 10,
    alpha FLOAT DEFAULT 0.5  -- Weight: 0 = pure semantic, 1 = pure keyword
)
RETURNS TABLE (
    chunk_id UUID,
    content TEXT,
    document_title TEXT,
    combined_score FLOAT
) AS $$
BEGIN
    RETURN QUERY
    WITH semantic_search AS (
        SELECT
            dc.id,
            dc.content,
            d.title,
            1 - (e.embedding <=> query_embedding) AS similarity
        FROM document_chunks dc
        JOIN embeddings e ON e.chunk_id = dc.id
        JOIN documents d ON d.id = dc.document_id
        WHERE d.status = 'completed'
        ORDER BY e.embedding <=> query_embedding
        LIMIT match_count * 2
    ),
    keyword_search AS (
        SELECT
            dc.id,
            dc.content,
            d.title,
            ts_rank_cd(to_tsvector('english', dc.content), plainto_tsquery('english', query_text)) AS rank
        FROM document_chunks dc
        JOIN documents d ON d.id = dc.document_id
        WHERE to_tsvector('english', dc.content) @@ plainto_tsquery('english', query_text)
            AND d.status = 'completed'
        ORDER BY rank DESC
        LIMIT match_count * 2
    )
    SELECT
        COALESCE(s.id, k.id) AS chunk_id,
        COALESCE(s.content, k.content) AS content,
        COALESCE(s.title, k.title) AS document_title,
        ((1 - alpha) * COALESCE(s.similarity, 0) + alpha * COALESCE(k.rank, 0)) AS combined_score
    FROM semantic_search s
    FULL OUTER JOIN keyword_search k ON s.id = k.id
    ORDER BY combined_score DESC
    LIMIT match_count;
END;
$$ LANGUAGE plpgsql;
```

---

## 📁 Files to Create/Modify

### Backend:
- `backend/app/models/user.py` - User model
- `backend/app/models/conversation.py` - Conversation model
- `backend/app/models/document.py` - Document model
- `backend/app/models/embedding.py` - Embedding model
- `backend/scripts/init_db.sql` - Complete DB schema
- `backend/scripts/seed_data.sql` - Sample data for testing

### Supabase:
- Run migrations in Supabase SQL Editor
- Or use Supabase CLI: `supabase db push`

---

## ✅ Test Criteria

- [ ] All tables created without errors
- [ ] pgvector extension enabled
- [ ] Indexes created successfully
- [ ] RLS policies working
- [ ] Can insert sample data
- [ ] Hybrid search function works
- [ ] Vector similarity search < 100ms
- [ ] Foreign keys enforce referential integrity

---

## 🧪 Test Queries

```sql
-- Test insert
INSERT INTO users (email, full_name, role) 
VALUES ('admin@example.com', 'Admin User', 'admin');

-- Test vector search
SELECT * FROM embeddings 
ORDER BY embedding <=> '[0.1, 0.2, ..., 0.768]'::vector 
LIMIT 5;

-- Test hybrid search (after creating sample data)
SELECT * FROM hybrid_search(
    'how to reset password',
    array[0.1, 0.2, ...]::vector(768),
    5,
    0.5
);
```

---

## 📝 Notes

- Vector dimension 768 for Gemini embeddings
- HNSW index for fast approximate nearest neighbor search
- Full-text search với PostgreSQL tsvector
- RLS cần configure với Supabase Auth
- Chunk size recommended: 500-1000 tokens

---

**Next Phase:** [Phase 03: Backend Core](./phase-03-backend.md)
