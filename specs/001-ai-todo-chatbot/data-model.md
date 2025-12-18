# Data Model: AI-Native Conversational Task Manager

**Feature**: 001-ai-todo-chatbot
**Created**: 2025-12-13
**Purpose**: Define entity schemas, relationships, validation rules, and state machines for the task management system

## Entity-Relationship Overview

```
┌─────────┐       owns        ┌──────┐      has       ┌──────────────────┐
│  User   │─────────────────>│ Task │──────────────>│ RecurrencePattern│
└─────────┘                   └──────┘                └──────────────────┘
     │                           │
     │ participates              │ triggers
     │                           │
     ▼                           ▼
┌───────────────────┐        ┌──────────┐
│ConversationContext│        │ Reminder │
└───────────────────┘        └──────────┘
```

## Core Entities

### 1. Task

**Purpose**: Represents a single todo item with full lifecycle management

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier |
| `user_id` | UUID | FK(User.id), NOT NULL, INDEX | Owner reference |
| `title` | VARCHAR(500) | NOT NULL, TRIM | Task title |
| `description` | TEXT | NULLABLE | Detailed task description |
| `status` | ENUM | NOT NULL, DEFAULT 'pending' | pending \| completed |
| `priority` | ENUM | NOT NULL, DEFAULT 'medium' | high \| medium \| low |
| `tags` | ARRAY[VARCHAR(50)] | DEFAULT [], INDEX(GIN) | Categorization tags |
| `due_date` | TIMESTAMPTZ | NULLABLE, INDEX | When task is due |
| `recurrence_pattern_id` | UUID | FK(RecurrencePattern.id), NULLABLE | Link to recurrence |
| `parent_task_id` | UUID | FK(Task.id), NULLABLE | For recurring instances |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Creation timestamp |
| `completed_at` | TIMESTAMPTZ | NULLABLE | Completion timestamp |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification |

**Indexes**:
- PRIMARY KEY (id)
- INDEX ON (user_id, status) - For user's pending tasks query
- INDEX ON (user_id, due_date) WHERE due_date IS NOT NULL - For upcoming tasks
- GIN INDEX ON (tags) - For tag-based filtering
- INDEX ON (parent_task_id) WHERE parent_task_id IS NOT NULL - For recurring task instances

