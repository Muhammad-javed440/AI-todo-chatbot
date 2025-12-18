# Tasks: AI-Native Conversational Task Manager

**Input**: Design documents from `/specs/001-ai-todo-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/, research.md

**Tests**: Tests are included as this is a production system requiring >90% intent recognition accuracy and comprehensive validation.

**Organization**: Tasks are grouped by user story (P1-P6) to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3...)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`
- Paths shown below assume web application structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend directory structure (backend/src/{core,ai,voice,api,integrations,middleware})
- [X] T002 Create frontend directory structure (frontend/src/{app,components,services,hooks,lib,styles})
- [X] T003 [P] Initialize Python project with requirements.txt (FastAPI 0.104+, SQLModel 0.0.14+, OpenAI SDK 1.3+, pytest 7+)
- [X] T004 [P] Initialize Node.js project with package.json (Next.js 14+, TypeScript 5+, Better-Auth, Jest 29+)
- [X] T005 [P] Create backend/.env.example with required environment variables (OPENAI_API_KEY, DATABASE_URL, REDIS_URL, SESSION_SECRET)
- [X] T006 [P] Create frontend/.env.example with required environment variables (NEXT_PUBLIC_API_URL)
- [X] T007 [P] Configure backend/src/config.py for environment variable management
- [X] T008 [P] Create kubernetes/ directory structure (base/, overlays/minikube/, overlays/doks/)
- [X] T009 [P] Create docs/ directory structure (deployment/, api/)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T010 Setup PostgreSQL schema with UUID extension in backend/alembic/versions/001_initial.py
- [X] T011 Setup Redis connection configuration in backend/src/config.py
- [X] T012 [P] Create base SQLModel configuration in backend/src/core/models/__init__.py
- [X] T013 [P] Implement database session management in backend/src/core/database.py
- [X] T014 [P] Create FastAPI application entry point in backend/src/main.py with CORS middleware
- [X] T015 [P] Implement authentication middleware in backend/src/middleware/auth.py (session validation)
- [X] T016 [P] Create logging middleware in backend/src/middleware/logging.py
- [X] T017 [P] Setup Next.js App Router structure in frontend/src/app/layout.tsx
- [X] T018 [P] Configure TypeScript compiler options in frontend/tsconfig.json
- [X] T019 [P] Setup i18n infrastructure for English + Urdu in frontend/src/lib/i18n/
- [X] T020 Create language detection utility in backend/src/ai/language_detection.py (langdetect + custom Urdu rules)
- [X] T021 [P] Setup OpenAI client wrapper in backend/src/integrations/openai_client.py
- [X] T022 [P] Create error handling utilities in backend/src/api/errors.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Basic Task Management via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Enable users to create, view, update, complete, and delete tasks using conversational commands in English or Urdu

**Independent Test**: Send "Add a task to buy groceries" and "اپنے کام کی فہرست دکھائیں", verify tasks are created and displayed with correct language responses

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T023 [P] [US1] Create intent recognition test suite in backend/tests/integration/test_intent_recognition.py (100 labeled test cases)
- [ ] T024 [P] [US1] Create Task model unit tests in backend/tests/unit/test_task_model.py
- [ ] T025 [P] [US1] Create TaskService unit tests in backend/tests/unit/test_task_service.py
- [ ] T026 [P] [US1] Create chat API contract tests in backend/tests/contract/test_chat_api.py
- [ ] T027 [P] [US1] Create task API contract tests in backend/tests/contract/test_task_api.py

### Implementation for User Story 1

