# Implementation Plan: AI-Native Conversational Task Manager

**Branch**: `001-ai-todo-chatbot` | **Date**: 2025-12-13 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-ai-todo-chatbot/spec.md`

**Note**: This plan follows the 5-phase delivery model defined in the project constitution.

## Summary

Implement an AI-native conversational task manager supporting natural language (English + Urdu) and voice interactions across 5 phased deliveries. Core features include CRUD operations via chatbot, task organization (priorities/tags), temporal features (due dates/reminders/recurrence), user authentication, and cloud-native Kubernetes deployment.

**Technical Approach**:
- **Phase 1** (P1): Basic task management with text-based chatbot (foundation MVP)
- **Phase 2** (P2-P3): Voice interaction + task organization features
- **Phase 3** (P4): Time-based features (due dates, reminders)
- **Phase 4** (P5): Advanced features (recurring tasks)
- **Phase 5** (P6): Multi-user authentication + deployment optimization

## Technical Context

**Language/Version**: Python 3.11+ (backend), Node.js 20+ / TypeScript 5+ (frontend)
**Primary Dependencies**: FastAPI 0.104+, SQLModel 0.0.14+, Next.js 14+, OpenAI Python SDK 1.3+, OpenAI Agents SDK (latest), MCP SDK (latest), Better-Auth (latest)
**Storage**: PostgreSQL 15+ (relational data), Redis 7+ (session/cache), file storage for conversation logs
**Testing**: pytest 7+ (backend), Jest 29+ / React Testing Library (frontend), Playwright (E2E)
**Target Platform**: Container-based deployment (Docker), Kubernetes 1.28+ (Minikube local, DOKS cloud)
**Project Type**: Web application (separate frontend + backend services)
**Performance Goals**: <10s task creation, <2s voice response latency, >90% intent recognition accuracy, 100 concurrent users
**Constraints**: <200ms p95 API response (excluding AI inference), <512MB memory per pod, RTL text support for Urdu, environment-based secrets only
**Scale/Scope**: Initial 100-1000 users, 5 core entities, 20 functional requirements, 12 success criteria

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Spec-Driven Development ✅
- **Compliance**: All code will be generated from specifications
- **Validation**: Feature spec complete (spec.md), implementation plan in progress, tasks to follow
- **Status**: PASS

### Principle II: Modular Backend Architecture ✅
- **Compliance**: Backend organized into distinct modules:
  - `backend/src/core/` - Todo logic (CRUD, state management)
  - `backend/src/ai/` - AI agent interface (NLP, intent recognition)
  - `backend/src/voice/` - STT/TTS services
  - `kubernetes/` - Deployment manifests
- **Validation**: Clear separation of concerns with independent testability
- **Status**: PASS

### Principle III: Reusable Specification Components ✅
- **Compliance**: CRUD operations, filtering, sorting reused across P1-P5
- **Validation**: Spec uses consistent patterns for similar operations
- **Status**: PASS

### Principle IV: Declarative Infrastructure ✅
- **Compliance**: Kubernetes YAML manifests, .env for local, Kubernetes Secrets for production
- **Validation**: No imperative scripts, all config declarative
- **Status**: PASS

### Principle V: Multilingual-First Design ✅
- **Compliance**: English + Urdu support from P1 onwards, language detection built into core
- **Validation**: FR-002, FR-003, FR-004 mandate multilingual support, SC-003, SC-006 validate
- **Status**: PASS

### Principle VI: Security and Secrets Management ✅
- **Compliance**: OPENAI_API_KEY, GEMINI_API_KEY via environment variables only
- **Validation**: FR-015, FR-016, FR-019 enforce security requirements
- **Status**: PASS

### Principle VII: Conversational System Instructions ✅
- **Compliance**: AI agent behavior defined in Markdown system prompts (versioned artifacts)
- **Validation**: Intent recognition, disambiguation rules documented separately from code
- **Status**: PASS

### Principle VIII: Phased Delivery Model ✅
- **Compliance**: Plan organizes implementation across 5 phases matching constitution
  - Phase 1: Basic CRUD (P1 spec)
  - Phase 2: Organization + Voice (P2-P3 spec)
  - Phase 3: Temporal (P4 spec)
  - Phase 4: Advanced (P5 spec)
  - Phase 5: Deployment (P6 spec + optimization)
- **Validation**: Each phase independently testable and deliverable
- **Status**: PASS

**Overall Gate Status**: ✅ **PASS** - All 8 constitutional principles satisfied

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-todo-chatbot/
├── plan.md              # This file (/sp.plan command output)
├── spec.md              # Feature specification (complete)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   ├── tasks-api.yaml   # OpenAPI spec for task operations
│   ├── chat-api.yaml    # OpenAPI spec for chatbot interactions
│   ├── voice-api.yaml   # OpenAPI spec for voice endpoints
│   └── auth-api.yaml    # OpenAPI spec for authentication
├── system-prompts/      # AI agent instructions (Markdown)
│   ├── intent-recognition.md
│   ├── disambiguation.md
│   └── response-formatting.md
└── checklists/
    └── requirements.md  # Quality validation checklist (complete)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── core/           # Core Todo logic
│   │   ├── models/     # SQLModel entities (Task, User, etc.)
│   │   ├── services/   # Business logic (TaskService, etc.)
│   │   └── repositories/ # Data access layer
│   ├── ai/             # AI agent interface
│   │   ├── intent/     # Intent recognition
│   │   ├── context/    # Conversation context management
│   │   └── agents/     # OpenAI Agents SDK integration
│   ├── voice/          # STT/TTS services
│   │   ├── stt.py      # Speech-to-text
│   │   └── tts.py      # Text-to-speech
│   ├── api/            # FastAPI routes
│   │   ├── tasks.py    # Task CRUD endpoints
│   │   ├── chat.py     # Chatbot endpoints
│   │   ├── voice.py    # Voice endpoints
│   │   └── auth.py     # Authentication endpoints
│   ├── integrations/   # External service integrations
│   │   ├── openai_client.py  # OpenAI API wrapper
│   │   └── mcp_client.py     # MCP SDK integration
│   ├── middleware/     # FastAPI middleware (CORS, auth, logging)
│   ├── config.py       # Configuration management
│   └── main.py         # FastAPI application entry
├── tests/
│   ├── unit/           # Unit tests for services
│   ├── integration/    # Integration tests for AI agents
│   └── contract/       # API contract tests
├── alembic/            # Database migrations
├── requirements.txt    # Python dependencies
├── Dockerfile          # Backend container image
└── .env.example        # Environment variable template

frontend/
├── src/
│   ├── app/            # Next.js App Router
│   │   ├── (chat)/     # Chat interface routes
│   │   ├── (auth)/     # Authentication routes
│   │   └── api/        # API route handlers (BFF pattern)
│   ├── components/     # React components
│   │   ├── chat/       # Chat interface components
│   │   ├── tasks/      # Task list/card components
│   │   ├── voice/      # Voice input/output components
│   │   └── ui/         # Shared UI components
│   ├── services/       # API client services
│   │   ├── taskService.ts
│   │   ├── chatService.ts
│   │   └── voiceService.ts
│   ├── hooks/          # Custom React hooks
│   │   ├── useChat.ts
│   │   ├── useVoice.ts
│   │   └── useTasks.ts
│   ├── lib/            # Utility libraries
│   │   ├── i18n/       # Internationalization (English + Urdu)
│   │   └── auth/       # Better-Auth integration
│   └── styles/         # Global styles (RTL support)
├── tests/
│   ├── unit/           # Component unit tests (Jest)
│   └── e2e/            # End-to-end tests (Playwright)
├── package.json        # Node.js dependencies
├── Dockerfile          # Frontend container image
└── .env.example        # Environment variable template

kubernetes/
├── base/               # Base Kubernetes manifests
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── postgres-statefulset.yaml
│   ├── postgres-service.yaml
│   ├── redis-deployment.yaml
│   └── redis-service.yaml
├── overlays/
│   ├── minikube/       # Local development overrides
│   │   └── kustomization.yaml
│   └── doks/           # DigitalOcean cloud overrides
│       └── kustomization.yaml
└── secrets/
    └── secrets.example.yaml  # Template for Kubernetes Secrets

docs/
├── deployment/
│   ├── minikube-setup.md
│   └── doks-setup.md
└── api/
    └── openapi-combined.yaml  # Combined API documentation
```

