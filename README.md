# AI Todo Chatbot

A modern, AI-powered todo application with natural language processing and bilingual support (English/Urdu). Built with FastAPI, Next.js, and Google Gemini AI.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Node](https://img.shields.io/badge/node-20+-green.svg)
![TypeScript](https://img.shields.io/badge/typescript-5.0+-blue.svg)

## Features

### Core Functionality
- ✅ **Natural Language Task Management**: Create, update, complete, and delete tasks using conversational commands
- ✅ **Bilingual Support**: Full English and Urdu language support with RTL (right-to-left) text formatting
- ✅ **AI-Powered Intent Recognition**: Gemini AI understands user intent and executes appropriate actions
- ✅ **Real-time Updates**: Task list updates instantly when changes are made via chat
- ✅ **Responsive UI**: Modern, clean interface that works on desktop and mobile

### Technical Features
- RESTful API with comprehensive CRUD operations
- SQLite database (PostgreSQL-compatible models for easy migration)
- Repository/Service pattern for clean architecture
- Type-safe TypeScript frontend
- Custom React hooks for state management
- Tailwind CSS with custom RTL support

## Tech Stack

### Backend
- **Framework**: FastAPI 0.104+
- **Database**: SQLite (with SQLModel ORM)
- **AI Integration**: Google Gemini via OpenAI-compatible endpoint
- **Language**: Python 3.11+

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript 5+
- **Styling**: Tailwind CSS
- **State Management**: React Hooks
- **HTTP Client**: Axios
- **Icons**: Lucide React

## Project Structure

```
todo_app/
├── backend/
│   ├── src/
│   │   ├── ai/              # AI integration (Gemini, intent recognition)
│   │   ├── api/             # API routes (tasks, chat)
│   │   ├── core/            # Core business logic (models, services, repositories)
│   │   ├── integrations/    # External service integrations
│   │   ├── middleware/      # Auth and logging middleware
│   │   ├── config.py        # Application configuration
│   │   └── main.py          # FastAPI application entry point
│   ├── alembic/             # Database migrations
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment configuration
├── frontend/
│   ├── src/
│   │   ├── app/             # Next.js app directory
│   │   ├── components/      # React components (chat, tasks)
│   │   ├── hooks/           # Custom React hooks
│   │   └── services/        # API service layer
│   ├── package.json         # Node dependencies
│   └── .env.local           # Frontend environment config
└── README.md
```

## Installation

### Prerequisites
- Python 3.11 or higher
- Node.js 20 or higher
- npm or yarn
- Google Gemini API key

### Backend Setup

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/todo_app.git
cd todo_app/backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env and add your Gemini API key
```

5. **Initialize database**
```bash
# Database tables are created automatically on first run
python -m uvicorn src.main:app --reload
```

### Frontend Setup

1. **Navigate to frontend directory**
```bash
cd ../frontend
```

2. **Install dependencies**
```bash
npm install
```

3. **Configure environment**
```bash
cp .env.example .env.local
# Default API URL is http://localhost:8000
```

4. **Start development server**
```bash
npm run dev
```

## Configuration

### Backend Environment Variables

```env
# Database
DATABASE_URL=sqlite:///./todo_app.db

# Google Gemini API
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-2.0-flash

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
API_PORT=8000

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
```

### Frontend Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Usage

### Starting the Application

1. **Start Backend** (in `backend/` directory):
```bash
python -m uvicorn src.main:app --reload --port 8000
```

2. **Start Frontend** (in `frontend/` directory):
```bash
npm run dev
```

3. **Access the Application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Using the Chat Interface

**Create a task:**
- "Create a task to buy groceries"
- "Add a task: finish project report"
- "Remind me to call John"

**List tasks:**
- "Show my tasks"
- "What do I need to do?"
- "List all pending tasks"

**Complete a task:**
- "Mark 'buy groceries' as done"
- "Complete the first task"
- "I finished the project report"

**Delete a task:**
- "Delete the grocery task"
- "Remove the first item"

### Language Support

Click the language toggle button in the header to switch between:
- **English** (LTR - Left to Right)
- **Urdu** (RTL - Right to Left)

All UI elements, including chat messages and task lists, automatically adjust for proper text direction.

## API Documentation

### REST Endpoints

#### Tasks

- `GET /api/tasks/` - List all tasks
- `POST /api/tasks/` - Create a new task
- `GET /api/tasks/{id}` - Get task by ID
- `PATCH /api/tasks/{id}` - Update a task
- `POST /api/tasks/{id}/complete` - Mark task as completed
- `DELETE /api/tasks/{id}` - Delete a task

#### Chat

- `POST /api/chat/message` - Send a chat message and get AI response
- `GET /api/chat/health` - Check chat service health

#### Health

- `GET /health` - Application health check

**Example Request:**
```bash
# Create a task
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Get milk, eggs, and bread"
  }'

# Chat message
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Create a task to buy milk"
  }'
```

## Development

### Running Tests

```bash
# Backend tests
cd backend
python backend/test_mvp.py

# Frontend tests (if configured)
cd frontend
npm test
```

### Code Style

- **Backend**: Follows PEP 8 guidelines
- **Frontend**: ESLint + Prettier configuration
- **Type Safety**: Full TypeScript coverage in frontend

## Known Issues

- **Gemini API Quota**: Free tier has limited requests. Upgrade to paid tier for production use.
- **Authentication**: Currently uses mock user ID. Phase 6 will implement Better-Auth.

## Roadmap

### Phase 1 (✅ Complete)
- Basic CRUD operations
- Natural language task creation
- Bilingual UI

### Phase 2 (Planned)
- Task priorities
- Tags and categories
- Advanced sorting and filtering

### Phase 3 (Planned)
- Due dates
- Reminders and notifications

### Phase 4 (Planned)
- Recurring tasks
- Advanced filters
- Task templates

### Phase 5 (Planned)
- Voice input/output (STT/TTS)
- Better-Auth authentication
- Kubernetes deployment (Minikube + DOKS)

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [Google Gemini AI](https://ai.google.dev/)
- UI components with [Next.js](https://nextjs.org/)
- Icons from [Lucide](https://lucide.dev/)

## Support

For issues and questions:
- Create an issue in the GitHub repository
- Check the API documentation at `/docs`

---

**🤖 Built with Claude Code**