- [ ] T028 [P] [US1] Create Task model in backend/src/core/models/task.py (SQLModel with basic fields: id, title, description, status, created_at)
- [ ] T029 [P] [US1] Create User model in backend/src/core/models/user.py (for P6, but basic version needed for task ownership)
- [ ] T030 [P] [US1] Create ConversationContext model in backend/src/core/models/conversation.py
- [ ] T031 [US1] Create TaskRepository in backend/src/core/repositories/task_repository.py (CRUD operations)
- [ ] T032 [US1] Create TaskService in backend/src/core/services/task_service.py (business logic for create, read, update, delete, complete)
- [ ] T033 [US1] Load system prompts from specs/001-ai-todo-chatbot/system-prompts/ in backend/src/ai/prompts.py
- [ ] T034 [US1] Implement intent recognition using GPT-4 in backend/src/ai/intent/recognizer.py (6 intent categories: CREATE, LIST, UPDATE, DELETE, COMPLETE, AMBIGUOUS)
- [ ] T035 [US1] Implement entity extraction in backend/src/ai/intent/extractor.py (task title, priority, tags, dates)
- [ ] T036 [US1] Implement conversation context manager in backend/src/ai/context/manager.py (Redis-backed, 10-message window)
- [ ] T037 [US1] Implement disambiguation logic in backend/src/ai/disambiguation.py (clarifying questions for ambiguous references)
- [ ] T038 [US1] Implement response formatter in backend/src/ai/response_formatter.py (language-matched templates with RTL support)
- [ ] T039 [US1] Create task API routes in backend/src/api/tasks.py (POST /api/tasks, GET /api/tasks, GET /api/tasks/{id}, PATCH /api/tasks/{id}, DELETE /api/tasks/{id}, POST /api/tasks/{id}/complete)
- [ ] T040 [US1] Create chat API routes in backend/src/api/chat.py (POST /api/chat/message)
- [ ] T041 [US1] Implement chat message handler in backend/src/ai/chat_handler.py (orchestrates intent → service → response)
- [ ] T042 [P] [US1] Create task list React component in frontend/src/components/tasks/TaskList.tsx
- [ ] T043 [P] [US1] Create task card component in frontend/src/components/tasks/TaskCard.tsx
- [ ] T044 [P] [US1] Create chat interface component in frontend/src/components/chat/ChatInterface.tsx (text input, message history)
- [ ] T045 [P] [US1] Create chat message component in frontend/src/components/chat/ChatMessage.tsx (with RTL support)
- [ ] T046 [US1] Implement task API service in frontend/src/services/taskService.ts (API client)
- [ ] T047 [US1] Implement chat API service in frontend/src/services/chatService.ts
- [ ] T048 [US1] Create useChat hook in frontend/src/hooks/useChat.ts (manage conversation state)
- [ ] T049 [US1] Create useTasks hook in frontend/src/hooks/useTasks.ts (fetch, create, update, delete)
- [ ] T050 [US1] Create main chat page in frontend/src/app/(chat)/page.tsx
- [ ] T051 [US1] Add RTL CSS support in frontend/src/styles/rtl.css (Urdu text directionality)
- [ ] T052 [US1] Run integration tests and verify >90% intent recognition accuracy

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently - MVP COMPLETE!

---

## Phase 4: User Story 2 - Voice-Enabled Task Interaction (Priority: P2)

**Goal**: Enable hands-free voice commands and spoken responses in English and Urdu

**Independent Test**: Speak "Add task: prepare presentation", verify task is created and voice confirmation is played

### Tests for User Story 2

- [ ] T053 [P] [US2] Create voice API contract tests in backend/tests/contract/test_voice_api.py
- [ ] T054 [P] [US2] Create STT/TTS integration tests in backend/tests/integration/test_voice_services.py

### Implementation for User Story 2

- [ ] T055 [P] [US2] Implement speech-to-text service in backend/src/voice/stt.py (OpenAI Whisper API integration)
- [ ] T056 [P] [US2] Implement text-to-speech service in backend/src/voice/tts.py (OpenAI TTS API integration)
- [ ] T057 [US2] Create voice API routes in backend/src/api/voice.py (POST /api/voice/stt, POST /api/voice/tts, POST /api/voice/interact)
- [ ] T058 [US2] Implement audio file upload handling in backend/src/api/voice.py (multipart/form-data)
- [ ] T059 [P] [US2] Create voice input component in frontend/src/components/voice/VoiceInput.tsx (microphone access, recording)
- [ ] T060 [P] [US2] Create voice output component in frontend/src/components/voice/VoiceOutput.tsx (audio playback)
- [ ] T061 [US2] Implement useVoice hook in frontend/src/hooks/useVoice.ts (manage recording state, send audio)
- [ ] T062 [US2] Integrate voice components into chat interface in frontend/src/components/chat/ChatInterface.tsx
- [ ] T063 [US2] Add voice mode toggle and progress indicators
- [ ] T064 [US2] Optimize audio streaming for <2s latency
- [ ] T065 [US2] Test voice interaction end-to-end in both languages

