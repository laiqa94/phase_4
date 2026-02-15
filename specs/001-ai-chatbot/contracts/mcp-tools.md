# MCP Tools: Task Management

**Date**: 2026-02-11
**Purpose**: Define MCP tool signatures for AI chatbot task operations
**Protocol**: Model Context Protocol (MCP)
**Status**: Complete

---

## Overview

This document defines 5 MCP tools that enable the AI chatbot to perform task management operations on behalf of authenticated users. All tools enforce strict user isolation and return structured JSON responses.

**Tool List**:
1. `add_task` - Create new task
2. `list_tasks` - Retrieve tasks with optional filtering
3. `complete_task` - Mark task as completed
4. `delete_task` - Permanently remove task
5. `update_task` - Modify task details

**Security Requirements**:
- Every tool MUST validate `user_id` parameter presence
- Every tool MUST use SQLModel with explicit `WHERE user_id =` filtering
- Tools MUST NOT access tasks belonging to other users
- Tools MUST return structured errors (not raw exceptions)

---

## Tool 1: add_task

### Purpose
Create a new task for the authenticated user.

### Signature
```python
async def add_task(
    user_id: str,
    title: str,
    description: Optional[str] = None
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| `user_id` | `str` (UUID) | Yes | Valid UUID from JWT | Authenticated user ID |
| `title` | `str` | Yes | 1-200 characters | Task title |
| `description` | `str` | No | Max 1000 characters | Optional task details |

### Returns

**Success Response**:
```json
{
  "success": true,
  "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
  "title": "Buy groceries",
  "description": "Get milk, bread, eggs",
  "completed": false,
  "created_at": "2026-02-11T12:00:00Z"
}
```

**Error Response**:
```json
{
  "success": false,
  "error": "validation_error",
  "message": "Title must be 1-200 characters"
}
```

### Error Conditions

| Error Code | Condition | HTTP Analogy |
|------------|-----------|--------------|
| `missing_user_id` | user_id parameter not provided | 401 Unauthorized |
| `validation_error` | Title empty, too long, or description too long | 400 Bad Request |
| `database_error` | Database connection failure | 500 Internal Server Error |

### Example Usage

```python
# AI chatbot receives: "add task: buy groceries"
result = await mcp_server.add_task(
    user_id="user_abc123",
    title="Buy groceries",
    description=None
)