**Structure Decision**: Web application (Option 2) selected based on constitution requirements for separate frontend (Next.js) and backend (FastAPI) services. This structure enables:
- Independent scaling of frontend vs backend
- Clear separation between UI and business logic
- Parallel development of frontend and backend teams
- Better-Auth integration pattern for Next.js
- Container-based deployment aligned with Kubernetes requirements

## Complexity Tracking

> No constitutional violations. All requirements align with established principles. No additional complexity justification needed.

---

## Phase 0: Research & Architectural Decisions

**Objective**: Resolve all technical uncertainties and establish architectural patterns for the 5-phase implementation.

### Research Tasks

1. **Natural Language Processing Architecture**
   - **Question**: How to structure intent recognition using OpenAI ChatKit + Agents SDK + MCP SDK?
   - **Decision Criteria**: Accuracy >90%, latency <2s, supports conversation context
   - **Deliverable**: Architecture diagram + integration pattern

2. **Multilingual Language Detection**
   - **Question**: What library/approach for English vs Urdu detection with >95% accuracy?
   - **Decision Criteria**: Lightweight, supports RTL formatting, handles code-switching
   - **Deliverable**: Library recommendation + implementation pattern

3. **Voice Service Integration**
   - **Question**: OpenAI Whisper (STT) + TTS API vs alternatives for English + Urdu?
   - **Decision Criteria**: <2s latency, Urdu support, cost-effective
   - **Deliverable**: Service selection + streaming pattern

