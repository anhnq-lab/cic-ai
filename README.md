# AI Chatbot Platform

Enterprise AI Chatbot Platform with RAG (Retrieval-Augmented Generation) capabilities.

## Features

- 🤖 **Multi-Use Case**: Customer Support, HR Bot, IT Support, Sales Assistant
- 🌐 **Multi-Channel**: Web App + Telegram Bot
- 🔍 **RAG-Powered**: Intelligent document search with hybrid retrieval (semantic + keyword)
- 💬 **Smart LLM Routing**: Cost optimization with Flash-Lite → Pro routing
- 📚 **Knowledge Base**: PDF, DOCX, Web crawling support
- 🎯 **Citation**: Source-backed responses
- 📊 **Analytics**: Usage tracking and insights
- 🔒 **Secure**: RLS policies, authentication, encryption

## Tech Stack

### Backend
- **Framework**: Python FastAPI
- **LLM**: Google Gemini (Flash-Lite + 3 Pro)
- **RAG**: LangChain + LlamaIndex
- **Vector DB**: Supabase (PostgreSQL + pgvector)
- **Cache**: Redis
- **Queue**: Celery

### Frontend
- **Framework**: Next.js 15 (TypeScript)
- **UI**: TailwindCSS + Shadcn/ui
- **State**: Zustand
- **Real-time**: WebSocket

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (optional)
- Supabase account
- Google Gemini API key

### Environment Setup

1. **Clone repository**
```bash
git clone <repository-url>
cd ai-chatbot-platform
```

2. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # Edit with your credentials
```

3. **Frontend Setup**
```bash
cd frontend
npm install
cp .env.local.example .env.local  # Edit with your credentials
```

### Running with Docker

```bash
docker-compose up
```

- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

### Running Locally

**Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm run dev
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Config, dependencies
│   │   ├── models/       # Database models
│   │   ├── services/     # Business logic
│   │   └── utils/        # Helper functions
│   ├── tests/            # Unit & integration tests
│   └── scripts/          # Database migrations, utils
├── frontend/
│   ├── src/
│   │   ├── app/          # Next.js pages
│   │   ├── components/   # React components
│   │   ├── lib/          # Utilities
│   │   └── store/        # State management
│   └── public/           # Static assets
└── plans/                # Implementation plans

## Configuration

### Backend (.env)
```env
SUPABASE_URL=your_supabase_url
GEMINI_API_KEY=your_gemini_api_key
TELEGRAM_BOT_TOKEN=your_bot_token
# See backend/.env for full list
```

### Frontend (.env.local)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
```

## Development

### Code Quality
```bash
# Backend linting
cd backend
ruff check .
black .

# Frontend linting
cd frontend
npm run lint
```

### Testing
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## Deployment

See `plans/260120-1957-ai-chatbot-platform/phase-10-integration.md` for deployment guide.

## Documentation

- [Implementation Plan](./plans/260120-1957-ai-chatbot-platform/plan.md)
- [Phase 01: Setup](./plans/260120-1957-ai-chatbot-platform/phase-01-setup.md)
- [Phase 02: Database](./plans/260120-1957-ai-chatbot-platform/phase-02-database.md)
- [API Documentation](http://localhost:8000/docs) (when running)

## License

MIT

## Support

For issues and questions, please create a GitHub issue.
