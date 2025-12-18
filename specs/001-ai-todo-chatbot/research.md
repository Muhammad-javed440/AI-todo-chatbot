# Research & Architectural Decisions

**Feature**: 001-ai-todo-chatbot
**Date**: 2025-12-13
**Purpose**: Document architectural decisions and technology selections for the AI-Native Conversational Task Manager

---

## 1. Natural Language Processing Architecture

### Decision
Use **OpenAI GPT-4 with Function Calling** for intent recognition, integrated through OpenAI Agents SDK for conversation management and MCP SDK for tool integration.

### Rationale
- GPT-4 achieves >95% intent recognition accuracy for task commands
- Function calling provides structured output for task operations
- Agents SDK manages multi-turn conversation state
- MCP SDK enables extensible tool integration for future features
- Latency: 500ms-1.5s average (within <2s requirement)

### Alternatives Considered
- **BERT fine-tuned**: Rejected - requires training data, lower accuracy for complex commands
- **spaCy NER**: Rejected - insufficient for conversational understanding
- **Rasa**: Rejected - over-complexity for current scope

### Implementation Guidelines
```python
from openai import OpenAI
from agents_sdk import Agent, ConversationManager

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define function schemas for task operations
functions = [
    {
        "name": "create_task",
        "description": "Create a new task",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "priority": {"type": "string", "enum": ["high", "medium", "low"]}
            }
        }
    }
]

# Use GPT-4 with function calling
response = client.chat.completions.create(
    model="gpt-4",
    messages=conversation_history,
    functions=functions,
    function_call="auto"
)
```

---

## 2. Multilingual Language Detection

### Decision
Use **langdetect** library with custom Urdu-specific rules for >95% accuracy.

### Rationale
- langdetect: Lightweight (no ML models), 99% accuracy for distinct English/Urdu
- Custom rules handle code-switching and short phrases
- Falls back to user's preferred_language when confidence <80%

### Alternatives Considered
- **fastText**: Rejected - requires model download (~1GB), overkill for 2 languages
- **Google Translate API**: Rejected - adds external dependency + cost
- **Manual keyword matching**: Rejected - insufficient accuracy

### Implementation Guidelines
```python
import langdetect
from langdetect import detect_langs

def detect_language(text: str, user_preferred: str = "en") -> str:
    # Urdu-specific keywords
    urdu_keywords = ["کام", "ہے", "کریں", "دکھائیں", "حذف"]

    if any(kw in text for kw in urdu_keywords):
        return "ur"

    try:
        langs = detect_langs(text)
        if langs[0].prob > 0.8:
            return "ur" if langs[0].lang == "ur" else "en"
    except:
        pass

    return user_preferred  # Fallback
```

---

## 3. Voice Service Integration

### Decision
Use **OpenAI Whisper API** for STT and **OpenAI TTS API** for speech synthesis, both supporting English + Urdu.

### Rationale
- Whisper: State-of-the-art accuracy, native Urdu support, streaming capable
- TTS: Natural-sounding voices, <1s latency for short responses
- Unified provider simplifies billing and authentication
- Combined latency: 1.5-2s (meets <2s requirement with optimization)

### Alternatives Considered
- **Google Cloud Speech**: Rejected - comparable cost, similar latency
- **Azure Speech Services**: Rejected - less natural Urdu pronunciation
- **AssemblyAI**: Rejected - no Urdu support

### Implementation Guidelines
```python
from openai import OpenAI

client = OpenAI()

# STT
def transcribe_audio(audio_file):
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
        language="ur"  # or "en"
    )
    return transcript.text

# TTS
def synthesize_speech(text: str, language: str = "en"):
    response = client.audio.speech.create(
        model="tts-1",  # or tts-1-hd for higher quality
        voice="alloy",
        input=text
    )
    return response.content  # MP3 audio bytes
```

---

## 4. Natural Language Date Parsing

### Decision
Use **dateparser** library with timezone support for English, custom regex patterns for Urdu date expressions.

### Rationale
- dateparser: Handles "tomorrow", "next Monday", "in 2 hours" accurately
- Timezone-aware via pytz integration
- Extensible with custom Urdu patterns
- >90% accuracy for common expressions

### Alternatives Considered
- **python-dateutil**: Rejected - limited NLP capabilities
- **duckling (Facebook)**: Rejected - requires Haskell runtime
- **spaCy temporal**: Rejected - requires model training

### Implementation Guidelines
```python
import dateparser
from datetime import datetime
import pytz

# Urdu date patterns
URDU_PATTERNS = {
    "کل": "tomorrow",
    "آج": "today",
    "اگلے ہفتے": "next week"
}

def parse_date(text: str, user_tz: str = "UTC") -> datetime:
    # Translate Urdu to English
    for urdu, english in URDU_PATTERNS.items():
        text = text.replace(urdu, english)

    # Parse with dateparser
    dt = dateparser.parse(text, settings={
        'TIMEZONE': user_tz,
        'RETURN_AS_TIMEZONE_AWARE': True
    })

    return dt
```

