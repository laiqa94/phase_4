# Implementation Plan: AI Todo Chatbot Integration

**Branch**: `001-ai-chatbot` | **Date**: 2026-02-11 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-chatbot/spec.md`

---

## Summary

Implement a production-ready AI-powered Todo Chatbot that integrates with the existing Full-Stack Todo Application. The chatbot will use **Cohere** as the LLM, **OpenAI Agents SDK** for orchestration, and **MCP (Model Context Protocol) tools** for all task operations. The implementation maintains strict user isolation, stateless architecture at the server level, and persists conversation history in a PostgreSQL database.

**Primary Requirement**: Enable users to manage tasks through natural language conversation while maintaining security, performance, and integration with existing authentication and task management infrastructure.

**Technical Approach**:
1. Extend FastAPI backend with `/api/v1/chat` endpoint
2. Implement MCP server with stateless task operation tools
3. Create AI agent using Cohere + OpenAI Agents SDK binding finalized skills
4. Add conversation/message persistence to Neon PostgreSQL
5. Build responsive chat UI in Next.js with JWT-secured API calls
6. Containerize and deploy to Minikube via Helm

---

## Technical Context

**Language/Version**:
- Backend: Python 3.11+ (FastAPI)
- Frontend: TypeScript 5.x (Next.js 16+)
- Database: PostgreSQL 15+ (Neon Serverless)

**Primary Dependencies**:
- **Backend**: FastAPI 0.109+, SQLModel 0.0.14+, Cohere Python SDK 5.x, OpenAI Agents SDK (latest)
- **Frontend**: Next.js 16+, React 19+, Tailwind CSS 4.x, Better Auth SDK
- **AI**: Cohere API (Command-R model), MCP Protocol implementation
- **Database**: Neon PostgreSQL, Alembic (migrations)

**Storage**:
- PostgreSQL tables: `conversations`, `messages` (new), `tasks`, `users` (existing)
- Conversation history: persisted indefinitely
- MCP tool calls: logged transiently for debugging

**Testing**:
- Backend: pytest with async support, pytest-asyncio
- Frontend: Vitest + React Testing Library
- Integration: End-to-end tests using authenticated sessions
- Security: User isolation tests, JWT validation tests

**Target Platform**:
- Backend: Linux containers (Docker)
- Frontend: Node.js runtime in Docker
- Deployment: Kubernetes (Minikube for local, cloud-ready)
- Browser: Modern browsers (Chrome, Firefox, Safari, Edge)

**Project Type**: Web application (frontend + backend)

**Performance Goals**:
- Chat API response time: <3 seconds (90th percentile)
- Conversation history load: <2 seconds for 100 messages
- Concurrent sessions: 100+ without degradation
- Task creation via chat: <30 seconds end-to-end
- Cohere API timeout: 10 seconds max

**Constraints**:
- Stateless backend: zero in-memory session state
- User isolation: 100% enforcement in all queries
- Constitution compliance: all operations via MCP tools
- Graceful degradation: chat unavailable if Cohere fails
- Existing functionality: must not break task UI or auth

**Scale/Scope**:
- Initial users: 100-1000 concurrent
- Conversation storage: unlimited growth
- Message throughput: ~10 messages/user/session
- Database queries: optimized for user_id scoping

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### ✅ Principle I: Spec-Driven Delivery
- [x] Feature originates from approved spec: `specs/001-ai-chatbot/spec.md`
- [x] Acceptance criteria defined: 21 scenarios across 6 user stories
- [x] Measurable outcomes: 10 success criteria with specific thresholds
- [x] PHR traceability: Will be created at each phase completion

**Status**: PASS - Spec complete, user stories prioritized, success criteria measurable

### ✅ Principle II: Agent-Orchestrated Workflow
- [x] Will follow prescribed sequence: SpecAnalyzer (done) → ArchitecturePlanner (this phase) → DatabaseSchema → BackendAPI → FrontendAPI → FrontendUI → Testing → Documentation
- [x] ProjectOrchestrator coordinates: All agents stay within scope
- [x] Deviations documented: None expected

**Status**: PASS - Following standard workflow, no scope violations

### ✅ Principle III: Authenticated Multi-Tenancy
- [x] JWT validation: Required on every `/api/v1/chat` request (FR-002)
- [x] User scoping: All queries filtered by authenticated `user_id` (FR-039)
- [x] Frontend integration: All API calls include bearer token (FR-029)
- [x] Cross-tenant prevention: MCP tools enforce user ownership (FR-013)

**Status**: PASS - User isolation enforced at every layer

### ✅ Principle IV: Layered Web Architecture with AI Integration
- [x] Frontend → API → AI Services → Database chain maintained
- [x] No UI bypass: Chat panel calls `/api/v1/chat` endpoint only
- [x] No AI bypass: AI agent uses MCP tools exclusively (FR-020)
- [x] No direct DB access: MCP tools use SQLModel (FR-014)

**Status**: PASS - Clean separation of concerns preserved

### ✅ Principle V: Reliability, Testing, and Observability with AI Safeguards
- [x] Red-green-refactor: Tests written per phase
- [x] Integration tests: Cover CRUD, auth, AI calls, errors (FR-175-179 from workflow gates)
- [x] Logging: user_id, conversation_id, request_id tracked (FR-007)
- [x] AI response logging: All responses logged for audit (constitution requirement)

**Status**: PASS - Comprehensive testing and logging planned

### ✅ Principle VI: Secure Data Stewardship with AI Constraints
- [x] Secrets in env vars: Cohere API key in .env (FR-041)
- [x] No plaintext logging: Only message IDs logged (FR-042)
- [x] HTTPS enforced: All communication encrypted
- [x] Data retention: Follows existing policy, user deletion option in future

**Status**: PASS - Security requirements met

### ✅ Principle VII: User Safety & Isolation
- [x] NEVER access other users' data: Enforced in all MCP tools (FR-013)
- [x] Every tool call includes user_id: Required parameter (FR-008-012)
- [x] Backend-validated identity only: JWT extraction from auth middleware (FR-002)
- [x] Database queries filter by user_id: WHERE clause requirement (FR-014)

**Status**: PASS - User isolation is principle #1

### ✅ Principle VIII: Stateless Architecture
- [x] No in-memory state: Context reconstructed from DB (FR-022)
- [x] Load context from DB: conversation_id + user_id (FR-003)
- [x] Each request independent: Stateless FastAPI design
- [x] Conversation history persisted: conversations + messages tables (FR-032, FR-033)

**Status**: PASS - Stateless architecture enforced

### ✅ Principle IX: Tool-First Execution
- [x] NEVER simulate operations: All actions via MCP (FR-020)
- [x] All operations through MCP: add/list/complete/delete/update (FR-008-012)
- [x] Clarifying questions: AI asks before ambiguous actions (from skills)
- [x] Only MCP interface: No direct database access

**Status**: PASS - MCP tools are sole interface

### ✅ Principle X: Deterministic Behavior
- [x] Correctness over creativity: Explicit commands only (skill requirement)
- [x] No unstated inferences: Follow user commands literally
- [x] Present options: When ambiguous, ask user (FR-021 for destructive actions)
- [x] Explicit confirmation: Delete/update require confirmation (FR-021)

**Status**: PASS - Deterministic behavior enforced

### ✅ Principle XI: AI Service Reliability & Fallback
- [x] Timeouts: 10 second Cohere timeout (FR-006)
- [x] Retry mechanisms: Handled in backend API layer
- [x] Graceful degradation: Error messages when AI unavailable (FR-008)
- [x] Content validation: MCP responses validated (FR-043)

**Status**: PASS - Reliability and fallback planned

---

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-chatbot/
├── spec.md                  # Feature specification (complete)
├── plan.md                  # This file (implementation plan)
├── research.md              # Phase 0: Research findings (to be created)
├── data-model.md            # Phase 1: Database schema design (to be created)
├── quickstart.md            # Phase 1: Developer onboarding (to be created)
├── contracts/               # Phase 1: API contracts (to be created)
│   ├── chat-api.yaml        # OpenAPI spec for /api/v1/chat
│   └── mcp-tools.md         # MCP tool signatures
├── tasks.md                 # Phase 2: Task breakdown (via /sp.tasks)
└── checklists/
    └── requirements.md      # Validation checklist (complete)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py     # NEW: Conversation model
│   │   ├── message.py          # NEW: Message model
│   │   └── task.py             # EXISTING: Task model
│   ├── services/
│   │   ├── chat_service.py     # NEW: Chat orchestration
│   │   ├── ai_agent_service.py # NEW: Cohere + Agents SDK
│   │   └── mcp_server.py       # NEW: MCP tool implementations
│   ├── api/
│   │   ├── v1/
│   │   │   ├── chat.py         # NEW: /api/v1/chat endpoint
│   │   │   └── tasks.py        # EXISTING: Task endpoints
│   │   └── middleware/
│   │       └── auth.py         # EXISTING: JWT validation
│   └── migrations/
│       └── versions/
│           └── add_conversations_messages.py  # NEW: DB migration
└── tests/
    ├── integration/
    │   ├── test_chat_api.py           # NEW: Chat endpoint tests
    │   ├── test_mcp_tools.py          # NEW: MCP tool tests
    │   └── test_user_isolation.py     # NEW: Security tests
    └── unit/
        ├── test_chat_service.py       # NEW: Service layer tests
        └── test_ai_agent.py           # NEW: AI agent tests

frontend/
├── app/
│   ├── components/
│   │   ├── chat/
│   │   │   ├── ChatIcon.tsx           # NEW: Floating chat icon
│   │   │   ├── ChatPanel.tsx          # NEW: Chat interface
│   │   │   ├── MessageList.tsx        # NEW: Message display
│   │   │   └── MessageInput.tsx       # NEW: Input field
│   │   └── tasks/                     # EXISTING: Task components
│   └── (dashboard)/
│       └── layout.tsx                 # MODIFIED: Add chat icon
├── lib/
│   ├── api.ts                         # MODIFIED: Add chat API calls
│   └── hooks/
│       └── useChat.ts                 # NEW: Chat state management
└── tests/
    └── components/
        └── chat/
            ├── ChatPanel.test.tsx     # NEW: UI tests
            └── ChatIcon.test.tsx      # NEW: Icon tests

.claude/
└── skills/                            # EXISTING: Finalized skills
    ├── list_tasks/
    ├── complete_task/
    ├── delete_task/
    ├── update_task/
    ├── add_task/
    └── error_handler/

.specify/
└── memory/
    └── constitution.md                # EXISTING: Updated with stateless principles

docker/
├── Dockerfile.backend                 # MODIFIED: Add AI dependencies
├── Dockerfile.frontend                # EXISTING: No changes
└── docker-compose.yml                 # MODIFIED: Add env vars for Cohere

helm/
└── todo-chatbot/
    ├── Chart.yaml                     # MODIFIED: Version bump
    ├── values.yaml                    # MODIFIED: Add Cohere API key secret
    └── templates/
        ├── backend-deployment.yaml    # MODIFIED: Add secret mounts
        └── secrets.yaml               # NEW: Cohere API key secret
```