**Checkpoint**: Voice interaction should work independently, can use either text or voice

---

## Phase 5: User Story 3 - Task Organization with Priorities and Tags (Priority: P3)

**Goal**: Enable task organization using priorities (high/medium/low) and custom tags for filtering and sorting

**Independent Test**: Create "Add high priority task: submit proposal with tag work", verify filtering by "Show all high priority tasks"

### Tests for User Story 3

- [ ] T066 [P] [US3] Create tag filtering unit tests in backend/tests/unit/test_task_filters.py
- [ ] T067 [P] [US3] Create priority sorting integration tests in backend/tests/integration/test_task_sorting.py

### Implementation for User Story 3

- [ ] T068 [US3] Alter Task model to add priority and tags fields in backend/alembic/versions/002_add_priority_tags.py
- [ ] T069 [US3] Update Task model in backend/src/core/models/task.py (add priority ENUM, tags ARRAY)
- [ ] T070 [US3] Add GIN index for tags in migration
- [ ] T071 [US3] Extend TaskService with filtering logic in backend/src/core/services/task_service.py (filter by status, priority, tags)
- [ ] T072 [US3] Extend TaskService with sorting logic (sort by created_at, due_date, priority, title)
- [ ] T073 [US3] Update intent recognition to extract priorities and tags from commands
- [ ] T074 [US3] Update task API routes to support query parameters (status, priority, tags, sort_by, sort_order)
- [ ] T075 [P] [US3] Create priority badge component in frontend/src/components/tasks/PriorityBadge.tsx
- [ ] T076 [P] [US3] Create tag chip component in frontend/src/components/tasks/TagChip.tsx
- [ ] T077 [US3] Add filters UI to task list in frontend/src/components/tasks/TaskFilters.tsx
- [ ] T078 [US3] Update useTasks hook to support filtering and sorting
- [ ] T079 [US3] Test natural language commands for priority and tag management

**Checkpoint**: Task organization features should work independently

---

## Phase 6: User Story 4 - Due Dates and Reminder Notifications (Priority: P4)

**Goal**: Enable due date setting and reminder notifications using natural language date expressions

**Independent Test**: Create "Add task: doctor appointment due tomorrow at 3pm", verify reminder triggers before due date

### Tests for User Story 4

- [ ] T080 [P] [US4] Create date parsing unit tests in backend/tests/unit/test_date_parser.py
- [ ] T081 [P] [US4] Create reminder scheduling integration tests in backend/tests/integration/test_reminders.py

### Implementation for User Story 4

- [ ] T082 [US4] Alter Task model to add due_date field in backend/alembic/versions/003_add_due_dates.py
- [ ] T083 [P] [US4] Create Reminder model in backend/src/core/models/reminder.py
- [ ] T084 [US4] Update Task model in backend/src/core/models/task.py (add due_date TIMESTAMPTZ)
- [ ] T085 [US4] Implement date parser in backend/src/ai/date_parser.py (dateparser + custom Urdu patterns)
- [ ] T086 [US4] Update intent recognition to extract due dates from commands
- [ ] T087 [US4] Create ReminderService in backend/src/core/services/reminder_service.py (schedule, send, cancel)
- [ ] T088 [US4] Setup APScheduler with PostgreSQL jobstore in backend/src/core/scheduler.py
- [ ] T089 [US4] Implement reminder checker background task (runs every 30 seconds)
- [ ] T090 [US4] Implement notification delivery (WebSocket push + email fallback)
- [ ] T091 [US4] Update TaskService to create/cancel reminders when tasks are created/completed
- [ ] T092 [US4] Add reminder API routes in backend/src/api/reminders.py (if needed for manual management)
- [ ] T093 [P] [US4] Create date picker component in frontend/src/components/tasks/DatePicker.tsx
- [ ] T094 [P] [US4] Create reminder display component in frontend/src/components/tasks/ReminderBadge.tsx
- [ ] T095 [US4] Update task card to show due dates and reminder status
- [ ] T096 [US4] Implement WebSocket connection for real-time notifications in frontend
- [ ] T097 [US4] Test date parsing for various expressions (tomorrow, next Monday, اگلے ہفتے)
- [ ] T098 [US4] Verify reminder delivery <1 minute SLA