4. **Natural Language Date Parsing**
   - **Question**: Library for parsing "tomorrow", "next Monday", "in 2 hours" in English + Urdu?
   - **Decision Criteria**: Timezone-aware, multilingual support
   - **Deliverable**: Library + parsing strategy

5. **Conversation Context Management**
   - **Question**: How to maintain 5+ turns of context with pronoun resolution?
   - **Decision Criteria**: Memory efficient, supports task references
   - **Deliverable**: Context storage schema + retrieval pattern

6. **Reminder Notification System**
   - **Question**: How to schedule and deliver reminders within 1-minute SLA?
   - **Decision Criteria**: Reliable, scalable, survives pod restarts
   - **Deliverable**: Scheduler architecture (e.g., Celery + Redis, APScheduler)

7. **Recurring Task Generation**
   - **Question**: Pattern for generating task instances automatically for 12+ cycles?
   - **Decision Criteria**: Efficient, handles edge cases (DST, month boundaries)
   - **Deliverable**: Generation algorithm + storage schema

8. **Better-Auth Integration**
   - **Question**: How to integrate Better-Auth with Next.js + FastAPI architecture?
   - **Decision Criteria**: Secure, supports session management, email workflows
   - **Deliverable**: Authentication flow diagram + session handling pattern

9. **Kubernetes Secrets Management**
   - **Question**: Best practices for managing OPENAI_API_KEY across Minikube + DOKS?
   - **Decision Criteria**: Secure, environment-specific, easy rotation
   - **Deliverable**: Secrets deployment strategy

10. **Testing Strategy for AI Agents**
    - **Question**: How to write integration tests for >90% intent recognition accuracy?
    - **Decision Criteria**: Reproducible, covers edge cases, fast feedback
    - **Deliverable**: Test framework + sample test cases

