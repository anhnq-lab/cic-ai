# Phase 01: Environment Setup

**Status:** ✅ Complete  
**Dependencies:** None  
**Estimated Time:** 1-2 days

---

## 🎯 Objective

Thiết lập môi trường phát triển hoàn chỉnh cho cả backend (Python) và frontend (Next.js), cấu hình công cụ, dependencies, và infrastructure ban đầu.

---

## 📋 Requirements

### Functional:
- [ ] Python 3.11+ environment configured
- [ ] Node.js 20+ environment configured
- [ ] Project structure initialized
- [ ] Git repository setup
- [ ] Environment variables configured
- [ ] Development tools installed

### Non-Functional:
- [ ] **Development Speed:** Hot reload cho backend và frontend
- [ ] **Code Quality:** Linting và formatting tự động
- [ ] **Security:** Env files không commit lên Git

---

## 🔧 Implementation Steps

### 1. Backend Setup (Python)

#### 1.1 Create Backend Directory Structure
```bash
mkdir -p backend/{app,tests,scripts,docs}
mkdir -p backend/app/{api,core,models,services,utils}
```

#### 1.2 Python Virtual Environment
```bash
cd backend
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

#### 1.3 Install Core Dependencies
Create `backend/requirements.txt`:
```txt
# Framework
fastapi==0.109.0
uvicorn[standard]==0.27.0
python-multipart==0.0.6

# LangChain & RAG
langchain==0.1.0
langchain-google-genai==0.0.6
llama-index==0.9.48

# Database & Vector Store
supabase==2.3.0
psycopg2-binary==2.9.9
pgvector==0.2.4

# Cache & Queue
redis==5.0.1
celery==5.3.4

# Telegram
python-telegram-bot==20.7

# Utils
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
httpx==0.26.0

# Data Processing
beautifulsoup4==4.12.2
lxml==5.1.0
PyPDF2==3.0.1
python-docx==1.1.0

# Monitoring
sentry-sdk[fastapi]==1.40.0
```

Install:
```bash
pip install -r requirements.txt
```

#### 1.4 Create Backend `.env`
```env
# App Config
APP_NAME=AI Chatbot Platform
APP_ENV=development
DEBUG=True
API_HOST=0.0.0.0
API_PORT=8000

# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SUPABASE_SERVICE_KEY=your_service_role_key

# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# Redis
REDIS_URL=redis://localhost:6379/0

# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token

# LangSmith (optional for monitoring)
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=ai-chatbot
LANGCHAIN_TRACING_V2=true

# Sentry (optional for error tracking)
SENTRY_DSN=your_sentry_dsn
```

#### 1.5 Create FastAPI App Structure
```python
# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Chatbot Platform API",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "AI Chatbot Platform API"}

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

#### 1.6 Create Config Management
```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str
    APP_ENV: str
    DEBUG: bool = False
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Supabase
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_SERVICE_KEY: str
    
    # Gemini
    GEMINI_API_KEY: str
    
    # Redis
    REDIS_URL: str
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

---

### 2. Frontend Setup (Next.js)

#### 2.1 Initialize Next.js Project
```bash
npx create-next-app@latest frontend --typescript --tailwind --app --src-dir
cd frontend
```

#### 2.2 Install Additional Dependencies
```bash
npm install @supabase/supabase-js zustand axios socket.io-client
npm install @radix-ui/react-dialog @radix-ui/react-dropdown-menu
npm install lucide-react class-variance-authority clsx tailwind-merge
npm install -D @types/node
```

#### 2.3 Install Shadcn/ui
```bash
npx shadcn-ui@latest init
```

Install core components:
```bash
npx shadcn-ui@latest add button
npx shadcn-ui@latest add input
npx shadcn-ui@latest add card
npx shadcn-ui@latest add dialog
npx shadcn-ui@latest add dropdown-menu
npx shadcn-ui@latest add toast
```

#### 2.4 Create Frontend `.env.local`
```env
# API
NEXT_PUBLIC_API_URL=http://localhost:8000

# Supabase
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
```

#### 2.5 Create Basic Folder Structure
```
frontend/src/
├── app/
│   ├── page.tsx          # Homepage
│   ├── chat/
│   └── admin/
├── components/
│   ├── ui/               # Shadcn components
│   ├── chat/
│   └── admin/
├── lib/
│   ├── supabase.ts
│   ├── api.ts
│   └── utils.ts
├── hooks/
├── types/
└── store/                # Zustand stores
```

---

### 3. Development Tools

#### 3.1 Backend Tools

**Linting (Ruff):**
```bash
pip install ruff
```

Create `backend/.ruff.toml`:
```toml
line-length = 100
target-version = "py311"
```

**Formatting (Black):**
```bash
pip install black
```

**Type Checking (Mypy):**
```bash
pip install mypy
```

#### 3.2 Frontend Tools

**ESLint:** Already configured by Next.js

**Prettier:**
```bash
npm install -D prettier
```

Create `.prettierrc`:
```json
{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "es5"
}
```

---

### 4. Git Setup

#### 4.1 Initialize Git (if not done)
```bash
git init
git add .
git commit -m "Initial commit: Project setup"
```

#### 4.2 Create `.gitignore`
```gitignore
# Python
__pycache__/
*.py[cod]
venv/
.env

# Node
node_modules/
.next/
.env.local

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

---

### 5. Docker Setup (Optional but Recommended)

#### 5.1 Backend Dockerfile
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

#### 5.2 Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    env_file:
      - ./backend/.env
    volumes:
      - ./backend:/app
    depends_on:
      - redis

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
```

---

## 📁 Files to Create/Modify

### Backend:
- `backend/requirements.txt` - Python dependencies
- `backend/.env` - Environment variables
- `backend/app/main.py` - FastAPI app entry
- `backend/app/core/config.py` - Config management
- `backend/Dockerfile` - Docker image

### Frontend:
- `frontend/.env.local` - Frontend env vars
- `frontend/src/lib/supabase.ts` - Supabase client
- `frontend/src/lib/api.ts` - API client

### Root:
- `.gitignore` - Git ignore rules
- `docker-compose.yml` - Docker orchestration
- `README.md` - Project documentation

---

## ✅ Test Criteria

### Backend Tests:
- [ ] `python app/main.py` starts without errors
- [ ] `curl http://localhost:8000/health` returns `{"status": "healthy"}`
- [ ] Environment variables load correctly
- [ ] Can connect to Supabase 
- [ ] Can connect to Redis

### Frontend Tests:
- [ ] `npm run dev` starts without errors
- [ ] Can access `http://localhost:3000`
- [ ] Tailwind CSS working
- [ ] Shadcn components render correctly
- [ ] Can make API calls to backend

### Integration:
- [ ] Frontend can call backend `/health` endpoint
- [ ] CORS configured correctly

---

## 📝 Notes

- Sử dụng Python virtual environment để isolate dependencies
- Next.js 15 với App Router (không dùng Pages Router)
- Supabase free tier đủ cho development
- Redis có thể dùng Docker hoặc cloud (Upstash)
- Gemini API key lấy từ Google AI Studio

---

## 🚀 Commands to Run

```bash
# Backend
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev

# Docker (all services)
docker-compose up
```

---

**Next Phase:** [Phase 02: Database Schema](./phase-02-database.md)