**Checkpoint**: Due dates and reminders should work independently

---

## Phase 7: User Story 5 - Recurring Tasks and Schedules (Priority: P5)

**Goal**: Enable creation of recurring tasks with customizable schedules (daily, weekly, monthly, custom)

**Independent Test**: Create "Add recurring task: water plants every Monday", verify instances generate automatically

### Tests for User Story 5

- [ ] T099 [P] [US5] Create recurrence calculation unit tests in backend/tests/unit/test_recurrence.py (test DST, leap years)
- [ ] T100 [P] [US5] Create task instance generation integration tests in backend/tests/integration/test_recurring_tasks.py

### Implementation for User Story 5

- [ ] T101 [US5] Alter Task model to add recurrence fields in backend/alembic/versions/004_add_recurrence.py
- [ ] T102 [P] [US5] Create RecurrencePattern model in backend/src/core/models/recurrence.py
- [ ] T103 [US5] Update Task model in backend/src/core/models/task.py (add recurrence_pattern_id, parent_task_id)
- [ ] T104 [US5] Implement recurrence calculator in backend/src/core/services/recurrence_calculator.py (python-dateutil)
- [ ] T105 [US5] Implement task instance generator in backend/src/core/services/instance_generator.py
- [ ] T106 [US5] Setup background job to check for due recurring task instances (runs every 5 minutes)
- [ ] T107 [US5] Update intent recognition to extract recurrence patterns (daily, weekly, monthly, custom)
- [ ] T108 [US5] Extend TaskService to handle recurring task creation, modification, cancellation
- [ ] T109 [P] [US5] Create recurrence schedule display component in frontend/src/components/tasks/RecurrenceDisplay.tsx
- [ ] T110 [US5] Update task card to show recurrence information
- [ ] T111 [US5] Test recurrence for 12+ cycles to verify correctness
- [ ] T112 [US5] Test edge cases: DST transitions, month boundaries (Feb 31 → Feb 28/29)

**Checkpoint**: Recurring tasks should work independently

---

## Phase 8: User Story 6 - User Authentication and Personal Task Lists (Priority: P6)

**Goal**: Enable multi-user accounts with secure authentication and isolated task lists

**Independent Test**: Create two accounts, add tasks to each, verify proper isolation after authentication

### Tests for User Story 6

- [ ] T113 [P] [US6] Create authentication integration tests in backend/tests/integration/test_auth.py
- [ ] T114 [P] [US6] Create user isolation unit tests in backend/tests/unit/test_user_isolation.py

### Implementation for User Story 6

- [ ] T115 [US6] Extend User model with full authentication fields in backend/alembic/versions/005_add_user_auth.py
- [ ] T116 [US6] Update User model in backend/src/core/models/user.py (password_hash, failed_login_attempts, locked_until, etc.)
- [ ] T117 [US6] Implement UserService in backend/src/core/services/user_service.py (registration, login, password reset)
- [ ] T118 [US6] Implement password hashing utility in backend/src/core/security.py (bcrypt cost 12)
- [ ] T119 [US6] Implement session management with Redis in backend/src/core/sessions.py
- [ ] T120 [US6] Create auth API routes in backend/src/api/auth.py (POST /api/auth/register, POST /api/auth/login, POST /api/auth/logout, GET /api/auth/me)
- [ ] T121 [US6] Implement account lockout logic (5 failed attempts → 30 min lockout)
- [ ] T122 [US6] Update authentication middleware to enforce session validation on protected routes
- [ ] T123 [US6] Setup email service integration for password reset in backend/src/integrations/email_service.py
- [ ] T124 [P] [US6] Setup Better-Auth in frontend/src/lib/auth/config.ts
- [ ] T125 [P] [US6] Create login page in frontend/src/app/(auth)/login/page.tsx
- [ ] T126 [P] [US6] Create registration page in frontend/src/app/(auth)/register/page.tsx
- [ ] T127 [P] [US6] Create password reset flow in frontend/src/app/(auth)/reset-password/page.tsx
- [ ] T128 [US6] Implement useAuth hook in frontend/src/hooks/useAuth.ts
- [ ] T129 [US6] Add authentication guards to protected routes
- [ ] T130 [US6] Update all API calls to include authentication tokens
- [ ] T131 [US6] Test user isolation: verify tasks are not visible across accounts
- [ ] T132 [US6] Test session expiry and re-authentication flow