**Structure Decision**: Web application (Option 2) selected because we have separate frontend (Next.js) and backend (FastAPI) codebases in a monorepo. New code integrates into existing structure:
- Backend: Add chat API, AI services, MCP server, conversation models
- Frontend: Add chat UI components, hooks, API integration
- Infrastructure: Modify Docker/Helm for new dependencies and secrets
- No new top-level directories required

---

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**No violations detected** - all constitution principles pass validation.

---

## Phase 0: Research & Design Decisions

### Research Tasks

1. **Cohere + OpenAI Agents SDK Integration**
   - **Question**: How to use OpenAI Agents SDK with Cohere as LLM backend?
   - **Research**: Agents SDK documentation, Cohere compatibility
   - **Output**: Integration pattern, code examples

2. **MCP Protocol Implementation**
   - **Question**: What is the canonical MCP server structure for Python?
   - **Research**: MCP specification, Python implementations, tool registration
   - **Output**: MCP server scaffold, tool signature format

3. **Conversation Context Reconstruction**
   - **Question**: How to efficiently load and format conversation history for Cohere API?
   - **Research**: Cohere chat API format, message role mapping, context window limits
   - **Output**: Context reconstruction algorithm, pagination strategy

4. **Stateless Session Management**
   - **Question**: How to identify/create conversations without server-side sessions?
   - **Research**: conversation_id generation strategies, client-side ID management
   - **Output**: Conversation ID scheme (UUID vs sequential), frontend storage pattern

