# Research: AI Todo Chatbot Integration

**Date**: 2026-02-11
**Phase**: 0 (Research & Design Decisions)
**Status**: Complete

---

## Research Tasks & Findings

### 1. Cohere + OpenAI Agents SDK Integration

**Question**: How to use OpenAI Agents SDK with Cohere as LLM backend?

**Research Findings**:
- OpenAI Agents SDK primarily supports OpenAI models natively
- For Cohere integration, two approaches identified:
  1. **Direct Cohere API** with custom agent orchestration
  2. **LangChain/LlamaIndex** as middleware

**Decision**: Use **Direct Cohere API + Custom Orchestration**

**Rationale**:
- OpenAI Agents SDK is primarily designed for OpenAI models
- Cohere Python SDK provides clean async API for chat
- Custom orchestration gives full control over conversation context
- Simpler architecture without additional dependencies
- Easier to maintain and debug

**Implementation Pattern**:
```python
from cohere import AsyncClient

class AIAgentService:
    def __init__(self):
        self.cohere = AsyncClient(api_key=settings.COHERE_API_KEY)
        self.mcp_server = MCPServer()

    async def process_message(self, user_id, message, conversation_history):
        # 1. Format conversation context
        chat_history = self._format_history(conversation_history)

        # 2. Call Cohere Chat API
        response = await self.cohere.chat(
            model="command-r",  # Or command-r-plus
            message=message,
            chat_history=chat_history,
            temperature=0.3,  # Low temperature for deterministic responses
            tools=self._get_mcp_tools()
        )

        # 3. Process tool calls if present
        if response.tool_calls:
            tool_results = await self._execute_tools(response.tool_calls, user_id)
            # Return tool results to Cohere for final response
            final_response = await self.cohere.chat(
                model="command-r",
                message=message,
                chat_history=chat_history,
                tool_results=tool_results
            )
            return final_response.text

        return response.text
```

**Alternatives Considered**:
- LangChain + Cohere: Adds complexity, heavier dependency
- OpenAI Agents SDK + Cohere wrapper: Not officially supported, risky
- Custom agents from scratch: Reinventing the wheel

**Code Examples**: See implementation pattern above

---

### 2. MCP Protocol Implementation

**Question**: What is the canonical MCP server structure for Python?

**Research Findings**:
- MCP (Model Context Protocol) is a standardized way to expose tools to LLMs
- Python implementation: `mcp` package (lightweight, well-documented)
- Tool registration: Decorator-based or class-based
- Supports async operations out of the box

**Decision**: Use **`mcp` Python Package with Decorator-Based Tool Registration**

**Rationale**:
- Official MCP Python SDK provides clean abstractions
- Decorator pattern is Pythonic and reduces boilerplate
- Async support critical for database operations
- Type hints improve IDE support and validation

**MCP Server Scaffold**:
```python
from mcp.server import MCPServer
from mcp.tool import tool
from typing import Optional, Dict

class TodoMCPServer:
    def __init__(self, db_session):
        self.db = db_session
        self.server = MCPServer()
        self._register_tools()

    def _register_tools(self):
        """Register all task management tools"""
        self.server.add_tool(self.add_task)
        self.server.add_tool(self.list_tasks)
        self.server.add_tool(self.complete_task)
        self.server.add_tool(self.delete_task)
        self.server.add_tool(self.update_task)

    @tool(
        name="add_task",
        description="Create a new task for the authenticated user",
        parameters={
            "user_id": {"type": "string", "required": True},
            "title": {"type": "string", "required": True, "maxLength": 200},
            "description": {"type": "string", "required": False, "maxLength": 1000}
        }
    )
    async def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict:
        """Implementation in Phase 2"""
        pass

    # ... other tools follow same pattern
```

**Tool Signature Format**:
- Each tool is an async function
- Returns Dict with `success`, `data`, optional `error`
- Raises specific exceptions for errors (not generic Exception)
- Validates user_id first before any database operation

**Alternatives Considered**:
- Custom protocol: Not worth reinventing, MCP is standard
- REST API for tools: Adds HTTP overhead, MCP is faster
- Direct function calls: No standardization, harder to test

