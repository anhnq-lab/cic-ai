# Plan: Enterprise AI Chatbot Platform

**Created:** 2026-01-20 19:57  
**Status:** 🟡 In Progress  
**Priority:** HIGH

---

## 📋 Overview

Xây dựng **Enterprise AI Chatbot Platform** đa năng với 4 use cases chính:
- 💬 Customer Support
- 👤 HR Knowledge Bot  
- 🔧 IT Helpdesk
- 📈 Sales Assistant

**Deployment:** Web App + Telegram Bot  
**Tech Stack:** Python FastAPI + LangChain + LlamaIndex + Gemini AI + Supabase

---

## 🎯 Project Goals

### MVP (Phase 1-6):
✅ Web chat interface responsive  
✅ Telegram bot functional  
✅ RAG engine với hybrid search  
✅ Multi-use case support  
✅ Basic admin panel  
✅ Knowledge base management

### Phase 2 (Production):
- Advanced RAG (reranking, caching)
- Smart model routing
- Multi-language support
- File upload
- CRM + Ticketing integration

---

## 🛠️ Tech Stack

### Backend:
- **Language:** Python 3.11+
- **Framework:** FastAPI
- **Chatbot:** LangChain + LangGraph
- **RAG:** LlamaIndex
- **LLM:** Google Gemini (Flash-Lite + 3 Pro)
- **Vector DB:** Supabase (pgvector)
- **Cache:** Redis
- **Queue:** Celery
- **Telegram:** python-telegram-bot

### Frontend:
- **Framework:** Next.js 15 (TypeScript)
- **UI:** TailwindCSS + Shadcn/ui
- **State:** Zustand
- **Real-time:** WebSocket

### Infrastructure:
- **Frontend:** Vercel
- **Backend:** Railway or Render
- **Database:** Supabase
- **Monitoring:** LangSmith + Sentry

---

## 📦 Phases

| Phase | Name | Status | Progress | Est. Time |
|-------|------|--------|----------|-----------|
| 01 | Environment Setup | ✅ Complete | 100% | 1-2 days |
| 02 | Database Schema & Migrations | ✅ Complete | 100% | 2-3 days |
| 03 | Backend Core & FastAPI Setup | ✅ Complete | 100% | 3-4 days |
| 04 | RAG Engine (LlamaIndex) | 🟡 Code Complete | 95% | 4-5 days |
| 05 | LLM Integration & Orchestration | ✅ Complete | 100% | 3-4 days |
| 06 | Telegram Bot | ✅ Complete | 100% | 2-3 days |
| 07 | Frontend Setup (Next.js) | ⬜ Pending | 0% | 2-3 days |
| 08 | Chat UI Components | ⬜ Pending | 0% | 3-4 days |
| 09 | Admin Panel | ⬜ Pending | 0% | 3-4 days |
| 10 | Integration & Testing | ⬜ Pending | 0% | 3-4 days |

**Total Estimated Time:** 4-6 weeks

---

## 🗂️ Phase Files

- [Phase 01: Environment Setup](./phase-01-setup.md)
- [Phase 02: Database Schema](./phase-02-database.md)
- [Phase 03: Backend Core](./phase-03-backend.md)
- [Phase 04: RAG Engine](./phase-04-rag-engine.md)
- [Phase 05: LLM Integration](./phase-05-llm-integration.md)
- [Phase 06: Telegram Bot](./phase-06-telegram-bot.md)
- [Phase 07: Frontend Setup](./phase-07-frontend-setup.md)
- [Phase 08: Chat UI Components](./phase-08-chat-ui.md)
- [Phase 09: Admin Panel](./phase-09-admin-panel.md)
- [Phase 10: Integration & Testing](./phase-10-integration.md)

---

## 🎯 Success Criteria

### MVP:
- [ ] Web chat interface works smoothly
- [ ] Telegram bot responds correctly
- [ ] RAG retrieves relevant documents (>70% accuracy)
- [ ] Response time < 3 seconds
- [ ] Can handle 4 use cases (Support/HR/IT/Sales)
- [ ] Admin can upload documents
- [ ] Basic analytics working

### Performance:
- [ ] 99% uptime
- [ ] <3s response time (p95)
- [ ] Cost < $100/month for 500 users/day

---

## 📊 Progress Tracking

### Completed: 0/10 phases (0%)
### In Progress: 0/10 phases
### Pending: 10/10 phases

---

## 🚀 Quick Commands

```bash
# Start Phase 1
/code phase-01

# Check overall progress  
/next

# Jump to specific phase
/code phase-03

# Visualize UI mockups
/visualize

# Save current progress
/save-brain
```

---

## 📝 Notes

- Sử dụng Gemini Flash-Lite để optimize cost ($0.10/$0.40 per 1M tokens)
- Implement caching để giảm 50-90% chi phí LLM
- Ưu tiên MVP trước, advanced features sau
- Supabase free tier đủ cho MVP testing

---

**Next Step:** Review plan → Start Phase 01