# AI responds: "✅ I've added 'Buy groceries' to your task list!"
```

### Implementation Notes
- Task is created with `completed=False` by default
- `created_at` and `updated_at` timestamps are auto-generated
- Title is required, description is optional
- User ID from JWT is always used (never from user input)

---

## Tool 2: list_tasks

### Purpose
Retrieve all tasks for the authenticated user, optionally filtered by completion status.

### Signature
```python
async def list_tasks(
    user_id: str,
    status: str = "all"
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| `user_id` | `str` (UUID) | Yes | Valid UUID from JWT | Authenticated user ID |
| `status` | `str` | No | "all", "pending", "completed" | Filter by completion status |

### Returns

**Success Response**:
```json
{
  "success": true,
  "tasks": [
    {
      "id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
      "title": "Buy groceries",
      "description": "Get milk, bread, eggs",
      "completed": false,
      "created_at": "2026-02-11T12:00:00Z",
      "updated_at": "2026-02-11T12:00:00Z"
    },
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "title": "Call dentist",
      "description": null,
      "completed": true,
      "created_at": "2026-02-10T10:00:00Z",
      "updated_at": "2026-02-11T09:00:00Z"
    }
  ],
  "summary": {
    "total": 2,
    "pending": 1,
    "completed": 1
  }
}
```

**Empty List Response**:
```json
{
  "success": true,
  "tasks": [],
  "summary": {
    "total": 0,
    "pending": 0,
    "completed": 0
  }
}
```

### Error Conditions

| Error Code | Condition | HTTP Analogy |
|------------|-----------|--------------|
| `missing_user_id` | user_id parameter not provided | 401 Unauthorized |
| `invalid_status` | status not in ("all", "pending", "completed") | 400 Bad Request |
| `database_error` | Database connection failure | 500 Internal Server Error |

### Example Usage

```python
# AI chatbot receives: "show my pending tasks"
result = await mcp_server.list_tasks(
    user_id="user_abc123",
    status="pending"
)

# AI responds:
# "📋 You have 1 pending task:
#  1. ☐ Buy groceries (created today)"
```

### Implementation Notes
- Tasks are sorted by `created_at` DESC (newest first)
- Status filtering is case-insensitive
- Default status is "all" if not provided
- Summary counts are always included

---

## Tool 3: complete_task

### Purpose
Mark a task as completed (only if owned by the authenticated user).

### Signature
```python
async def complete_task(
    user_id: str,
    task_id: str
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| `user_id` | `str` (UUID) | Yes | Valid UUID from JWT | Authenticated user ID |
| `task_id` | `str` (UUID) | Yes | Valid task UUID | ID of task to complete |

### Returns

**Success Response**:
```json
{
  "success": true,
  "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
  "title": "Buy groceries",
  "completed": true,
  "updated_at": "2026-02-11T14:00:00Z"
}
```

**Error Response** (Task Not Found):
```json
{
  "success": false,
  "error": "task_not_found",
  "message": "Task not found or doesn't belong to you"
}
```

**Error Response** (Already Completed):
```json
{
  "success": false,
  "error": "already_completed",
  "message": "Task is already marked as completed",
  "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
  "title": "Buy groceries"
}
```

### Error Conditions

| Error Code | Condition | HTTP Analogy |
|------------|-----------|--------------|
| `missing_user_id` | user_id parameter not provided | 401 Unauthorized |
| `missing_task_id` | task_id parameter not provided | 400 Bad Request |
| `task_not_found` | Task doesn't exist or belongs to another user | 404 Not Found |
| `already_completed` | Task is already completed | 409 Conflict |
| `database_error` | Database connection failure | 500 Internal Server Error |

### Example Usage

```python
# AI chatbot receives: "complete task 1"
result = await mcp_server.complete_task(
    user_id="user_abc123",
    task_id="987fcdeb-51a2-43e8-9f12-1234567890ab"
)

# AI responds: "✅ Marked 'Buy groceries' as completed!"
```

### Implementation Notes
- Task completion is idempotent (completing again returns already_completed error)
- `updated_at` timestamp is updated on completion
- Only the task owner can complete the task (enforced by WHERE user_id =)

---

## Tool 4: delete_task

### Purpose
Permanently delete a task (only if owned by the authenticated user).

### Signature
```python
async def delete_task(
    user_id: str,
    task_id: str
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| `user_id` | `str` (UUID) | Yes | Valid UUID from JWT | Authenticated user ID |
| `task_id` | `str` (UUID) | Yes | Valid task UUID | ID of task to delete |

### Returns

**Success Response**:
```json
{
  "success": true,
  "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
  "title": "Buy groceries",
  "deleted_at": "2026-02-11T15:00:00Z"
}
```

**Error Response** (Task Not Found):
```json
{
  "success": false,
  "error": "task_not_found",
  "message": "Task not found or doesn't belong to you"
}
```

### Error Conditions

| Error Code | Condition | HTTP Analogy |
|------------|-----------|--------------|
| `missing_user_id` | user_id parameter not provided | 401 Unauthorized |
| `missing_task_id` | task_id parameter not provided | 400 Bad Request |
| `task_not_found` | Task doesn't exist or belongs to another user | 404 Not Found |
| `database_error` | Database connection failure | 500 Internal Server Error |

### Example Usage

```python
# AI chatbot receives: "delete task 5"
result = await mcp_server.delete_task(
    user_id="user_abc123",
    task_id="987fcdeb-51a2-43e8-9f12-1234567890ab"
)

# AI responds: "🗑️ Deleted 'Buy groceries' from your task list."
```

### Implementation Notes
- Deletion is permanent (hard delete from database)
- Returns task title for confirmation message
- Only the task owner can delete the task
- Consider soft delete for future undo functionality

---

## Tool 5: update_task

### Purpose
Update task details (title and/or description) for the authenticated user.

### Signature
```python
async def update_task(
    user_id: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> Dict[str, Any]
```

### Parameters

| Parameter | Type | Required | Constraints | Description |
|-----------|------|----------|-------------|-------------|
| `user_id` | `str` (UUID) | Yes | Valid UUID from JWT | Authenticated user ID |
| `task_id` | `str` (UUID) | Yes | Valid task UUID | ID of task to update |
| `title` | `str` | No | 1-200 characters if provided | New task title |
| `description` | `str` | No | Max 1000 characters | New task description |

### Returns

**Success Response**:
```json
{
  "success": true,
  "task_id": "987fcdeb-51a2-43e8-9f12-1234567890ab",
  "title": "Buy organic groceries",
  "description": "Get milk, bread, eggs from Whole Foods",
  "completed": false,
  "updated_at": "2026-02-11T16:00:00Z"
}
```

**Error Response** (No Fields Provided):
```json
{
  "success": false,
  "error": "validation_error",
  "message": "At least one field (title or description) must be provided"
}
```

**Error Response** (Task Not Found):
```json
{
  "success": false,
  "error": "task_not_found",
  "message": "Task not found or doesn't belong to you"
}
```

### Error Conditions

| Error Code | Condition | HTTP Analogy |
|------------|-----------|--------------|
| `missing_user_id` | user_id parameter not provided | 401 Unauthorized |
| `missing_task_id` | task_id parameter not provided | 400 Bad Request |
| `validation_error` | No fields provided or invalid values | 400 Bad Request |
| `task_not_found` | Task doesn't exist or belongs to another user | 404 Not Found |
| `database_error` | Database connection failure | 500 Internal Server Error |

### Example Usage

```python
# AI chatbot receives: "change task 3 to 'Buy organic groceries'"
result = await mcp_server.update_task(
    user_id="user_abc123",
    task_id="987fcdeb-51a2-43e8-9f12-1234567890ab",
    title="Buy organic groceries",
    description=None
)

# AI responds: "✏️ Updated task title to 'Buy organic groceries'!"
```

### Implementation Notes
- At least one field (title or description) must be provided
- Null values are allowed to clear description
- Title cannot be set to empty string (fails validation)
- `updated_at` timestamp is always updated
- Only the task owner can update the task

---

## Common Patterns

### User ID Validation
All tools must validate user_id at the start:
```python
async def tool_name(user_id: str, ...):
    if not user_id:
        return {
            "success": False,
            "error": "missing_user_id",
            "message": "User ID is required"
        }

    # Validate UUID format
    try:
        uuid.UUID(user_id)
    except ValueError:
        return {
            "success": False,
            "error": "invalid_user_id",
            "message": "Invalid user ID format"
        }

    # ... rest of tool logic
```

### User Isolation in Queries
All database queries must filter by user_id:
```python
# CORRECT: Filter by user_id
task = await session.execute(
    select(Task)
    .where(Task.id == task_id)
    .where(Task.user_id == user_id)  # CRITICAL: User isolation
)

# WRONG: No user_id filter (security vulnerability!)
task = await session.execute(
    select(Task).where(Task.id == task_id)
)
```

### Error Response Format
All tools return consistent error format:
```python
{
    "success": False,
    "error": "error_code",
    "message": "Human-readable error message"
}
```

### Logging
All tool invocations are logged:
```python
logger.info(
    "MCP tool called",
    extra={
        "tool": "add_task",
        "user_id": user_id,
        "parameters": {"title": title},
        "result": "success"
    }
)
```

---

## Testing Requirements

### Unit Tests
For each tool:
- ✅ Valid input → Success response
- ✅ Missing user_id → Error response
- ✅ Invalid parameters → Validation error
- ✅ User isolation (cannot access other users' tasks)

### Integration Tests
- ✅ Create task → List tasks → Verify task appears
- ✅ Create task → Complete task → Verify status updated
- ✅ Create task → Delete task → Verify task removed
- ✅ Create task → Update task → Verify changes saved
- ✅ User A creates task → User B cannot access/modify it

### Performance Tests
- ✅ list_tasks with 1000 tasks → <100ms response time
- ✅ Concurrent tool calls (100 users) → No deadlocks or data corruption

---

## MCP Server Implementation Example

```python
from mcp.server import MCPServer
from mcp.tool import tool
from typing import Optional, Dict, Any
import uuid

class TodoMCPServer:
    def __init__(self, db_session):
        self.db = db_session
        self.server = MCPServer()
        self._register_tools()

    def _register_tools(self):
        """Register all 5 task management tools"""
        self.server.add_tool(self.add_task)
        self.server.add_tool(self.list_tasks)
        self.server.add_tool(self.complete_task)
        self.server.add_tool(self.delete_task)
        self.server.add_tool(self.update_task)

    @tool(
        name="add_task",
        description="Create a new task for the authenticated user",
        parameters={
            "user_id": {"type": "string", "format": "uuid", "required": True},
            "title": {"type": "string", "minLength": 1, "maxLength": 200, "required": True},
            "description": {"type": "string", "maxLength": 1000, "required": False}
        }
    )
    async def add_task(self, user_id: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        """See implementation in Phase 2"""
        pass

    # ... other tools follow same pattern
```

---

## Security Checklist

- [x] All tools validate `user_id` parameter
- [x] All database queries include `WHERE user_id =` filter
- [x] No tool can access tasks belonging to other users
- [x] Errors don't expose internal system details
- [x] Tool parameters are validated before execution
- [x] All tool calls are logged with user_id for audit
- [x] SQL injection prevented by using SQLModel ORM

---

## MCP Tools Status

| Tool | Signature | Tests | Documentation | Status |
|------|-----------|-------|---------------|--------|
| `add_task` | ✅ | Pending | ✅ | Ready for implementation |
| `list_tasks` | ✅ | Pending | ✅ | Ready for implementation |
| `complete_task` | ✅ | Pending | ✅ | Ready for implementation |
| `delete_task` | ✅ | Pending | ✅ | Ready for implementation |
| `update_task` | ✅ | Pending | ✅ | Ready for implementation |

**Contract Status**: ✅ COMPLETE - Ready for Phase 2 implementation
