# Skill: complete_task

## Skill Name
`complete_task`

## Purpose
Mark a task as completed in the database and provide confirmation to the user.

---

## Instructions for Agent

When the user wants to mark a task as complete, execute this skill:

### 1. Parse Input
- Extract `user_id` from authenticated session
- Extract `task_id` from user message:
  - "complete task 5" → `task_id: 5`
  - "mark task #3 as done" → `task_id: 3`
  - "finish the first task" → `task_id: 1` (from recent list)
  - "done with buy groceries" → Look up task by title

### 2. Validate Task Ownership
```javascript
// First verify the task exists and belongs to this user
const task = await mcp.call('database_query', {
  table: 'tasks',
  filters: {
    id: task_id,
    user_id: user_id
  }
});

if (!task || task.length === 0) {
  return error_response('task_not_found');
}

if (task[0].completed === true) {
  return error_response('already_completed');
}
```

### 3. Update Task via MCP Tool
```javascript
const result = await mcp.call('database_update', {
  table: 'tasks',
  id: task_id,
  data: {
    completed: true,
    updated_at: new Date().toISOString()
  },
  where: {
    user_id: user_id // Ensure user owns this task
  }
});
```

### 4. Confirm to User
- Show task title with checkmark
- Use encouraging language
- Suggest next actions (view remaining tasks, add new task)

---

## Tool Parameters Mapping

### Input Schema
```json
{
  "user_id": {
    "type": "string",
    "required": true,
    "source": "session.user_id",
    "description": "Authenticated user identifier"
  },
  "task_id": {
    "type": "integer",
    "required": true,
    "source": "user_message.parsed",
    "description": "Numeric ID of the task to complete"
  }
}
```

### MCP Tool Calls

**Step 1: Verify Task (database_query)**
```json
{
  "tool": "database_query",
  "params": {
    "table": "tasks",
    "select": ["id", "title", "completed", "user_id"],
    "where": {
      "id": "{{task_id}}",
      "user_id": "{{user_id}}"
    }
  }
}
```

**Step 2: Update Task (database_update)**
```json
{
  "tool": "database_update",
  "params": {
    "table": "tasks",
    "id": "{{task_id}}",
    "data": {
      "completed": true,
      "updated_at": "{{current_timestamp}}"
    },
    "where": {
      "user_id": "{{user_id}}"
    }
  }
}
```

### Output Schema
```json
{
  "task_id": "integer",
  "status": "completed",
  "title": "string",
  "updated_at": "ISO8601 timestamp"
}
```

---

## Example Input/Output

### Example 1: Complete Task by ID

**User Input:**
```
"Complete task 3"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 3
}
```

**Step 1 - Database Query (Verify):**
```json
// Query
{
  "table": "tasks",
  "where": { "id": 3, "user_id": "user_abc123" }
}

// Result
{
  "id": 3,
  "title": "Buy groceries",
  "completed": false,
  "user_id": "user_abc123"
}
```

**Step 2 - Database Update:**
```json
// Update
{
  "table": "tasks",
  "id": 3,
  "data": {
    "completed": true,
    "updated_at": "2026-02-11T15:30:00Z"
  }
}

// Response
{
  "success": true,
  "rows_affected": 1
}
```

**Output:**
```json
{
  "task_id": 3,
  "status": "completed",
  "title": "Buy groceries",
  "updated_at": "2026-02-11T15:30:00Z"
}
```

**Agent Response:**
```
✅ Task completed!

✓ Buy groceries

Great work! You have 2 tasks remaining. Want to see them?
```

---

### Example 2: Complete Task by Natural Language

**User Input:**
```
"I finished calling the dentist"
```

**Step 1: Look up task by title match**
```json
// Fuzzy search query
{
  "table": "tasks",
  "where": {
    "user_id": "user_abc123",
    "completed": false
  },
  "search": "calling the dentist"
}

// Result
{
  "id": 7,
  "title": "Call dentist",
  "completed": false,
  "user_id": "user_abc123"
}
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 7
}
```

**Step 2: Update Task**
```json
{
  "completed": true,
  "updated_at": "2026-02-11T15:45:00Z"
}
```

**Agent Response:**
```
✅ Awesome! Marked as complete:

✓ Call dentist

One less thing to worry about! 🎉
```

---

### Example 3: Task Not Found (Invalid task_id)

**User Input:**
```
"Complete task 999"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 999
}
```

**Database Query Result:**
```json
[]
```
*(No task found with that ID for this user)*

