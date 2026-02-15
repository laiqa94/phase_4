# Skill: list_tasks

## Skill Name
`list_tasks`

## Purpose
Retrieve and display a user's tasks from the database with optional status filtering.

---

## Instructions for Agent

When the user wants to see their tasks, execute this skill:

### 1. Parse Input
- Extract `user_id` from authenticated session
- Extract optional `status` parameter from user message:
  - "show all tasks" → `status: 'all'`
  - "pending tasks" / "incomplete tasks" → `status: 'pending'`
  - "completed tasks" / "done tasks" → `status: 'completed'`
  - Default: `'all'`

### 2. Query Database via MCP Tool
```javascript
// Use MCP database tool
const result = await mcp.call('database_query', {
  table: 'tasks',
  filters: {
    user_id: user_id,
    ...(status === 'pending' && { completed: false }),
    ...(status === 'completed' && { completed: true })
  },
  order_by: 'created_at DESC'
});
```

### 3. Format Response
- **If tasks exist**: Show formatted list with checkboxes
- **If empty**: Provide encouraging message with next action
- Include summary count

### 4. Present to User
Use friendly, conversational tone with visual indicators.

---

## Tool Parameters Mapping

### Input Schema
```json
{
  "user_id": {
    "type": "string",
    "required": true,
    "source": "session.user_id"
  },
  "status": {
    "type": "string",
    "enum": ["all", "pending", "completed"],
    "default": "all",
    "required": false
  }
}
```

### MCP Tool Call
```json
{
  "tool": "database_query",
  "params": {
    "table": "tasks",
    "select": ["id", "title", "completed", "created_at"],
    "where": {
      "user_id": "{{user_id}}",
      "completed": "{{status === 'completed' ? true : status === 'pending' ? false : undefined}}"
    },
    "order": [["created_at", "DESC"]]
  }
}
```

### Output Schema
```json
{
  "tasks": [
    {
      "id": "string",
      "title": "string",
      "completed": "boolean"
    }
  ],
  "summary": {
    "total": "number",
    "pending": "number",
    "completed": "number"
  }
}
```

---

## Example Input/Output

### Example 1: List All Tasks

**User Input:**
```
"Show me my tasks"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "status": "all"
}
```

**Database Query Result:**
```json
[
  {
    "id": "task_1",
    "title": "Buy groceries",
    "completed": false,
    "created_at": "2026-02-11T10:30:00Z"
  },
  {
    "id": "task_2",
    "title": "Call dentist",
    "completed": true,
    "created_at": "2026-02-10T14:00:00Z"
  },
  {
    "id": "task_3",
    "title": "Finish report",
    "completed": false,
    "created_at": "2026-02-09T09:15:00Z"
  }
]
```

**Agent Response:**
```
📋 Here are your tasks (3 total: 2 pending, 1 completed)

Pending:
☐ Buy groceries (created today)
☐ Finish report (created 2 days ago)

Completed:
✓ Call dentist (completed yesterday)

Need to update a task? Just let me know!
```

---

### Example 2: List Pending Tasks Only

**User Input:**
```
"What tasks do I still need to do?"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "status": "pending"
}
```

**Database Query Result:**
```json
[
  {
    "id": "task_1",
    "title": "Buy groceries",
    "completed": false,
    "created_at": "2026-02-11T10:30:00Z"
  },
  {
    "id": "task_3",
    "title": "Finish report",
    "completed": false,
    "created_at": "2026-02-09T09:15:00Z"
  }
]
```

**Agent Response:**
```
📝 You have 2 pending tasks:

1. ☐ Buy groceries (created today)
2. ☐ Finish report (created 2 days ago)

Ready to mark any as complete?
```

---

### Example 3: Empty Task List

**User Input:**
```
"Show my tasks"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_xyz789",
  "status": "all"
}
```

**Database Query Result:**
```json
[]
```

**Agent Response:**
```
📭 You don't have any tasks yet!

Let's get started! You can:
• "Add task: [your task]" - Create a new task
• "Create a task to buy milk" - Natural language task creation

What would you like to add?
```

---

### Example 4: List Completed Tasks

**User Input:**
```
"Show me what I've completed"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "status": "completed"
}
```

**Database Query Result:**
```json
[
  {
    "id": "task_2",
    "title": "Call dentist",
    "completed": true,
    "created_at": "2026-02-10T14:00:00Z"
  }
]
```

**Agent Response:**
```
✨ Great work! You've completed 1 task:

✓ Call dentist (completed yesterday)

Keep up the momentum! Want to see your pending tasks?
```

---

## Error Handling

| Scenario | Agent Response |
|----------|----------------|
| **Missing user_id** | "I couldn't identify your account. Please log in first." |
| **Database error** | "Oops! I'm having trouble accessing your tasks right now. Please try again in a moment." |
| **Invalid status** | Fallback to `'all'` and respond with all tasks |
| **No permission** | "You don't have permission to view these tasks." |

---

## Natural Language Triggers

The agent should activate this skill when users say:
- "show my tasks"
- "list tasks"
- "what do I need to do"
- "my todo list"
- "pending tasks"
- "completed tasks"
- "what have I done"
- "task list"

---

## Integration Checklist

- [ ] MCP server has `database_query` tool available
- [ ] Tasks table exists with columns: id, user_id, title, completed, created_at
- [ ] User authentication provides valid `user_id`
- [ ] Agent has read permission on tasks table
- [ ] User isolation enforced (only show user's own tasks)