**Checkpoint**: Multi-user authentication should work independently

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T133 [P] Create comprehensive API documentation in docs/api/openapi-combined.yaml
- [ ] T134 [P] Create Minikube deployment guide in docs/deployment/minikube-setup.md
- [ ] T135 [P] Create DOKS deployment guide in docs/deployment/doks-setup.md
- [ ] T136 [P] Create Kubernetes base manifests in kubernetes/base/ (backend, frontend, postgres, redis deployments and services)
- [ ] T137 [P] Create Minikube Kustomize overlay in kubernetes/overlays/minikube/kustomization.yaml
- [ ] T138 [P] Create DOKS Kustomize overlay in kubernetes/overlays/doks/kustomization.yaml
- [ ] T139 [P] Create Kubernetes secrets template in kubernetes/secrets/secrets.example.yaml
- [ ] T140 Create backend Dockerfile in backend/Dockerfile (multi-stage build)
- [ ] T141 Create frontend Dockerfile in frontend/Dockerfile (multi-stage build)
- [ ] T142 [P] Implement health check endpoints (GET /health, GET /ready)
- [ ] T143 [P] Add comprehensive logging throughout backend services
- [ ] T144 [P] Implement error tracking and monitoring setup
- [ ] T145 [P] Add performance monitoring (latency tracking for <10s task creation, <2s voice)
- [ ] T146 [P] Create load testing scripts with k6 in tests/load/
- [ ] T147 [P] Run load tests to verify 100 concurrent users support
- [ ] T148 [P] Optimize database queries with query analysis
- [ ] T149 [P] Implement connection pooling for PostgreSQL and Redis
- [ ] T150 [P] Add input validation and sanitization across all endpoints (prevent injection attacks)
- [ ] T151 [P] Security audit: verify no secrets in code/config, environment variables only
- [ ] T152 [P] Create end-to-end test suite with Playwright in frontend/tests/e2e/
- [ ] T153 Run full test suite (unit, integration, contract, E2E) and verify all pass
- [ ] T154 Deploy to Minikube and validate all services are healthy
- [ ] T155 Deploy to DOKS and validate cloud deployment
- [ ] T156 Validate all 12 success criteria from spec.md are met
- [ ] T157 Create demo walkthrough documentation
- [ ] T158 Run quickstart validation from specs/001-ai-todo-chatbot/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational (Phase 2) - MVP foundation
- **User Story 2 (Phase 4)**: Depends on Foundational (Phase 2) - Can run parallel to US1 with different team
- **User Story 3 (Phase 5)**: Depends on Foundational (Phase 2) - Can run parallel to US1/US2 with different team
- **User Story 4 (Phase 6)**: Depends on Foundational (Phase 2) and benefits from US3 (priorities)
- **User Story 5 (Phase 7)**: Depends on Foundational (Phase 2) and US4 (due dates)
- **User Story 6 (Phase 8)**: Depends on Foundational (Phase 2) - Can run parallel to other stories
- **Polish (Phase 9)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - MVP! No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational - Builds on US1 but independently testable
- **User Story 3 (P3)**: Can start after Foundational - Extends US1 but independently testable
- **User Story 4 (P4)**: Can start after Foundational - Benefits from US3 priorities but not required
- **User Story 5 (P5)**: Needs US4 (due dates for recurring schedules)
- **User Story 6 (P6)**: Can start after Foundational - Independent of other stories

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints/API routes
- Backend endpoints before frontend components
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes:
  - US1, US2, US3, US6 can all start in parallel (different teams)
  - US4 can start after US3 complete (benefits from priorities)
  - US5 must wait for US4 (needs due dates)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Frontend and backend components marked [P] can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task T023: "Create intent recognition test suite in backend/tests/integration/test_intent_recognition.py"
