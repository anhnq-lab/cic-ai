# Phase 04: RAG Engine (LlamaIndex)

**Status:** 🟡 In Progress  
**Dependencies:** Phase 01, 02, 03  
**Estimated Time:** 4-5 days

---

## 🎯 Objective

Implement complete RAG (Retrieval-Augmented Generation) pipeline using LlamaIndex for:
- Document processing (PDF, DOCX, TXT, Web)
- Smart chunking with overlap
- Embedding generation (Gemini)
- Vector storage in Supabase pgvector
- Hybrid search (semantic + keyword BM25)

---

## 📋 Requirements

### Functional:
- [ ] Document upload and processing
- [ ] Text extraction from multiple formats
- [ ] Smart chunking with metadata
- [ ] Embedding generation using Gemini
- [ ] Vector storage in Supabase
- [ ] Hybrid search function integration
- [ ] Reranking for better results

### Non-Functional:
- [ ] **Performance:** Document processing < 30s per file
- [ ] **Accuracy:** Retrieval precision > 70%
- [ ] **Scalability:** Handle 1000+ documents
- [ ] **Cost:** Use prompt caching to reduce API costs

---

## 🔧 Implementation Steps

### 1. Document Service

Create `app/services/document_service.py`:
- Upload document to Supabase Storage
- Extract text using appropriate library
- Store document metadata in `documents` table

### 2. Chunking Strategy

Implement smart chunking in `app/services/chunking_service.py`:
- Semantic chunking (preserve context)
- Fixed-size with overlap (1000 tokens, 200 overlap)
- Store chunks in `document_chunks` table with metadata

### 3. Embedding Service

Create `app/services/embedding_service.py`:
- Use Google Gemini embedding model (`models/embedding-001`)
- Generate embeddings for each chunk
- Store in `embeddings` table with pgvector
- Batch processing for efficiency

### 4. RAG Query Service

Implement `app/services/rag_service.py`:
- Query embedding generation
- Hybrid search using Supabase function
- Reranking results
- Context assembly for LLM

### 5. API Endpoints

Create `app/api/documents.py`:
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents` - List documents
- `GET /api/v1/documents/{id}` - Get document details
- `DELETE /api/v1/documents/{id}` - Delete document
- `POST /api/v1/search` - Hybrid search endpoint

---

## 📦 New Dependencies

Add to `requirements.txt`:
```
# Document processing
pypdf2==3.0.1
python-docx==1.1.0
unstructured==0.10.30

# Text splitting
langchain-text-splitters==0.0.1

# Google Gemini
google-generativeai==0.3.2
```

---

## ✅ Test Criteria

- [ ] Can upload PDF and extract text
- [ ] Chunks created with proper metadata
- [ ] Embeddings generated and stored
- [ ] Hybrid search returns relevant results
- [ ] Vector similarity search < 100ms
- [ ] End-to-end: upload → chunk → embed → search

---

## 🚀 Next Steps After Completion

- Phase 05: LLM Integration & Orchestration
- Connect RAG results to Gemini for answer generation
- Implement conversation memory
- Smart model routing (Flash-Lite vs Pro)

---

**Estimated Completion:** 4-5 days