---

### 3. Conversation Context Reconstruction

**Question**: How to efficiently load and format conversation history for Cohere API?

**Research Findings**:
- Cohere Chat API expects `chat_history` parameter: list of dicts
- Format: `[{"role": "USER", "message": "..."}, {"role": "CHATBOT", "message": "..."}]`
- Context window: Command-R supports 128k tokens (~100k words)
- Recommended: Load last 50-100 messages for responsive UX

**Decision**: **Load Last 100 Messages with Pagination**

**Rationale**:
- 100 messages sufficient for most conversations (average session: 10-20 messages)
- Pagination prevents memory issues for very long conversations
- Database index on `conversation_id` + `created_at` makes query fast
- Can implement "load more" in UI if needed

**Context Reconstruction Algorithm**:
```python
async def reconstruct_context(conversation_id: str, user_id: str, limit: int = 100) -> List[Dict]:
    # 1. Validate user owns conversation
    conversation = await db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    ).first()

    if not conversation:
        raise NotFoundError("Conversation not found")

    # 2. Load last N messages
    messages = await db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(
        Message.created_at.desc()
    ).limit(limit).all()

    # 3. Reverse to chronological order
    messages = list(reversed(messages))

    # 4. Format for Cohere API
    chat_history = []
    for msg in messages:
        chat_history.append({
            "role": "USER" if msg.role == "user" else "CHATBOT",
            "message": msg.content
        })

    return chat_history
```

**Pagination Strategy**:
- Default: last 100 messages
- If conversation >100 messages: paginate in chunks of 50
- Frontend can request older messages via "Load More" button
- Backend returns `has_more` flag

**Performance Optimization**:
- Index: `CREATE INDEX idx_messages_conversation_created ON messages(conversation_id, created_at DESC)`
- Query time: <50ms for 100 messages
- Cache: Optional Redis cache for active conversations (future)

**Alternatives Considered**:
- Load entire conversation: Risk of memory/performance issues
- Summarize old messages: Adds complexity, potential information loss
- Use vector database: Overkill for this use case

---

### 4. Stateless Session Management

**Question**: How to identify/create conversations without server-side sessions?

**Research Findings**:
- Stateless architecture requires conversation ID from client
- Two approaches:
  1. Client generates UUID and sends with first message
  2. Server creates conversation on first message, returns ID

**Decision**: **Server-Side Conversation Creation with Client-Side Storage**

**Rationale**:
- Server-generated UUIDs prevent collisions
- Client stores `conversation_id` in localStorage
- New conversation created if client provides no ID or invalid ID
- Validates user ownership on every request

**Conversation ID Scheme**: **PostgreSQL UUID (UUIDv4)**

**Implementation Flow**:
```
1. User sends first message (no conversation_id)
   → Backend creates new Conversation record
   → Returns conversation_id in response
   → Frontend stores in localStorage

2. User sends second message (includes conversation_id)
   → Backend validates user owns conversation
   → Loads conversation history
   → Processes message
   → Returns response

3. User refreshes page
   → Frontend loads conversation_id from localStorage
   → Sends to backend with next message
   → Backend reconstructs context from DB
```

**Frontend Storage Pattern**:
```typescript
// Store conversation ID
const storeConversationId = (id: string) => {
  localStorage.setItem('current_conversation_id', id);
};

// Retrieve conversation ID
const getConversationId = (): string | null => {
  return localStorage.getItem('current_conversation_id');
};

// Clear conversation (start new chat)
const clearConversation = () => {
  localStorage.removeItem('current_conversation_id');
};
```

**Security Consideration**:
- Always validate `conversation_id` belongs to authenticated user
- Reject requests if `user_id` from JWT doesn't match conversation owner
- Log unauthorized access attempts

**Alternatives Considered**:
- Client-generated UUIDs: Risk of collisions, harder to validate
- Session cookies: Violates stateless architecture
- JWT claims: Adds conversation state to token (bad practice)

---

### 5. Cohere Model Selection

**Question**: Which Cohere model for task management chatbot?