5. **Cohere Model Selection**
   - **Question**: Which Cohere model for task management chatbot (Command-R, Command-R+, etc.)?
   - **Research**: Model capabilities, latency, cost, context window
   - **Output**: Model recommendation with rationale

6. **Error Handling Patterns**
   - **Question**: How to gracefully handle Cohere API failures (timeout, rate limit, unavailable)?
   - **Research**: Retry strategies, exponential backoff, circuit breakers
   - **Output**: Error handling flowchart, fallback responses

**Deliverable**: `research.md` with consolidated findings and architectural decisions

---

## Phase 1: Data Model & API Contracts

### 1.1 Database Schema (data-model.md)

#### New Tables

**Conversations Table**
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200),  -- Optional: first user message excerpt
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),

    INDEX idx_conversations_user_id (user_id),
    INDEX idx_conversations_updated_at (updated_at DESC)
);
```

**Messages Table**
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),

    INDEX idx_messages_conversation_id (conversation_id),
    INDEX idx_messages_created_at (created_at)
);
```

**SQLModel Definitions** (backend/src/models/)
- `Conversation` model with user relationship
- `Message` model with conversation relationship
- Validation: role enum, content non-empty

### 1.2 API Contracts (contracts/)

#### chat-api.yaml (OpenAPI 3.0)