**Output**: `research.md` with decisions, rationale, and alternatives for all 10 areas

---

## Phase 1: Data Models & API Contracts

**Prerequisites**: `research.md` complete

### Data Model Design (`data-model.md`)

Extract from spec.md Key Entities section and enrich with implementation details:

**Entities to Model**:
1. **Task** - Core todo entity with full attribute set
2. **User** - Authentication and preferences
3. **ConversationContext** - Chat session state
4. **Reminder** - Scheduled notifications
5. **RecurrencePattern** - Repeating task schedules

**Deliverables**:
- Entity-relationship diagram
- Detailed field specifications with types, constraints, indexes
- State transition diagrams for Task (pending → completed) and Reminder (pending → sent/cancelled)
- Validation rules from functional requirements

### API Contract Generation (`contracts/`)

Map functional requirements to RESTful endpoints:

**Contract Files**:
1. **`tasks-api.yaml`** - CRUD operations (FR-001, FR-008, FR-009)
   - POST /api/tasks - Create task
   - GET /api/tasks - List tasks (with filtering/sorting)
   - GET /api/tasks/{id} - Get task
   - PATCH /api/tasks/{id} - Update task
   - DELETE /api/tasks/{id} - Delete task
   - POST /api/tasks/{id}/complete - Mark complete

2. **`chat-api.yaml`** - Natural language interface (FR-001, FR-002, FR-007, FR-014)
   - POST /api/chat/message - Send message, receive response
   - GET /api/chat/context/{session_id} - Get conversation context
   - DELETE /api/chat/context/{session_id} - Clear context

3. **`voice-api.yaml`** - Voice interaction (FR-005, FR-006)
   - POST /api/voice/stt - Speech to text (audio upload)
   - POST /api/voice/tts - Text to speech (returns audio)
   - POST /api/voice/interact - Combined voice interaction (audio in, audio out)

4. **`auth-api.yaml`** - User management (FR-013, FR-015)
   - POST /api/auth/register - Create account
   - POST /api/auth/login - Authenticate
   - POST /api/auth/logout - End session
   - POST /api/auth/reset-password - Password reset
   - GET /api/auth/me - Get current user

**Format**: OpenAPI 3.1 specification with request/response schemas, error codes, authentication requirements

### System Prompts (`system-prompts/`)

AI agent behavior specifications in Markdown:

1. **`intent-recognition.md`** - Rules for classifying user commands into task operations
2. **`disambiguation.md`** - Strategy for handling ambiguous references
3. **`response-formatting.md`** - Templates for English/Urdu responses with RTL handling

### Quickstart Guide (`quickstart.md`)

Development setup instructions:
- Local environment setup (Python, Node.js, PostgreSQL, Redis)
- Running backend (FastAPI dev server)
- Running frontend (Next.js dev server)
- Running with Minikube (local Kubernetes)
- Environment variable configuration
- Sample API requests for testing

### Agent Context Update

Run: `.specify/scripts/bash/update-agent-context.sh claude`

Update agent context file with:
- Technology choices (FastAPI, Next.js, PostgreSQL, Redis, OpenAI SDKs)
- Architecture patterns (BFF, modular backend, OpenAPI contracts)
- Key decisions from research.md

**Output**: `data-model.md`, `contracts/*.yaml`, `system-prompts/*.md`, `quickstart.md`, updated agent context

---

## Phase 2: Ready for Task Generation

**Prerequisites**: All Phase 0 and Phase 1 artifacts complete

At this point, the plan provides sufficient architectural guidance for `/sp.tasks` to generate:
- Specific implementation tasks for each of the 5 delivery phases
- Test tasks for each user story (P1-P6)
- Deployment tasks for Minikube and DOKS

