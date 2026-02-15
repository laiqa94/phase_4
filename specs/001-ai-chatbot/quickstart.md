# Developer Quickstart: AI Todo Chatbot

**Last Updated**: 2026-02-11
**Branch**: `001-ai-chatbot`
**Estimated Setup Time**: 15-20 minutes

---

## Prerequisites

Before you begin, ensure you have:

- [x] **Python 3.11+** installed (`python --version`)
- [x] **Node.js 18+** installed (`node --version`)
- [x] **PostgreSQL** client tools (`psql --version`)
- [x] **Docker** (for containerization - optional for local dev)
- [x] **Git** configured with SSH keys
- [x] **Cohere API Key** (sign up at https://cohere.com)
- [x] Access to **Neon PostgreSQL** database

---

## Quick Start (5 Minutes)

### 1. Clone Repository
```bash
git clone <repository-url>
cd phase_4

# Checkout AI chatbot feature branch
git checkout 001-ai-chatbot
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your keys
nano .env
```

**Required Environment Variables**:
```bash
# .env file
DATABASE_URL=postgresql://user:pass@ep-xyz.neon.tech/todo_db?sslmode=require
JWT_SECRET=your-jwt-secret-here
COHERE_API_KEY=your-cohere-api-key-here
BETTER_AUTH_SECRET=your-better-auth-secret
```

### 3. Database Migration
```bash
# Apply migrations to create conversations & messages tables
alembic upgrade head

# Verify tables exist
psql $DATABASE_URL -c "\dt"
# Should show: users, tasks, conversations, messages
```

### 4. Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Create .env.local file
cp .env.example .env.local

# Edit .env.local
nano .env.local
```

**Required Environment Variables (Frontend)**:
```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
BETTER_AUTH_URL=http://localhost:3000
BETTER_AUTH_SECRET=your-better-auth-secret
```

### 5. Start Development Servers
```bash
# Terminal 1: Backend
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 6. Verify Setup
```bash
# Test backend health
curl http://localhost:8000/health
# Expected: {"status": "healthy"}

# Test frontend
curl http://localhost:3000
# Expected: HTML response

# Open browser
open http://localhost:3000
# Should see login page
```

---

## Testing the Chatbot

### 1. Create Test User
```bash
# Register via frontend UI
# Or use API directly:
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Test1234!"}'
```

### 2. Login and Get JWT
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Test1234!"}'

# Copy the JWT token from response
```

### 3. Test Chat Endpoint
```bash
# Send first message (creates new conversation)
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{"message": "add task: buy milk"}'

# Expected response:
# {
#   "conversation_id": "123e4567-...",
#   "message": "✅ I've added 'buy milk' to your task list!",
#   "tool_calls": [{"tool": "add_task", "result": "success"}]
# }
```

### 4. Test Chat UI
1. Login via frontend UI
2. Click chatbot icon (bottom-right corner)
3. Type: "add task: buy groceries"
4. Verify task appears in task list
5. Type: "show my tasks"
6. Verify chatbot displays task list

---

## Project Structure

```
phase_4/
├── backend/
│   ├── src/
│   │   ├── models/
│   │   │   ├── conversation.py    # NEW: Conversation model
│   │   │   ├── message.py         # NEW: Message model
│   │   │   └── task.py            # EXISTING
│   │   ├── services/
│   │   │   ├── chat_service.py    # NEW: Chat orchestration
│   │   │   ├── ai_agent_service.py # NEW: Cohere integration
│   │   │   └── mcp_server.py      # NEW: MCP tools
│   │   └── api/
│   │       └── v1/
│   │           └── chat.py        # NEW: Chat endpoint
│   ├── tests/
│   │   ├── integration/
│   │   │   └── test_chat_api.py   # NEW
│   │   └── unit/
│   │       └── test_mcp_tools.py  # NEW
│   └── requirements.txt            # UPDATED
├── frontend/
│   ├── app/
│   │   └── components/
│   │       └── chat/              # NEW: Chat UI components
│   ├── lib/
│   │   ├── api.ts                 # MODIFIED: Add chat API
│   │   └── hooks/
│   │       └── useChat.ts         # NEW
│   └── package.json               # UPDATED
└── specs/
    └── 001-ai-chatbot/
        ├── spec.md                # Feature specification
        ├── plan.md                # Implementation plan
        ├── research.md            # Design decisions
        ├── data-model.md          # Database schema
        ├── quickstart.md          # This file
        └── contracts/
            ├── chat-api.yaml      # OpenAPI spec
            └── mcp-tools.md       # MCP tool signatures
```

---

## Development Workflow

### 1. Feature Branch Workflow
```bash
# Always work on feature branch
git checkout 001-ai-chatbot

# Pull latest changes
git pull origin 001-ai-chatbot

# Create sub-branch for specific task (optional)
git checkout -b 001-ai-chatbot-phase-2-mcp-server

# Make changes, commit, push
git add .
git commit -m "Implement MCP server with 5 tools"
git push origin 001-ai-chatbot-phase-2-mcp-server

# Create PR when ready
```

### 2. Running Tests
```bash
# Backend unit tests
cd backend
pytest tests/unit/ -v

# Backend integration tests
pytest tests/integration/ -v

# Frontend tests
cd frontend
npm test

# E2E tests (when implemented)
npm run test:e2e
```

### 3. Code Quality Checks
```bash
# Python formatting
cd backend
black src/ tests/

# Python linting
pylint src/ tests/

# Type checking
mypy src/

# Frontend formatting
cd frontend
npm run format

# Frontend linting
npm run lint
```

---

## Common Issues & Solutions

### Issue: "Cohere API timeout"
**Solution**:
- Check API key is valid: `echo $COHERE_API_KEY`
- Test API directly:
  ```bash
  curl -X POST https://api.cohere.ai/v1/chat \
    -H "Authorization: Bearer $COHERE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"model": "command-r", "message": "hello"}'
  ```
- Increase timeout in `backend/src/services/ai_agent_service.py`

### Issue: "Database connection failed"
**Solution**:
- Verify DATABASE_URL: `echo $DATABASE_URL`
- Test connection:
  ```bash
  psql $DATABASE_URL -c "SELECT 1"
  ```
- Check Neon dashboard for connection limits
- Ensure IP is whitelisted in Neon settings

### Issue: "JWT token invalid"
**Solution**:
- Check JWT_SECRET matches between frontend and backend
- Verify token hasn't expired
- Clear browser localStorage and login again
- Check backend logs for validation errors

### Issue: "Chatbot icon not appearing"
**Solution**:
- Verify user is logged in (check auth context)
- Check browser console for errors
- Verify route is authenticated (not on `/login` page)
- Hard refresh: Ctrl+Shift+R (Cmd+Shift+R on Mac)

### Issue: "Messages not persisting"
**Solution**:
- Verify migrations ran: `alembic current`
- Check database tables exist:
  ```bash
  psql $DATABASE_URL -c "\d conversations"
  psql $DATABASE_URL -c "\d messages"
  ```
- Check backend logs for database errors
- Verify user_id in JWT matches user in database

---

## API Reference

### Chat Endpoint
```http
POST /api/v1/chat
Content-Type: application/json
Authorization: Bearer <JWT_TOKEN>

{
  "message": "add task: buy milk",
  "conversation_id": "optional-uuid"
}
```

**Response**:
```json
{
  "conversation_id": "123e4567-e89b-12d3-a456-426614174000",
  "message": "✅ I've added 'buy milk' to your task list!",
  "tool_calls": [
    {
      "tool": "add_task",
      "result": "success",
      "details": {
        "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
        "title": "buy milk"
      }
    }
  ]
}
```

### Natural Language Commands

| User Command | MCP Tool | Example |
|--------------|----------|---------|
| "add task: {title}" | `add_task` | "add task: buy groceries" |
| "show my tasks" | `list_tasks` | "show my tasks" |
| "complete task {id}" | `complete_task` | "complete task 1" |
| "delete task {id}" | `delete_task` | "delete task 5" |
| "change task {id} to {title}" | `update_task` | "change task 3 to 'Buy organic milk'" |

---

## Debugging

### Enable Debug Logging
**Backend**:
```python
# backend/src/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend**:
```typescript
// frontend/lib/api.ts
const DEBUG = true;
if (DEBUG) console.log('API call:', endpoint, data);
```

### View Database State
```bash
# View conversations
psql $DATABASE_URL -c "SELECT * FROM conversations ORDER BY updated_at DESC LIMIT 10"

# View messages
psql $DATABASE_URL -c "SELECT * FROM messages ORDER BY created_at DESC LIMIT 20"

# View tasks
psql $DATABASE_URL -c "SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10"
```

### Monitor AI Agent Calls
```bash
# Backend logs show Cohere API calls
tail -f backend/logs/app.log | grep "Cohere"

# Or enable verbose logging
export COHERE_LOG_LEVEL=DEBUG
```

---

## Next Steps

After completing setup:

1. **Implement MCP Tools** (Phase 2)
   - See `contracts/mcp-tools.md` for signatures
   - Start with `add_task` tool
   - Write unit tests for each tool

2. **Integrate Cohere AI** (Phase 5)
   - See `research.md` for integration pattern
   - Test with `Command-R` model
   - Implement retry logic and error handling

3. **Build Chat UI** (Phase 4)
   - See `contracts/chat-api.yaml` for API contract
   - Start with ChatIcon component
   - Add ChatPanel with message list

4. **Run Tests** (Phase 9)
   - Write integration tests for user isolation
   - Test multi-turn conversations
   - Verify error handling

---

## Resources

- **Spec**: `specs/001-ai-chatbot/spec.md`
- **Plan**: `specs/001-ai-chatbot/plan.md`
- **Research**: `specs/001-ai-chatbot/research.md`
- **Data Model**: `specs/001-ai-chatbot/data-model.md`
- **API Contract**: `specs/001-ai-chatbot/contracts/chat-api.yaml`
- **MCP Tools**: `specs/001-ai-chatbot/contracts/mcp-tools.md`
- **Constitution**: `.specify/memory/constitution.md`
- **Skills**: `.claude/skills/`

### External Links
- [Cohere Documentation](https://docs.cohere.com)
- [MCP Protocol Spec](https://modelcontextprotocol.io)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [Next.js Docs](https://nextjs.org/docs)
- [Neon PostgreSQL](https://neon.tech/docs)
- [Better Auth](https://better-auth.com)

---

## Support

**Questions?** Check:
1. This quickstart guide
2. Specification documents in `specs/001-ai-chatbot/`
3. Code comments in implementation files
4. Team documentation wiki
5. Ask in #ai-chatbot Slack channel

**Found a bug?** Create an issue on GitHub with:
- Steps to reproduce
- Expected vs actual behavior
- Error logs
- Environment details (OS, Python version, etc.)

---

**Quickstart Status**: ✅ COMPLETE
**Last Verified**: 2026-02-11