Task T024: "Create Task model unit tests in backend/tests/unit/test_task_model.py"
Task T025: "Create TaskService unit tests in backend/tests/unit/test_task_service.py"
Task T026: "Create chat API contract tests in backend/tests/contract/test_chat_api.py"
Task T027: "Create task API contract tests in backend/tests/contract/test_task_api.py"

# Launch all models for User Story 1 together:
Task T028: "Create Task model in backend/src/core/models/task.py"
Task T029: "Create User model in backend/src/core/models/user.py"
Task T030: "Create ConversationContext model in backend/src/core/models/conversation.py"

# Launch frontend components together:
Task T042: "Create task list React component in frontend/src/components/tasks/TaskList.tsx"
Task T043: "Create task card component in frontend/src/components/tasks/TaskCard.tsx"
Task T044: "Create chat interface component in frontend/src/components/chat/ChatInterface.tsx"
Task T045: "Create chat message component in frontend/src/components/chat/ChatMessage.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T009)
2. Complete Phase 2: Foundational (T010-T022) - CRITICAL, blocks all stories
3. Complete Phase 3: User Story 1 (T023-T052)
4. **STOP and VALIDATE**: Test User Story 1 independently with natural language commands
5. Deploy to Minikube for local testing
6. Demo MVP: Text-based conversational task manager in English + Urdu

**MVP Delivers**: Basic CRUD via natural language chatbot - fully functional, deployable system!

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (T023-T052) → Test independently → **Deploy/Demo MVP!**
3. Add User Story 2 (T053-T065) → Test voice interaction → Deploy/Demo
4. Add User Story 3 (T066-T079) → Test priorities/tags → Deploy/Demo
5. Add User Story 4 (T080-T098) → Test due dates/reminders → Deploy/Demo
6. Add User Story 5 (T099-T112) → Test recurring tasks → Deploy/Demo
7. Add User Story 6 (T113-T132) → Test multi-user auth → Deploy/Demo
8. Add Polish (T133-T158) → Production-ready deployment

Each increment adds value without breaking previous stories!

### Parallel Team Strategy

With multiple developers, after Foundational complete:

- **Team A**: User Story 1 (T023-T052) - MVP priority
- **Team B**: User Story 2 (T053-T065) - Voice features
- **Team C**: User Story 6 (T113-T132) - Authentication
- **Team D**: Polish tasks (T136-T141) - Kubernetes setup

Stories complete and integrate independently, then merge for comprehensive system.

---

## Task Count Summary

- **Total Tasks**: 158
- **Setup Phase**: 9 tasks
- **Foundational Phase**: 13 tasks (CRITICAL - blocks all stories)
- **User Story 1 (P1)**: 30 tasks (including 5 test tasks) - **MVP**
- **User Story 2 (P2)**: 13 tasks (including 2 test tasks)
- **User Story 3 (P3)**: 14 tasks (including 2 test tasks)
- **User Story 4 (P4)**: 19 tasks (including 2 test tasks)
- **User Story 5 (P5)**: 14 tasks (including 2 test tasks)
- **User Story 6 (P6)**: 20 tasks (including 2 test tasks)
- **Polish Phase**: 26 tasks

**Parallel Tasks**: 82 tasks marked [P] can run in parallel within their phase
**Test Tasks**: 15 test tasks across all user stories
**MVP Scope**: Setup (9) + Foundational (13) + US1 (30) = **52 tasks for MVP**

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- MVP = User Story 1 only (52 tasks)
- Full system = All 6 user stories (158 tasks)