**Stopping Point**: This command completes after Phase 1. Run `/sp.tasks` next to generate actionable implementation task list.

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| OpenAI API latency >2s for voice | Medium | High | Implement streaming responses, add timeout handling, cache common phrases |
| Language detection accuracy <95% for Urdu | Medium | Medium | Use multiple detection libraries (langdetect + custom rules), add explicit language toggle |
| Conversation context memory overflow | Low | Medium | Implement context pruning after 10 turns, summarize older context |
| Kubernetes deployment complexity | Medium | High | Comprehensive documentation, scripted setup, health checks for all services |
| Better-Auth integration challenges | Medium | Medium | Follow official Next.js + API patterns, allocate extra research time |
| Natural language date parsing edge cases | High | Low | Comprehensive test suite, fallback to explicit date picker UI |
| Recurring task generation bugs (DST, leap years) | Medium | Medium | Use battle-tested library (python-dateutil), extensive unit tests |
| STT/TTS cost escalation at scale | Low | Medium | Implement usage quotas, monitor per-user costs, optimize audio formats |

---

## Success Metrics Mapping

| Success Criterion | Implementation Requirement | Validation Method |
|-------------------|----------------------------|-------------------|
| SC-001: <10s task creation | Optimize AI inference, database writes | Performance testing with timer |
| SC-002: >90% intent accuracy | Comprehensive training examples, disambiguation | Integration test suite with labeled commands |
| SC-003: >95% language detection | Multi-library approach, edge case testing | Unit tests with mixed corpus |
| SC-004: <2s voice response | Streaming audio, optimized TTS | End-to-end latency measurement |
| SC-005: 5-turn context retention | Context storage schema, pruning strategy | Integration tests with multi-turn scenarios |
| SC-006: 100% RTL correctness | CSS directionality, Unicode bidi | Visual regression tests |
| SC-007: >85% first-attempt success | Clear error messages, help prompts | User testing sessions |
| SC-008: 100 concurrent users | Load testing, horizontal pod scaling | k6/Locust load tests |
| SC-009: <1min reminder delivery | Reliable scheduler, health monitoring | Scheduler integration tests |
| SC-010: 12-cycle recurrence correctness | Robust generation algorithm, edge case tests | Unit tests for date calculations |
| SC-011: <3s authentication | Efficient password hashing, session caching | Performance benchmarks |
| SC-012: <5min deployment | Scripted setup, health checks | Deployment automation tests |

---

## Dependencies & Integration Points

### External Services
- **OpenAI API**: GPT-4 for intent recognition, Whisper for STT, TTS API
- **Email Service**: SendGrid/Mailgun for password reset, account verification (P6)
- **Container Registry**: Docker Hub or DOKS registry for image storage

### Internal Service Communication
- **Frontend → Backend**: REST API over HTTPS
- **Backend → PostgreSQL**: SQLModel ORM over connection pool
- **Backend → Redis**: Session storage, conversation context cache
- **Backend → OpenAI**: HTTP API calls with retry logic
- **Kubernetes**: Service discovery via DNS, ConfigMaps for non-sensitive config

### Environment Variables (Required)
- `OPENAI_API_KEY` - OpenAI API authentication
- `GEMINI_API_KEY` - Gemini API authentication (fallback/future)
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SESSION_SECRET` - Better-Auth session encryption key
- `SMTP_*` - Email service credentials (P6)
- `FRONTEND_URL` - For CORS configuration
- `BACKEND_URL` - For frontend API calls

---

## Next Steps

1. ✅ Complete Phase 0: Research (`research.md`)
2. ✅ Complete Phase 1: Design (`data-model.md`, `contracts/`, `system-prompts/`, `quickstart.md`)
3. ⏭️ Run `/sp.tasks` to generate implementation task list
4. ⏭️ Run `/sp.implement` to execute tasks in phased delivery order
5. ⏭️ Validate against acceptance criteria from spec.md after each phase
6. ⏭️ Deploy to Minikube for local testing (after Phase 1 implementation)
7. ⏭️ Deploy to DOKS for cloud validation (after all phases complete)