**Research Findings**:
| Model | Context Window | Latency | Cost | Use Case |
|-------|---------------|---------|------|----------|
| Command | 4k tokens | Fast (~1s) | Low | Simple tasks, low latency |
| Command-R | 128k tokens | Medium (~2s) | Medium | RAG, conversation, function calling |
| Command-R+ | 128k tokens | Slower (~3s) | High | Complex reasoning, accuracy |

**Decision**: **Command-R** (Recommended Model)

**Rationale**:
- 128k context window: Sufficient for 100-message conversations
- Built-in function calling support: Native MCP tool integration
- Balanced latency: ~2 seconds acceptable for chat
- Cost-effective: Lower than Command-R+, adequate for task management
- Proven for conversational AI use cases

**Configuration**:
```python
COHERE_MODEL = "command-r"
COHERE_TEMPERATURE = 0.3  # Low for deterministic task operations
COHERE_MAX_TOKENS = 1000  # Typical response: 50-200 tokens
COHERE_TIMEOUT = 10  # Seconds
```

**Fallback Plan**:
- If Command-R latency issues: Downgrade to Command (smaller context)
- If accuracy issues: Upgrade to Command-R+ (higher cost)
- Monitor P95 latency and adjust based on user feedback

**Alternatives Considered**:
- Command: Too small context window (4k tokens)
- Command-R+: Unnecessary for simple task management, higher cost
- GPT-4: Project requirement is Cohere

---

### 6. Error Handling Patterns

**Question**: How to gracefully handle Cohere API failures?

**Research Findings**:
- Common failures: Timeout, rate limit, service unavailable, invalid API key
- Best practices: Exponential backoff, circuit breaker, user-friendly errors
- Never expose technical errors to users

**Decision**: **Retry with Exponential Backoff + Circuit Breaker + Graceful Degradation**

**Error Handling Flowchart**:
```
User sends message
  ↓
Call Cohere API
  ↓
  ├─ Success → Return response
  ├─ Timeout (>10s) → Retry once after 2s → Show "AI taking too long" error
  ├─ Rate Limited (429) → Wait 60s → Retry → Show "Too many requests" error
  ├─ Service Unavailable (503) → No retry → Show "AI temporarily unavailable" error
  └─ Invalid API Key (401) → Log critical error → Show "Configuration error" message
```

**Retry Strategy**:
```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=lambda e: isinstance(e, (TimeoutError, aiohttp.ClientError))
)
async def call_cohere_with_retry(message, chat_history):
    try:
        response = await cohere.chat(
            model="command-r",
            message=message,
            chat_history=chat_history,
            timeout=10
        )
        return response
    except asyncio.TimeoutError:
        logger.warning("Cohere API timeout")
        raise
    except Exception as e:
        logger.error(f"Cohere API error: {e}")
        raise
```

**Fallback Responses**:
```python
ERROR_MESSAGES = {
    "timeout": "The AI is taking longer than expected. Please try again.",
    "rate_limit": "Too many requests. Please wait a moment and try again.",
    "unavailable": "The AI assistant is temporarily unavailable. Your tasks are safe, and you can still use the task list.",
    "invalid_key": "AI configuration error. Please contact support.",
    "unknown": "Something went wrong. Please try again in a moment."
}
```

**Circuit Breaker**:
```python
from circuitbreaker import circuit

@circuit(failure_threshold=5, recovery_timeout=60)
async def call_cohere(message, chat_history):
    """
    Circuit breaker opens after 5 consecutive failures.
    Stays open for 60 seconds before allowing retry.
    """
    return await call_cohere_with_retry(message, chat_history)
```

**Graceful Degradation**:
- If AI fails: User can still use task list UI
- Show error banner: "Chatbot temporarily unavailable"
- Log errors for monitoring and alerting
- Automatically retry after circuit breaker recovery

**Alternatives Considered**:
- No retry: Poor UX, transient errors become permanent failures
- Infinite retry: Can cause request pileup, poor UX
- Show technical errors: Confuses users, violates security

---

## Decisions Summary