**Validation Rules** (from FR-009):
- title: 1-500 characters, non-empty after trim
- description: 0-5000 characters
- tags: 0-20 tags, each 1-50 characters, alphanumeric + hyphen/underscore
- due_date: Must be >= created_at if specified
- If parent_task_id is set, recurrence_pattern_id must be NULL (instances don't have patterns)

**State Transitions**:
```
┌─────────┐    complete()    ┌───────────┐
│ pending │ ──────────────> │ completed │
└─────────┘                  └───────────┘
     ▲                            │
     │        reopen()            │
     └────────────────────────────┘
```

**Business Rules**:
- Completing a task sets `completed_at` to NOW() and `status` to 'completed'
- Reopening a task sets `completed_at` to NULL and `status` to 'pending'
- Completing a recurring task instance does NOT affect parent or future instances
- Deleting a parent task marks all future instances as deleted (soft delete)

---

### 2. User

**Purpose**: Represents an authenticated user with preferences and security credentials

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier |
| `email` | VARCHAR(255) | NOT NULL, UNIQUE, INDEX | Email address (login) |
| `password_hash` | VARCHAR(255) | NOT NULL | Bcrypt hash (cost 12) |
| `preferred_language` | ENUM | NOT NULL, DEFAULT 'en' | en \| ur |
| `is_active` | BOOLEAN | NOT NULL, DEFAULT TRUE | Account active flag |
| `email_verified` | BOOLEAN | NOT NULL, DEFAULT FALSE | Email verification status |
| `failed_login_attempts` | INT | NOT NULL, DEFAULT 0 | Lockout tracking |
| `locked_until` | TIMESTAMPTZ | NULLABLE | Account lockout expiry |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Registration timestamp |
| `last_login_at` | TIMESTAMPTZ | NULLABLE | Last successful login |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification |

**Indexes**:
- PRIMARY KEY (id)
- UNIQUE INDEX ON (email)
- INDEX ON (email, is_active) - For login queries

**Validation Rules** (from FR-013, FR-015):
- email: Valid email format (RFC 5322), lowercase normalized
- password_hash: Never stored in plaintext, bcrypt with cost 12 minimum
- failed_login_attempts: Auto-reset to 0 on successful login
- locked_until: Auto-lock after 5 failed attempts for 30 minutes

**Security Rules**:
- Passwords must be >= 8 characters with uppercase, lowercase, number
- Email verification required before full account access (FR-013)
- Account lockout: 5 failed attempts → 30 min lockout
- Password reset tokens expire after 1 hour
- Sessions expire after 30 minutes of inactivity

---

### 3. ConversationContext

**Purpose**: Maintains chat session state for multi-turn conversation continuity

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier |
| `session_id` | VARCHAR(255) | NOT NULL, UNIQUE, INDEX | Client session identifier |
| `user_id` | UUID | FK(User.id), NOT NULL, INDEX | User reference |
| `active_language` | ENUM | NOT NULL | en \| ur |
| `message_history` | JSONB | NOT NULL, DEFAULT '[]' | Recent messages (max 10 turns) |
| `referenced_tasks` | ARRAY[UUID] | DEFAULT [] | Recently mentioned task IDs |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Session start |
| `last_activity_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last message timestamp |
| `expires_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() + INTERVAL '30 minutes' | Session expiry |

**Indexes**:
- PRIMARY KEY (id)
- UNIQUE INDEX ON (session_id)
- INDEX ON (user_id, last_activity_at) - For active sessions query
- INDEX ON (expires_at) - For cleanup jobs

**JSON Schema for message_history**:
```json
[
  {
    "role": "user" | "assistant",
    "content": "string",
    "timestamp": "ISO 8601",
    "language": "en" | "ur"
  }
]
```

**Validation Rules** (from FR-014, SC-005):
- message_history: Max 10 messages (5 user + 5 assistant turns)
- referenced_tasks: Max 10 task IDs (pruned FIFO)
- Session auto-expires after 30 minutes of inactivity
- expires_at: Extended by 30 minutes on each message

**Context Pruning Strategy**:
- Keep last 10 messages (5 turns) in message_history
- Older messages summarized and moved to `context_summary` JSONB field
- referenced_tasks limited to last 10 mentioned tasks

---

### 4. Reminder

**Purpose**: Scheduled notifications for tasks with due dates

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier |
| `task_id` | UUID | FK(Task.id), NOT NULL, INDEX, ON DELETE CASCADE | Associated task |
| `user_id` | UUID | FK(User.id), NOT NULL, INDEX | User to notify |
| `trigger_at` | TIMESTAMPTZ | NOT NULL, INDEX | When to trigger reminder |
| `message` | TEXT | NOT NULL | Reminder message template |
| `status` | ENUM | NOT NULL, DEFAULT 'pending' | pending \| sent \| cancelled |
| `sent_at` | TIMESTAMPTZ | NULLABLE | When reminder was delivered |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Reminder creation |

**Indexes**:
- PRIMARY KEY (id)
- INDEX ON (trigger_at, status) WHERE status = 'pending' - For scheduler query
- INDEX ON (task_id) - For task reminder lookup
- INDEX ON (user_id) - For user reminder queries

**Validation Rules** (from FR-011, SC-009):
- trigger_at: Must be < task.due_date
- message: Autogenerated from template "Reminder: {task.title} due at {due_date}"
- Delivery SLA: <1 minute from trigger_at (SC-009)

**State Transitions**:
```
┌─────────┐    send()     ┌──────┐
│ pending │ ───────────> │ sent │
└─────────┘               └──────┘
     │
     │ cancel()
     ▼
┌───────────┐
│ cancelled │
└───────────┘
```

**Business Rules**:
- Completing a task automatically cancels all pending reminders (ON DELETE CASCADE)
- Reminders are checked every 30 seconds by scheduler
- Failed delivery attempts retry 3 times with exponential backoff
- Cancelled reminders are soft-deleted (retain for audit)

---

### 5. RecurrencePattern

**Purpose**: Defines repeating task schedules with flexible recurrence rules

**Fields**:

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `id` | UUID | PK, NOT NULL, DEFAULT uuid_generate_v4() | Unique identifier |
| `parent_task_id` | UUID | FK(Task.id), NOT NULL, UNIQUE, ON DELETE CASCADE | Master task |
| `frequency` | ENUM | NOT NULL | daily \| weekly \| monthly \| custom |
| `interval` | INT | NOT NULL, DEFAULT 1, CHECK (> 0) | Frequency multiplier |
| `days_of_week` | ARRAY[INT] | NULLABLE, CHECK (0-6) | For weekly (0=Mon, 6=Sun) |
| `day_of_month` | INT | NULLABLE, CHECK (1-31) | For monthly |
| `end_date` | TIMESTAMPTZ | NULLABLE | When recurrence stops |
| `next_occurrence` | TIMESTAMPTZ | NOT NULL, INDEX | Next instance generation time |
| `created_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Pattern creation |
| `updated_at` | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification |

**Indexes**:
- PRIMARY KEY (id)
- UNIQUE INDEX ON (parent_task_id)
- INDEX ON (next_occurrence) WHERE end_date IS NULL OR next_occurrence < end_date - For scheduler

**Validation Rules** (from FR-012, SC-010):
- frequency='daily': days_of_week and day_of_month must be NULL
- frequency='weekly': days_of_week required (1-7 elements), day_of_month NULL
- frequency='monthly': day_of_month required (1-31), days_of_week NULL
- frequency='custom': Use interval with days_of_week for complex patterns
- interval: Must be > 0 (e.g., interval=2 with frequency=daily = every 2 days)
- end_date: If specified, must be > next_occurrence

**Recurrence Examples**:
- Daily: `{ frequency: 'daily', interval: 1 }` → Every day
- Weekly: `{ frequency: 'weekly', interval: 1, days_of_week: [0,2,4] }` → Mon/Wed/Fri
- Monthly: `{ frequency: 'monthly', interval: 1, day_of_month: 15 }` → 15th of each month
- Custom: `{ frequency: 'weekly', interval: 2, days_of_week: [1] }` → Every other Tuesday

**Next Occurrence Calculation**:
```python
# Pseudocode for daily
next_occurrence = current_occurrence + timedelta(days=interval)

# Pseudocode for weekly
next_occurrence = current_occurrence + timedelta(weeks=interval)
# Adjust to next matching day_of_week

# Pseudocode for monthly
next_occurrence = (current_occurrence + relativedelta(months=interval)).replace(day=day_of_month)
# Handle month boundary issues (e.g., day_of_month=31 in February → last day of month)
```

**Business Rules**:
- Instance generation: Creates new Task with parent_task_id = parent_task_id
- Generation trigger: When NOW() >= next_occurrence
- After generation: Update next_occurrence to next scheduled time
- Handles DST transitions by storing in UTC (TIMESTAMPTZ)
- Stops generation when end_date is reached or parent task deleted

---

## Relationships

### One-to-Many Relationships

1. **User → Task** (1:N)
   - One user owns many tasks
   - FK: Task.user_id → User.id
   - ON DELETE CASCADE: Deleting user deletes all tasks

2. **User → ConversationContext** (1:N)
   - One user has many chat sessions
   - FK: ConversationContext.user_id → User.id
   - ON DELETE CASCADE: Deleting user deletes sessions

3. **Task → Reminder** (1:N)
   - One task can have multiple reminders
   - FK: Reminder.task_id → Task.id
   - ON DELETE CASCADE: Deleting task deletes reminders

### One-to-One Relationships

4. **Task → RecurrencePattern** (1:1)
   - One task (master) has one recurrence pattern
   - FK: RecurrencePattern.parent_task_id → Task.id
   - ON DELETE CASCADE: Deleting task deletes pattern

### Self-Referential Relationships

5. **Task → Task** (1:N, recurring instances)
   - One parent task has many instance tasks
   - FK: Task.parent_task_id → Task.id
   - ON DELETE SET NULL: Deleting parent marks instances orphaned

---

## Database Indexes Strategy

### Performance-Critical Queries

1. **User's Pending Tasks** (most frequent)
   ```sql
   SELECT * FROM tasks
   WHERE user_id = ? AND status = 'pending'
   ORDER BY created_at DESC;
   ```
   Index: `(user_id, status, created_at DESC)`

2. **Upcoming Tasks with Due Dates**
   ```sql
   SELECT * FROM tasks
   WHERE user_id = ? AND due_date >= NOW() AND status = 'pending'
   ORDER BY due_date ASC;
   ```
   Index: `(user_id, due_date) WHERE due_date IS NOT NULL`

3. **Tag-Based Filtering**
   ```sql
   SELECT * FROM tasks
   WHERE user_id = ? AND 'work' = ANY(tags);
   ```
   Index: GIN index on `tags`

4. **Pending Reminders for Scheduler**
   ```sql
   SELECT * FROM reminders
   WHERE trigger_at <= NOW() AND status = 'pending'
   ORDER BY trigger_at ASC
   LIMIT 100;
   ```
   Index: `(trigger_at, status) WHERE status = 'pending'`

5. **Recurring Task Generation**
   ```sql
   SELECT * FROM recurrence_patterns
   WHERE next_occurrence <= NOW() AND (end_date IS NULL OR next_occurrence < end_date);
   ```
   Index: `(next_occurrence) WHERE end_date IS NULL OR next_occurrence < end_date`

---

## Data Validation Summary

| Entity | FR References | Validation Rules |
|--------|---------------|------------------|
| Task | FR-001, FR-009 | title non-empty, status enum, priority enum, tags array, due_date future |
| User | FR-013, FR-015 | email unique + valid, password bcrypt, lockout after 5 attempts |
| ConversationContext | FR-014, SC-005 | max 10 messages, auto-expire 30min, language enum |
| Reminder | FR-011, SC-009 | trigger_at < due_date, delivery SLA <1min |
| RecurrencePattern | FR-012, SC-010 | frequency-specific rules, interval > 0, next_occurrence calculated |

---

## Migration Strategy

### Phase 1 (P1 - Basic CRUD)
- Create: User, Task (basic fields only)
- Indexes: user_id, status, created_at

### Phase 2 (P3 - Organization)
- Alter Task: Add tags (GIN index)
- Add indexes for tag filtering

### Phase 3 (P4 - Temporal)
- Alter Task: Add due_date
- Create: Reminder
- Add indexes for due_date, trigger_at

### Phase 4 (P5 - Recurrence)
- Alter Task: Add recurrence_pattern_id, parent_task_id
- Create: RecurrencePattern
- Add indexes for recurring tasks

### Phase 5 (P6 - Auth)
- Create: ConversationContext (already needed in P1)
- Add full User fields (email_verified, lockout, etc.)

---

## Storage Estimates

### Initial Scale (1000 users, 6 months)

| Entity | Rows | Avg Size | Total |
|--------|------|----------|-------|
| User | 1,000 | 512 bytes | 0.5 MB |
| Task | 50,000 | 1 KB | 50 MB |
| ConversationContext | 10,000 | 8 KB | 80 MB |
| Reminder | 15,000 | 512 bytes | 7.5 MB |
| RecurrencePattern | 5,000 | 256 bytes | 1.25 MB |

**Total**: ~140 MB (well under limits)

### Growth Projection (10,000 users, 1 year)
- Tasks: 500,000 → 500 MB
- Contexts: 100,000 → 800 MB
- Total: ~1.4 GB

**Recommendation**: PostgreSQL 15+ handles this easily. Consider partitioning tasks table by user_id after 1M rows.

---

## Consistency & Integrity

### Transactional Boundaries

1. **Task Creation with Reminder**
   ```sql
   BEGIN;
   INSERT INTO tasks (...) RETURNING id;
   INSERT INTO reminders (task_id, ...) VALUES (?);
   COMMIT;
   ```

2. **Recurring Task Instance Generation**
   ```sql
   BEGIN;
   INSERT INTO tasks (parent_task_id, ...) VALUES (?);
   UPDATE recurrence_patterns SET next_occurrence = ? WHERE id = ?;
   COMMIT;
   ```

3. **Task Completion (Cancel Reminders)**
   ```sql
   BEGIN;
   UPDATE tasks SET status = 'completed', completed_at = NOW() WHERE id = ?;
   UPDATE reminders SET status = 'cancelled' WHERE task_id = ? AND status = 'pending';
   COMMIT;
   ```

### Referential Integrity

- All foreign keys enforce ON DELETE CASCADE or SET NULL
- UUIDs prevent ID collision across shards (future-proofing)
- Unique constraints prevent duplicate emails, session IDs
- Check constraints enforce enum values, positive intervals

---

## SQLModel Implementation Notes

```python
# Example Task model structure
class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=500, min_length=1)
    description: Optional[str] = Field(default=None, max_length=5000)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    tags: List[str] = Field(default_factory=list, sa_column=Column(ARRAY(String(50))))
    due_date: Optional[datetime] = Field(default=None, index=True)
    recurrence_pattern_id: Optional[UUID] = Field(default=None, foreign_key="recurrence_patterns.id")
    parent_task_id: Optional[UUID] = Field(default=None, foreign_key="tasks.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    reminders: List["Reminder"] = Relationship(back_populates="task", cascade_delete=True)
    recurrence: Optional["RecurrencePattern"] = Relationship(back_populates="parent_task")
    instances: List["Task"] = Relationship(back_populates="parent_task")
```

This data model provides the foundation for all 5 implementation phases while maintaining extensibility and performance.