**Output:**
```json
{
  "error": "task_not_found",
  "task_id": 999
}
```

**Agent Response:**
```
❌ Hmm, I couldn't find task #999 in your list.

Want to see your current tasks? Just say "show my tasks"
```

---

### Example 4: Task Already Completed

**User Input:**
```
"Complete task 5"
```

**Database Query:**
```json
{
  "id": 5,
  "title": "Submit report",
  "completed": true,
  "user_id": "user_abc123",
  "updated_at": "2026-02-10T12:00:00Z"
}
```

**Output:**
```json
{
  "error": "already_completed",
  "task_id": 5,
  "title": "Submit report",
  "completed_at": "2026-02-10T12:00:00Z"
}
```

**Agent Response:**
```
✓ Good news! "Submit report" is already marked as complete.

You finished this yesterday. Need to add it back as a new task?
```

---

### Example 5: Permission Denied (Wrong User)

**User Input:**
```
"Complete task 42"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 42
}
```

**Database Query Result:**
```json
[]
```
*(Task 42 exists but belongs to user_xyz789)*

**Output:**
```json
{
  "error": "task_not_found",
  "task_id": 42
}
```

**Agent Response:**
```
❌ I couldn't find task #42 in your list.

This might be someone else's task. Want to see your tasks?
```

---

## Error Handling

| Scenario | Error Code | Agent Response |
|----------|------------|----------------|
| **Task not found** | `task_not_found` | "❌ I couldn't find task #{{task_id}}. Want to see your current tasks?" |
| **Already completed** | `already_completed` | "✓ Good news! '{{title}}' is already complete. You finished this {{relative_time}}." |
| **Invalid task_id format** | `invalid_input` | "I didn't catch that task number. Try: 'complete task 3' or 'mark task #5 as done'" |
| **Missing user_id** | `auth_required` | "Please log in first to manage your tasks." |
| **Database error** | `database_error` | "Oops! I couldn't update that task. Please try again in a moment." |
| **Permission denied** | `permission_denied` | "You don't have permission to update this task." |
| **Task belongs to other user** | `task_not_found` | "I couldn't find that task in your list." |

---

## Natural Language Triggers

The agent should activate this skill when users say:
- "complete task [id]"
- "mark task [id] as done"
- "finish task [id]"
- "done with [task title]"
- "finished [task title]"
- "I completed [task title]"
- "check off task [id]"
- "task [id] is done"

---

## Edge Cases & Validation

### 1. Concurrent Updates
If a task is completed by another session simultaneously:
```
✓ Already marked as complete!

You're on top of things. Keep going!
```

### 2. Soft-Deleted Tasks
If task has `deleted: true` flag:
```
❌ This task no longer exists.

Want to create a new one?
```

### 3. Multiple Title Matches
If natural language matches multiple tasks:
```
I found 2 tasks matching "groceries":
1. ☐ Buy groceries
2. ☐ Return grocery bags

Which one did you complete? (say "complete task 1" or "complete task 2")
```

### 4. Invalid Format
If user provides non-numeric task_id:
```
User: "complete task abc"
Agent: "I didn't catch that task number. Please use a number like: 'complete task 3'"
```

---

## Integration Checklist

- [ ] MCP server has `database_query` tool available
- [ ] MCP server has `database_update` tool available
- [ ] Tasks table has `completed` (boolean) and `updated_at` (timestamp) columns
- [ ] User authentication provides valid `user_id`
- [ ] Agent enforces user isolation (can only complete own tasks)
- [ ] Task ownership verified before update
- [ ] Appropriate indexes on `id` and `user_id` for performance
- [ ] Optimistic locking or version field to prevent race conditions

---

## Security Considerations

1. **User Isolation**: Always filter by `user_id` in WHERE clause
2. **Ownership Verification**: Query task before update to verify ownership
3. **No Direct ID Access**: Never allow completing tasks without user context
4. **Audit Trail**: Log all completion actions with user_id and timestamp
5. **Input Validation**: Sanitize task_id to prevent SQL injection

---

## Performance Notes

- **Query Optimization**: Use indexed fields (`id`, `user_id`)
- **Single Round-Trip**: Combine verify + update in one transaction if possible
- **Caching**: Cache recent task lists to reduce lookups
- **Batch Operations**: Support completing multiple tasks in one call

---

## Related Skills

- `list_tasks` - View all tasks
- `add_task` - Create new task
- `delete_task` - Remove task
- `uncomplete_task` - Mark task as incomplete again
- `edit_task` - Modify task details