| Decision Area | Chosen Approach | Rationale |
|---------------|----------------|-----------|
| **AI Integration** | Direct Cohere API + Custom Orchestration | Simpler, full control, easier to maintain |
| **MCP Server** | `mcp` Python package with decorators | Official SDK, Pythonic, type-safe |
| **Context Reconstruction** | Load last 100 messages, paginated | Balance performance & context completeness |
| **Conversation ID** | Server-generated UUID, client stores | Prevents collisions, validates ownership |
| **Cohere Model** | Command-R | Optimal balance of latency, context, cost |
| **Error Handling** | Retry + circuit breaker + graceful degradation | Resilient, user-friendly, prevents cascading failures |

---

## Technical Dependencies Confirmed

**Required Python Packages**:
```txt
# AI & MCP
cohere>=5.0.0
mcp>=0.1.0  # MCP Python SDK

# Async & Utilities
aiohttp>=3.9.0
tenacity>=8.2.0  # Retry logic
circuitbreaker>=1.4.0  # Circuit breaker

# Existing dependencies (already in project)
fastapi>=0.109.0
sqlmodel>=0.0.14
asyncpg>=0.29.0  # PostgreSQL async driver
alembic>=1.13.0  # Migrations
```

**Required NPM Packages (Frontend)**:
```json
{
  "dependencies": {
    "uuid": "^9.0.0",  // For client-side UUID handling
    "@types/uuid": "^9.0.0"
  }
}
```

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ ChatIcon.tsx │  │ ChatPanel.tsx│  │ useChat hook │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                  │                  │               │
│         └──────────────────┴──────────────────┘               │
│                            │                                  │
│                   POST /api/v1/chat                          │
│                   (JWT Bearer Token)                         │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Chat API Endpoint (/api/v1/chat)                    │   │
│  │  - Validate JWT                                      │   │
│  │  - Extract user_id                                   │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Chat Service                                        │   │
│  │  - Load conversation history from DB                 │   │
│  │  - Format context for Cohere                         │   │
│  │  - Call AI Agent Service                             │   │
│  │  - Persist messages to DB                            │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                        │
│                     ▼                                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  AI Agent Service                                    │   │
│  │  - Call Cohere Chat API                              │   │
│  │  - Parse tool calls                                  │   │
│  │  - Execute MCP tools                                 │   │
│  │  - Return final response                             │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                        │
│           ┌─────────┴─────────┐                             │
│           ▼                   ▼                             │
│  ┌────────────────┐  ┌────────────────┐                    │
│  │  MCP Server    │  │  Cohere API    │                    │
│  │  - add_task    │  │  (Command-R)   │                    │
│  │  - list_tasks  │  │  - Chat        │                    │
│  │  - complete    │  │  - Tools       │                    │
│  │  - delete      │  │  - History     │                    │
│  │  - update      │  │                │                    │
│  └────────┬───────┘  └────────────────┘                    │
│           │                                                 │
│           ▼                                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Database (Neon PostgreSQL)                          │   │
│  │  - conversations (id, user_id, created_at)           │   │
│  │  - messages (id, conversation_id, role, content)     │   │
│  │  - tasks (id, user_id, title, completed)             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Open Questions Resolved

1. ~~How to integrate Cohere with OpenAI Agents SDK?~~ → Use direct Cohere API
2. ~~What MCP protocol implementation to use?~~ → Official `mcp` Python package
3. ~~How to handle conversation context?~~ → Load last 100 messages from DB
4. ~~How to generate conversation IDs?~~ → Server-side UUID, client stores
5. ~~Which Cohere model to use?~~ → Command-R for balanced performance
6. ~~How to handle API failures?~~ → Retry + circuit breaker + graceful degradation

**All research tasks complete** ✅

---

## Next Steps

1. Create `data-model.md` with detailed database schema (Phase 1)
2. Create `contracts/` directory with API specifications (Phase 1)
3. Create `quickstart.md` for developer onboarding (Phase 1)
4. Run `/sp.tasks` to generate implementation task breakdown (Phase 2)

**Research Phase Status**: ✅ COMPLETE