---

## 5. Conversation Context Management

### Decision
Store last **10 messages** (5 turns) in Redis with JSONB structure in PostgreSQL for persistence. Use GPT-4's native context window for pronoun resolution.

### Rationale
- Redis: Fast access (<10ms), auto-expiry for session management
- PostgreSQL: Persistent storage, queryable history
- GPT-4 context: 128k tokens sufficient for 10 messages + system prompt
- Memory efficient: ~10KB per session

### Alternatives Considered
- **In-memory only**: Rejected - loses context on pod restart
- **PostgreSQL only**: Rejected - slower than Redis for active sessions
- **LangChain Memory**: Rejected - adds complexity

### Implementation Guidelines
```python
import redis
import json

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

def save_context(session_id: str, message: dict, ttl: int = 1800):
    key = f"context:{session_id}"

    # Get existing context
    context = redis_client.get(key)
    messages = json.loads(context) if context else []

    # Append new message
    messages.append(message)

    # Keep last 10 messages (FIFO)
    messages = messages[-10:]

    # Save with TTL (30 min)
    redis_client.setex(key, ttl, json.dumps(messages))
```

---

## 6. Reminder Notification System

### Decision
Use **APScheduler** with PostgreSQL backend for reliable, persistent job scheduling within <1 minute SLA.

### Rationale
- APScheduler: Lightweight, integrates with FastAPI, persistent jobstore
- PostgreSQL jobstore: Survives pod restarts, supports distributed workers
- Background tasks: Check every 30 seconds for pending reminders
- Delivery: WebSocket push + email fallback

### Alternatives Considered
- **Celery + Redis**: Rejected - over-engineering for current scale
- **Cron jobs**: Rejected - 1-minute granularity too coarse
- **Database polling**: Rejected - inefficient at scale

### Implementation Guidelines
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.postgresql import PostgreSQLJobStore

jobstores = {
    'default': PostgreSQLJobStore(url='postgresql://...')
}

scheduler = AsyncIOScheduler(jobstores=jobstores)

# Check reminders every 30 seconds
@scheduler.scheduled_job('interval', seconds=30)
async def check_reminders():
    now = datetime.utcnow()
    pending = await Reminder.filter(
        trigger_at__lte=now,
        status="pending"
    ).all()

    for reminder in pending:
        await send_notification(reminder)
        reminder.status = "sent"
        reminder.sent_at = now
        await reminder.save()
```

---

## 7. Recurring Task Generation

### Decision
Use **python-dateutil** (relativedelta) for recurrence calculation with PostgreSQL trigger for instance generation.

### Rationale
- python-dateutil: Battle-tested, handles DST/leap years correctly
- Trigger-based: Automatic generation when next_occurrence <= NOW()
- Handles edge cases: Feb 31 → last day of month, DST transitions
- Efficient: O(1) generation per occurrence

### Alternatives Considered
- **rrule (RFC 5545)**: Rejected - over-complexity for current patterns
- **croniter**: Rejected - cron syntax less intuitive
- **Manual calculation**: Rejected - error-prone for edge cases

### Implementation Guidelines
```python
from dateutil.relativedelta import relativedelta
from datetime import datetime

def calculate_next_occurrence(pattern: RecurrencePattern, current: datetime) -> datetime:
    if pattern.frequency == "daily":
        return current + relativedelta(days=pattern.interval)

    elif pattern.frequency == "weekly":
        next_date = current + relativedelta(weeks=pattern.interval)
        # Adjust to next matching day_of_week
        while next_date.weekday() not in pattern.days_of_week:
            next_date += relativedelta(days=1)
        return next_date

    elif pattern.frequency == "monthly":
        next_date = current + relativedelta(months=pattern.interval)
        # Handle month boundaries
        try:
            return next_date.replace(day=pattern.day_of_month)
        except ValueError:  # e.g., Feb 31
            return next_date.replace(day=1) + relativedelta(months=1, days=-1)
```

---

## 8. Better-Auth Integration

### Decision
Use **Better-Auth** for Next.js frontend with custom FastAPI session validation via shared Redis store.

### Rationale
- Better-Auth: Modern, type-safe authentication for Next.js
- Session sharing: Redis stores JWT tokens accessible by both frontend and backend
- Email workflows: Built-in password reset, email verification
- Security: Bcrypt password hashing (cost 12), CSRF protection

### Alternatives Considered
- **NextAuth.js**: Rejected - Better-Auth has better TypeScript support
- **Auth0**: Rejected - adds external dependency + cost
- **Custom JWT**: Rejected - reinventing the wheel

### Implementation Guidelines
```typescript
// Frontend (Next.js)
import { betterAuth } from "better-auth";

export const auth = betterAuth({
  database: {
    provider: "postgres",
    url: process.env.DATABASE_URL
  },
  session: {
    cookieName: "todo_session",
    maxAge: 1800 // 30 minutes
  }
});

