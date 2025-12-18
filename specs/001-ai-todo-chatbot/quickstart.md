# Quickstart Guide: AI-Native Conversational Task Manager

## Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+
- Docker + Minikube (for Kubernetes deployment)

## Local Development Setup

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env: Set OPENAI_API_KEY, DATABASE_URL, REDIS_URL

# Run database migrations
alembic upgrade head

# Start FastAPI server
uvicorn src.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd frontend
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local: Set NEXT_PUBLIC_API_URL=http://localhost:8000

# Start Next.js dev server
npm run dev
```

### 3. Access Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Environment Variables

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@localhost:5432/todo_db
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=sk-...
SESSION_SECRET=your-secret-key
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Sample API Requests

### Create Task
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"title": "Buy groceries", "priority": "high"}'
```

### Chat Message
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token>" \
  -d '{"message": "Add task to call dentist", "session_id": "sess-123"}'
```

## Minikube Deployment

```bash
# Start Minikube
minikube start

# Build images
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Load images into Minikube
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# Apply Kubernetes manifests
kubectl apply -k kubernetes/overlays/minikube

# Check status
kubectl get pods

# Access services
minikube service frontend
```

## Troubleshooting

- **Database connection failed**: Ensure PostgreSQL is running
- **Redis connection failed**: Ensure Redis is running
- **OpenAI API errors**: Check API key validity
- **Port conflicts**: Change ports in .env files

## Next Steps

1. Review API documentation at /docs
2. Explore system prompts in specs/001-ai-todo-chatbot/system-prompts/
3. Run tests: `pytest backend/tests` and `npm test` in frontend
4. Deploy to DOKS: See docs/deployment/doks-setup.md