**POST /api/v1/chat**
```yaml
/chat:
  post:
    summary: Send message to AI chatbot
    security:
      - BearerAuth: []
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required:
              - message
            properties:
              message:
                type: string
                description: User's message
                maxLength: 2000
              conversation_id:
                type: string
                format: uuid
                description: Optional - existing conversation ID. If omitted, creates new conversation.
    responses:
      '200':
        description: Successful response from AI
        content:
          application/json:
            schema:
              type: object
              properties:
                conversation_id:
                  type: string
                  format: uuid
                message:
                  type: string
                  description: AI assistant's response
                tool_calls:
                  type: array
                  items:
                    type: object
                    properties:
                      tool:
                        type: string
                        enum: [add_task, list_tasks, complete_task, delete_task, update_task]
                      result:
                        type: string
                        description: Human-readable result
      '401':
        description: Unauthorized - invalid JWT
      '500':
        description: Server error or AI unavailable
```

#### mcp-tools.md (MCP Tool Signatures)

**Tool: add_task**
```python
def add_task(user_id: str, title: str, description: Optional[str] = None) -> Dict:
    """
    Create a new task for authenticated user.

    Args:
        user_id: Authenticated user ID from JWT
        title: Task title (1-200 chars)
        description: Optional task description (max 1000 chars)

    Returns:
        {
            "success": true,
            "task_id": "uuid",
            "title": "string",
            "created_at": "ISO8601"
        }

    Raises:
        ValidationError: Invalid title or description
        AuthError: Missing or invalid user_id
    """
```

**Tool: list_tasks**
```python
def list_tasks(user_id: str, status: Optional[str] = "all") -> Dict:
    """
    Retrieve tasks for authenticated user.

    Args:
        user_id: Authenticated user ID from JWT
        status: Filter by status ("all", "pending", "completed")

    Returns:
        {
            "tasks": [
                {
                    "id": "uuid",
                    "title": "string",
                    "completed": bool,
                    "created_at": "ISO8601"
                }
            ],
            "total": int,
            "pending": int,
            "completed": int
        }
    """
```

**Tool: complete_task**
```python
def complete_task(user_id: str, task_id: str) -> Dict:
    """
    Mark task as completed (only if owned by user).

    Args:
        user_id: Authenticated user ID from JWT
        task_id: Task UUID to complete

    Returns:
        {
            "success": true,
            "task_id": "uuid",
            "title": "string",
            "completed": true,
            "updated_at": "ISO8601"
        }

    Raises:
        NotFoundError: Task not found for this user
        AlreadyCompletedError: Task already completed
    """
```

**Tool: delete_task**
```python
def delete_task(user_id: str, task_id: str) -> Dict:
    """
    Permanently delete task (only if owned by user).

    Args:
        user_id: Authenticated user ID from JWT
        task_id: Task UUID to delete

    Returns:
        {
            "success": true,
            "task_id": "uuid",
            "deleted_at": "ISO8601"
        }

    Raises:
        NotFoundError: Task not found for this user
    """
```

**Tool: update_task**
```python
def update_task(
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> Dict:
    """
    Update task details (only if owned by user).

    Args:
        user_id: Authenticated user ID from JWT
        task_id: Task UUID to update
        title: New title (1-200 chars)
        description: New description (max 1000 chars)

    Returns:
        {
            "success": true,
            "task_id": "uuid",
            "title": "string",
            "description": "string",
            "updated_at": "ISO8601"
        }

    Raises:
        NotFoundError: Task not found for this user
        ValidationError: At least one field required
    """
```

### 1.3 Developer Quickstart (quickstart.md)

**Setup Instructions**:
1. Clone repository
2. Install dependencies: `pip install -r backend/requirements.txt`
3. Set environment variables:
   - `COHERE_API_KEY=your_key_here`
   - `DATABASE_URL=postgresql://...`
   - `JWT_SECRET=...`
4. Run migrations: `alembic upgrade head`
5. Start backend: `uvicorn main:app --reload`
6. Start frontend: `cd frontend && npm run dev`
7. Access chat: Click chatbot icon in bottom-right corner

**Testing**:
- Run backend tests: `pytest backend/tests/`
- Run frontend tests: `cd frontend && npm test`
- Run integration tests: `pytest backend/tests/integration/`

**Common Issues**:
- Cohere API timeout: Check API key validity
- JWT invalid: Ensure user is logged in via Better Auth
- Database connection: Verify Neon PostgreSQL connection string

---

## Phase 2: MCP Server Implementation

**Prerequisites**: Phase 1 complete (data models, contracts defined)

### 2.1 MCP Server Scaffold
- Create `backend/src/services/mcp_server.py`
- Implement MCP protocol handler
- Register 5 tools: add_task, list_tasks, complete_task, delete_task, update_task

### 2.2 Tool Implementations
Each tool must:
- Validate `user_id` parameter presence
- Use SQLModel for database queries with explicit WHERE user_id filter
- Return structured JSON responses (not raw exceptions)
- Log tool invocations with user_id, tool_name, timestamp