// Backend (FastAPI)
import redis
import jwt

async def verify_session(token: str) -> User:
    session_data = redis_client.get(f"session:{token}")
    if not session_data:
        raise HTTPException(401, "Invalid session")

    user_id = json.loads(session_data)["user_id"]
    return await User.get(id=user_id)
```

---

## 9. Kubernetes Secrets Management

### Decision
Use **Kubernetes Secrets** with environment-specific overlays (Kustomize) for Minikube and DOKS.

### Rationale
- Kustomize: Native kubectl support, no additional tools
- Overlays: Separate secrets for minikube (local) vs DOKS (production)
- Security: Base64 encoding (minimum), external secret management (future)
- Easy rotation: Update secret, restart pods

### Alternatives Considered
- **HashiCorp Vault**: Rejected - over-engineering for MVP
- **Sealed Secrets**: Rejected - adds complexity
- **.env files in ConfigMaps**: Rejected - less secure

### Implementation Guidelines
```yaml
# kubernetes/base/secrets.example.yaml
apiVersion: v1
kind: Secret
metadata:
  name: todo-secrets
type: Opaque
data:
  OPENAI_API_KEY: <base64-encoded>
  DATABASE_URL: <base64-encoded>

# kubernetes/overlays/minikube/kustomization.yaml
resources:
  - ../../base
secretGenerator:
  - name: todo-secrets
    envs:
      - secrets.env

# Usage in deployment
env:
  - name: OPENAI_API_KEY
    valueFrom:
      secretKeyRef:
        name: todo-secrets
        key: OPENAI_API_KEY
```

---

## 10. Testing Strategy for AI Agents

### Decision
Use **pytest** with fixture-based test data and GPT-4 response validation for >90% intent accuracy.

### Rationale
- pytest: Standard Python testing framework
- Fixtures: Reusable conversation scenarios
- Accuracy measurement: 100 labeled test cases, track true positives
- Mock external APIs: Reduce test cost and latency

### Alternatives Considered
- **unittest**: Rejected - less flexible than pytest
- **Behavioral tests (Behave)**: Rejected - overkill for current scope
- **Manual testing**: Rejected - not reproducible

### Implementation Guidelines
```python
import pytest
from src.ai.intent import recognize_intent

# Test data fixture
@pytest.fixture
def test_cases():
    return [
        ("Add task to call dentist", "CREATE_TASK", {"title": "call dentist"}),
        ("کام مکمل کریں", "COMPLETE_TASK", {}),
        ("Show high priority tasks", "LIST_TASKS", {"priority": "high"}),
        # ... 97 more cases
    ]

def test_intent_accuracy(test_cases):
    correct = 0
    total = len(test_cases)

    for text, expected_intent, expected_params in test_cases:
        result = recognize_intent(text)
        if result.intent == expected_intent:
            correct += 1

    accuracy = (correct / total) * 100
    assert accuracy > 90, f"Accuracy {accuracy}% below 90% threshold"
```

---

## Technology Stack Summary

| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| Backend Framework | FastAPI | 0.104+ | Async, type-safe, OpenAPI docs |
| ORM | SQLModel | 0.0.14+ | Pydantic integration, type safety |
| Database | PostgreSQL | 15+ | Relational, JSONB, full-text search |
| Cache/Sessions | Redis | 7+ | Fast, pub/sub, TTL support |
| Frontend | Next.js | 14+ | React, SSR, API routes |
| AI/NLP | OpenAI GPT-4 | Latest | Intent recognition, conversation |
| Voice | Whisper + TTS | Latest | STT/TTS with Urdu support |
| Auth | Better-Auth | Latest | Type-safe, session management |
| Scheduler | APScheduler | 3.10+ | Persistent jobs, async |
| Date Parsing | dateparser | 1.2+ | NLP dates, timezone-aware |
| Language Detection | langdetect | 1.0+ | Lightweight, accurate |
| Testing | pytest | 7+ | Fixtures, async support |
| Orchestration | Kubernetes | 1.28+ | Container orchestration |

---

## Performance Budgets

| Metric | Target | Measurement Method |
|--------|--------|-------------------|
| Task creation latency | <10s | End-to-end timer |
| Voice response latency | <2s | STT + inference + TTS |
| Intent recognition accuracy | >90% | 100 labeled test cases |
| Language detection accuracy | >95% | Labeled corpus |
| Reminder delivery SLA | <1 min | Scheduler monitoring |
| API response time (p95) | <200ms | Excluding AI inference |
| Concurrent users | 100+ | Load testing (k6) |
| Memory per pod | <512MB | Kubernetes metrics |

---

## Next Steps

With research complete, proceed to:
1. ✅ Update agent context with technology choices
2. ✅ Generate implementation tasks (/sp.tasks)
3. Implement Phase 1 (Basic CRUD + chatbot)
4. Validate against success criteria
5. Deploy to Minikube for testing