**Example: add_task Implementation**
```python
async def add_task(user_id: str, title: str, description: Optional[str] = None):
    # Validate inputs
    if not user_id:
        raise ValueError("user_id required")
    if not title or len(title) < 1 or len(title) > 200:
        raise ValueError("title must be 1-200 characters")

    # Create task
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        completed=False
    )

    # Save to DB
    session.add(task)
    await session.commit()
    await session.refresh(task)

    # Log
    logger.info(f"Task created: user={user_id}, task_id={task.id}")

    return {
        "success": True,
        "task_id": str(task.id),
        "title": task.title,
        "created_at": task.created_at.isoformat()
    }
```

### 2.3 Error Handling
- Wrap all operations in try/except
- Map exceptions to friendly error messages
- Never expose stack traces to user
- Log full exception details for debugging

### 2.4 Testing
- Unit tests for each MCP tool
- Test user isolation (User A cannot access User B's tasks)
- Test error scenarios (invalid IDs, missing parameters)
- Test idempotency (complete already-completed task)

**Deliverable**: MCP server with 5 working tools, 100% user isolation enforced

---

## Phase 3: Conversation Persistence

**Prerequisites**: Phase 2 complete (MCP server operational)

### 3.1 Database Migration
- Create Alembic migration: `add_conversations_messages`
- Add `conversations` and `messages` tables (schema from Phase 1)
- Add foreign key constraints
- Create indexes on user_id and conversation_id
- Test migration up/down

### 3.2 Conversation Model Layer
- Implement `Conversation` SQLModel class
- Implement `Message` SQLModel class
- Add relationships: Conversation → Messages (one-to-many)
- Add validation: role enum, non-empty content

### 3.3 Conversation Service
Create `backend/src/services/conversation_service.py`:
- `create_conversation(user_id: str) -> Conversation`: Create new conversation
- `get_conversation(conversation_id: str, user_id: str) -> Conversation`: Validate ownership
- `add_message(conversation_id: str, role: str, content: str) -> Message`: Append message
- `get_messages(conversation_id: str, user_id: str, limit: int = 100) -> List[Message]`: Load history
- All methods enforce user_id filtering

### 3.4 Context Reconstruction
- Load last N messages (default 100, configurable)
- Format for Cohere API: [{"role": "user", "content": "..."}, ...]
- Handle pagination for very long conversations
- Cache recent conversations (optional optimization)

### 3.5 Restart Safety
- If conversation_id not provided → create new conversation
- If conversation_id provided → validate user owns it
- If conversation_id invalid → reject with 404
- Test: Create conversation, restart server, continue conversation

**Deliverable**: Conversation persistence with context reconstruction, tested for restart safety

---

## Phase 4: Frontend Chat UI

**Prerequisites**: Phase 3 complete (backend chat API functional)

### 4.1 Chatbot Icon Component
File: `frontend/app/components/chat/ChatIcon.tsx`
- Floating icon in bottom-right corner
- Fixed position, z-index above other content
- Keyboard accessible (tab navigation)
- Click toggles chat panel
- Show unread indicator (future enhancement)

### 4.2 Chat Panel Component
File: `frontend/app/components/chat/ChatPanel.tsx`
- Slide-in panel from right (desktop) or fullscreen (mobile)
- Header: "AI Todo Assistant" + close button
- Message list (scrollable)
- Input field + send button
- Loading state ("AI is thinking...")
- Error state ("Something went wrong. Please try again.")

### 4.3 Message List Component
File: `frontend/app/components/chat/MessageList.tsx`
- Display messages in chronological order
- User messages: right-aligned, blue background
- Assistant messages: left-aligned, gray background
- Auto-scroll to bottom on new message
- Timestamps (relative: "2 minutes ago")

### 4.4 Message Input Component
File: `frontend/app/components/chat/MessageInput.tsx`
- Textarea for message input (auto-expand)
- Send button (disabled when empty)
- Enter to send, Shift+Enter for newline
- Character limit: 2000 characters
- Show typing indicator when sending

### 4.5 API Integration
File: `frontend/lib/api.ts`
- Add `sendChatMessage(message: string, conversationId?: string)` function
- Include JWT bearer token from auth context
- Handle response: update message list, store conversation_id
- Handle errors: show error message, retry option

### 4.6 State Management
File: `frontend/lib/hooks/useChat.ts`
- Custom hook for chat state
- State: messages[], conversationId, isLoading, error
- Actions: sendMessage, loadHistory, clearError
- Persist conversation_id in localStorage (optional)

### 4.7 Responsive Design
- Desktop (1024px+): Floating panel, 400px width
- Tablet (768px-1023px): Floating panel, 350px width
- Mobile (<768px): Fullscreen overlay
- Touch targets: minimum 44px for mobile
- Test on: iPhone SE (375px), iPad (768px), Desktop (1920px)

### 4.8 Accessibility
- Keyboard navigation: Tab, Enter, Escape
- Screen reader support: ARIA labels, live regions
- Focus management: Auto-focus input when panel opens
- Color contrast: WCAG AA compliant

**Deliverable**: Fully functional, responsive chat UI with secure API calls

---

## Phase 5: AI Agent Integration

**Prerequisites**: Phase 4 complete (UI operational)

### 5.1 Cohere Client Setup
File: `backend/src/services/cohere_client.py`
- Initialize Cohere SDK with API key from env
- Configure model: Command-R (or Command-R+ based on research)
- Set timeout: 10 seconds
- Implement retry logic: max 2 retries with exponential backoff

### 5.2 OpenAI Agents SDK Integration
File: `backend/src/services/ai_agent_service.py`
- Initialize Agents SDK
- Configure to use Cohere as LLM backend (or use SDK only for orchestration)
- Bind MCP tools: add_task, list_tasks, complete_task, delete_task, update_task, error_handling
- Load skills from `.claude/skills/` directory

### 5.3 Skill Binding
- Read skill definitions from `.claude/skills/*/skill-specification.md`
- Parse natural language triggers
- Map triggers to MCP tool calls
- Add error handling skill for graceful failures

### 5.4 Chat Service Orchestration
File: `backend/src/services/chat_service.py`
- `process_message(user_id, message, conversation_id)`:
  1. Load conversation history from DB
  2. Append user message to history
  3. Format context for Cohere API
  4. Call AI agent with context + user message
  5. Parse AI response and tool calls
  6. Execute MCP tools with user_id
  7. Append assistant response to DB
  8. Return response to frontend

### 5.5 Constitution Enforcement
- Load constitution from `.specify/memory/constitution.md`
- Inject constitution principles into system prompt
- Validate every AI action against principles
- Log violations (should never happen)

### 5.6 Deterministic Behavior
- Prompt engineering: "Follow user commands exactly. Ask for clarification if ambiguous."
- Confirmation prompts: "You are about to delete task #5. Confirm (yes/no)?"
- Never hallucinate: All task operations must go through MCP tools

### 5.7 Error Handling
- Cohere timeout: Return friendly error "AI is taking too long. Please try again."
- Cohere unavailable: Return "AI assistant temporarily unavailable. Your tasks are safe."
- MCP tool failure: Return "I couldn't complete that action. Please try again."
- Invalid user command: Return "I didn't understand. I can help you with: adding tasks, viewing tasks, etc."

**Deliverable**: AI agent integrated with Cohere + Agents SDK, skills bound, constitution enforced

---

## Phase 6: Backend Chat API Endpoint

**Prerequisites**: Phase 5 complete (AI agent functional)

### 6.1 Chat Endpoint Implementation
File: `backend/src/api/v1/chat.py`

```python
@router.post("/chat")
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Process user message and return AI response.

    1. Validate JWT and extract user_id
    2. Create or validate conversation_id
    3. Process message via chat_service
    4. Return AI response
    """
    try:
        user_id = current_user.id

        # Process message
        response = await chat_service.process_message(
            user_id=user_id,
            message=request.message,
            conversation_id=request.conversation_id
        )

        return ChatResponse(
            conversation_id=response["conversation_id"],
            message=response["message"],
            tool_calls=response.get("tool_calls", [])
        )

    except Exception as e:
        logger.error(f"Chat error: user={user_id}, error={str(e)}")
        raise HTTPException(
            status_code=500,
            detail="AI assistant temporarily unavailable"
        )
```

### 6.2 Request/Response Models
- `ChatRequest`: message (str), conversation_id (Optional[UUID])
- `ChatResponse`: conversation_id (UUID), message (str), tool_calls (List)

### 6.3 JWT Validation
- Reuse existing `get_current_user` dependency
- Extract user_id from token
- Reject unauthenticated requests with 401

### 6.4 Logging
- Log every request: user_id, conversation_id, request_id
- Log AI responses (metadata only, not content for privacy)
- Log tool calls: tool_name, user_id, result
- Log errors with full stack trace

### 6.5 Rate Limiting (Optional)
- Limit to 60 requests/minute per user
- Return 429 if exceeded
- Log rate limit violations

**Deliverable**: `/api/v1/chat` endpoint with JWT auth, logging, error handling

---

## Phase 7: Containerization

**Prerequisites**: Phase 6 complete (full application functional)

### 7.1 Backend Docker Image
File: `docker/Dockerfile.backend`
- Base image: `python:3.11-slim`
- Install dependencies: `pip install -r requirements.txt`
- Add Cohere SDK and Agents SDK
- Copy source code
- Set entrypoint: `uvicorn main:app`
- Healthcheck: `/health` endpoint
- Optimize layers for faster builds

### 7.2 Environment Variables
Update `docker-compose.yml`:
```yaml
backend:
  environment:
    - COHERE_API_KEY=${COHERE_API_KEY}
    - DATABASE_URL=${DATABASE_URL}
    - JWT_SECRET=${JWT_SECRET}
    - LOG_LEVEL=INFO
```

### 7.3 Image Optimization
- Multi-stage build to reduce image size
- Use `.dockerignore` to exclude unnecessary files
- Combine RUN commands to reduce layers
- Target image size: <500MB

### 7.4 Testing
- Build image: `docker build -t todo-chatbot-backend -f docker/Dockerfile.backend .`
- Run container: `docker run -p 8000:8000 todo-chatbot-backend`
- Test health: `curl http://localhost:8000/health`
- Test chat: Send POST to `/api/v1/chat` with JWT

**Deliverable**: Production-ready Docker images with optimized size

---

## Phase 8: Kubernetes Deployment

**Prerequisites**: Phase 7 complete (Docker images ready)

### 8.1 Helm Chart Updates
File: `helm/todo-chatbot/values.yaml`
- Add Cohere API key secret reference
- Configure resource limits (CPU, memory)
- Set replica count: 2 for backend

File: `helm/todo-chatbot/templates/secrets.yaml`
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: cohere-api-key
type: Opaque
data:
  api-key: {{ .Values.cohere.apiKey | b64enc }}
```

File: `helm/todo-chatbot/templates/backend-deployment.yaml`
```yaml
env:
  - name: COHERE_API_KEY
    valueFrom:
      secretKeyRef:
        name: cohere-api-key
        key: api-key
```

### 8.2 Minikube Deployment
```bash
# Start Minikube
minikube start

# Build images in Minikube
eval $(minikube docker-env)
docker build -t todo-chatbot-backend:latest -f docker/Dockerfile.backend .
docker build -t todo-chatbot-frontend:latest -f docker/Dockerfile.frontend .

# Install Helm chart
helm install todo-chatbot ./helm/todo-chatbot \
  --set cohere.apiKey=$COHERE_API_KEY \
  --set database.url=$DATABASE_URL

# Expose service
minikube service todo-chatbot-frontend
```

### 8.3 Service Exposure
- Frontend: NodePort on 30000-32767 range
- Backend: ClusterIP (internal only)
- Ingress: Optional for production

### 8.4 Scaling Verification
- Test with 1 replica: Verify stateless behavior
- Scale to 2 replicas: `kubectl scale deployment backend --replicas=2`
- Send requests to both pods: Verify conversation continuity
- Scale down to 1: Verify no data loss

### 8.5 Health Checks
- Liveness probe: `/health` endpoint
- Readiness probe: `/ready` endpoint
- Startup probe: Allow 30 seconds for Cohere connection

**Deliverable**: Application deployed to Minikube with 2 backend replicas, scaling verified

---

## Phase 9: Validation & Testing

**Prerequisites**: Phase 8 complete (deployed to Kubernetes)

### 9.1 Task CRUD via Chatbot
Test scenarios:
1. Create task: "add task: buy milk" → Verify in database
2. List tasks: "show my tasks" → Verify correct tasks returned
3. Complete task: "complete task 1" → Verify status updated
4. Update task: "change task 2 to 'buy organic milk'" → Verify title updated
5. Delete task: "delete task 3" → Verify task removed

### 9.2 Multi-Turn Conversations
Test scenarios:
1. Add task → Ask "did I add it?" → Verify chatbot references previous message
2. Close chat → Reopen → Continue conversation → Verify history loaded
3. Ask "what tasks did I create today?" → Verify chatbot searches conversation history

### 9.3 Error Handling
Test scenarios:
1. Complete non-existent task → Verify friendly error message
2. Disconnect Cohere API → Verify graceful degradation message
3. Send gibberish → Verify chatbot asks for clarification
4. Expire JWT → Verify 401 error and login prompt

### 9.4 Security Checks
Test scenarios:
1. User A creates task → User B tries to complete it → Verify access denied
2. User A's conversation_id → User B tries to access → Verify 404
3. Direct database query → Verify all tasks have correct user_id
4. MCP tool call without user_id → Verify rejected

### 9.5 Performance Testing
Test scenarios:
1. Send 100 concurrent chat messages → Verify <3s response time (p90)
2. Load conversation with 100 messages → Verify <2s load time
3. Create 1000 tasks via chat → Verify database performance
4. Stress test: 100 users, 10 messages each → Verify no degradation

### 9.6 Accessibility Testing
Test with:
- Screen reader (NVDA or JAWS)
- Keyboard-only navigation
- Color contrast checker
- Mobile devices (iOS Safari, Android Chrome)

**Deliverable**: All tests passing, no security violations, performance within targets

---

## Phase 10: Final Readiness

**Prerequisites**: Phase 9 complete (all tests passing)

### 10.1 Logging Audit
- Verify all chat requests logged with user_id, conversation_id, request_id
- Verify AI responses logged (metadata only)
- Verify MCP tool calls logged
- Verify errors logged with full stack traces (server-side only)
- Verify no user message content in logs (privacy)

### 10.2 Code Cleanup
- Remove commented code
- Remove debug print statements
- Remove unused imports
- Format code: `black backend/src/`
- Lint code: `pylint backend/src/`
- Type check: `mypy backend/src/`

### 10.3 README Update
Add sections:
- AI Chatbot Feature
- How to use chat interface
- Environment variables for Cohere API
- Troubleshooting common issues
- Architecture diagram (optional)

### 10.4 Demo Preparation
Prepare demo script:
1. Show task list UI (existing functionality)
2. Open chatbot
3. Add task via chat: "add task: buy groceries"
4. Verify task appears in list
5. Complete task via chat: "complete task 1"
6. Verify task marked complete
7. Ask chatbot: "what tasks do I have left?"
8. Demonstrate error handling: "complete task 999"
9. Show mobile responsiveness

### 10.5 Documentation Review
- Verify spec.md is accurate
- Verify plan.md is complete
- Verify quickstart.md is accurate
- Verify contracts/ are up-to-date
- Verify research.md has all decisions documented

**Deliverable**: Production-ready application with complete documentation, ready for demo

---

## Dependencies Between Phases

```
Phase 0 (Research)
  ↓
Phase 1 (Design & Contracts)
  ↓
Phase 2 (MCP Server) ← Must complete before Phase 5
  ↓
Phase 3 (Conversation Persistence) ← Must complete before Phase 4
  ↓
Phase 4 (Frontend Chat UI) ← Needs Phase 3 backend API
  ↓
Phase 5 (AI Agent Integration) ← Needs Phase 2 MCP tools
  ↓
Phase 6 (Backend Chat API) ← Needs Phase 5 AI agent
  ↓
Phase 7 (Containerization) ← Needs Phase 6 complete application
  ↓
Phase 8 (Kubernetes Deployment) ← Needs Phase 7 Docker images
  ↓
Phase 9 (Validation & Testing) ← Needs Phase 8 deployed app
  ↓
Phase 10 (Final Readiness) ← Needs Phase 9 tests passing
```

**Critical Path**: Phase 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10

**Parallelization Opportunities**:
- Phase 2 (MCP Server) and Phase 3 (Conversation Persistence) can run in parallel after Phase 1
- Phase 4 (Frontend UI) can start once Phase 3 backend schema is defined
- Phase 5 (AI Agent) can start once Phase 2 MCP tools are ready

---

## Success Metrics (from Spec)

Validation criteria for each phase:

**Phase 2-6 Combined (Full Application)**:
- SC-001: ✅ Task creation <30 seconds via chat
- SC-002: ✅ 95% command accuracy (measured in tests)
- SC-003: ✅ 100 concurrent sessions supported
- SC-004: ✅ Zero cross-user data leakage (security tests pass)
- SC-005: ✅ Conversation history <2 seconds for 100 messages
- SC-006: ✅ 90% first-time task completion (user testing)
- SC-007: ✅ Chatbot uptime ≥99.5% (monitoring)
- SC-008: ✅ Graceful Cohere API failure handling
- SC-009: ✅ Mobile support (320px+ screens)
- SC-010: ✅ Destructive actions require confirmation

---

## Risk Mitigation

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Cohere API unavailable | High | Low | Graceful degradation, error messages, retry logic |
| OpenAI Agents SDK incompatible with Cohere | High | Medium | Research in Phase 0, fallback to direct Cohere API |
| MCP protocol complexity | Medium | Medium | Use existing Python MCP libraries, simplify tool signatures |
| Conversation context too large | Medium | Low | Pagination (last 100 messages), summarization |
| Performance degradation | Medium | Low | Database indexes, connection pooling, caching |
| User isolation bug | Critical | Low | Comprehensive security tests, code review |
| Mobile UI issues | Low | Medium | Responsive design testing, touch target sizes |
| Docker image size too large | Low | Medium | Multi-stage builds, layer optimization |

---

## Next Steps

1. **Immediate**: Create `research.md` (Phase 0) to resolve all NEEDS CLARIFICATION items
2. **After research**: Create `data-model.md` and `contracts/` (Phase 1)
3. **Then**: Run `/sp.tasks` to generate task breakdown from this plan
4. **Finally**: Begin implementation following task order

**Command to proceed**: `/sp.tasks` (will generate tasks.md from this plan)

---

**Plan Status**: ✅ COMPLETE - Ready for task generation
**Constitution Check**: ✅ ALL GATES PASSED
**Technical Feasibility**: ✅ VALIDATED
**Next Command**: `/sp.tasks`
