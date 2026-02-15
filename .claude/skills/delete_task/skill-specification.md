# Skill: delete_task

## Skill Name
`delete_task`

## Purpose
Permanently delete a task from the database after verifying user ownership and providing confirmation.

---

## Instructions for Agent

When the user wants to delete a task, execute this skill:

### 1. Parse Input
- Extract `user_id` from authenticated session
- Extract `task_id` from user message:
  - "delete task 5" → `task_id: 5`
  - "remove task #3" → `task_id: 3`
  - "cancel the first task" → `task_id: 1` (from recent list)
  - "delete buy groceries" → Look up task by title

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

// Store task details for confirmation message
const taskTitle = task[0].title;
```

### 3. Delete Task via MCP Tool
```javascript
const result = await mcp.call('database_delete', {
  table: 'tasks',
  id: task_id,
  where: {
    user_id: user_id // Ensure user owns this task
  }
});
```

### 4. Confirm to User
- Show deleted task title
- Confirm deletion is permanent
- Suggest viewing remaining tasks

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
    "description": "Numeric ID of the task to delete"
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

**Step 2: Delete Task (database_delete)**
```json
{
  "tool": "database_delete",
  "params": {
    "table": "tasks",
    "id": "{{task_id}}",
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
  "status": "deleted",
  "title": "string",
  "deleted_at": "ISO8601 timestamp"
}
```

---

## Example Input/Output

### Example 1: Delete Task by ID

**User Input:**
```
"Delete task 3"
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

**Step 2 - Database Delete:**
```json
// Delete
{
  "table": "tasks",
  "id": 3,
  "where": { "user_id": "user_abc123" }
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
  "status": "deleted",
  "title": "Buy groceries",
  "deleted_at": "2026-02-11T16:00:00Z"
}
```

**Agent Response:**
```
🗑️ Task deleted successfully!

✗ Buy groceries

This action is permanent. You have 4 tasks remaining.
```

---

### Example 2: Delete Task by Natural Language

**User Input:**
```
"Remove the dentist task"
```

**Step 1: Look up task by title match**
```json
// Fuzzy search query
{
  "table": "tasks",
  "where": {
    "user_id": "user_abc123"
  },
  "search": "dentist"
}

// Result
{
  "id": 7,
  "title": "Call dentist",
  "completed": true,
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

**Step 2: Delete Task**
```json
{
  "success": true,
  "rows_affected": 1
}
```

**Agent Response:**
```
🗑️ Task removed!

✗ Call dentist

Deleted permanently. Anything else I can help with?
```

---

### Example 3: Task Not Found (Invalid task_id)

**User Input:**
```
"Delete task 999"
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
❌ I couldn't find task #999 in your list.

Nothing was deleted. Want to see your current tasks?
```

---

### Example 4: Delete with Confirmation Prompt

**User Input:**
```
"Delete task 5"
```

**Step 1: Verify Task**
```json
{
  "id": 5,
  "title": "Submit quarterly report",
  "completed": false,
  "user_id": "user_abc123"
}
```

**Agent Response (with confirmation):**
```
⚠️ Are you sure you want to delete this task?

"Submit quarterly report"

This action cannot be undone. Reply with:
• "yes" to confirm deletion
• "no" to cancel
```

**User Confirms:**
```
"yes"
```

**Step 2: Delete Task**
```json
{
  "success": true,
  "rows_affected": 1
}
```

**Agent Response:**
```
🗑️ Task deleted successfully!

✗ Submit quarterly report

Permanently removed from your list.
```

---

### Example 5: Permission Denied (Wrong User)

**User Input:**
```
"Delete task 42"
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

You can only delete your own tasks. Want to see your tasks?
```

---

## Error Handling

| Scenario | Error Code | Agent Response |
|----------|------------|----------------|
| **Task not found** | `task_not_found` | "❌ I couldn't find task #{{task_id}}. Nothing was deleted." |
| **Invalid task_id format** | `invalid_input` | "I didn't catch that task number. Try: 'delete task 3'" |
| **Missing user_id** | `auth_required` | "Please log in first to manage your tasks." |
| **Database error** | `database_error` | "Oops! I couldn't delete that task. Please try again in a moment." |
| **Permission denied** | `permission_denied` | "You don't have permission to delete this task." |
| **Task belongs to other user** | `task_not_found` | "I couldn't find that task in your list." |
| **Deletion failed** | `delete_failed` | "Something went wrong. The task wasn't deleted. Please try again." |

---

## Natural Language Triggers

The agent should activate this skill when users say:
- "delete task [id]"
- "remove task [id]"
- "cancel task [id]"
- "delete [task title]"
- "remove [task title]"
- "get rid of task [id]"
- "erase task [id]"
- "trash task [id]"

---

## Edge Cases & Validation

### 1. Soft Delete vs Hard Delete
**Option A: Hard Delete (Permanent)**
```javascript
// Completely remove from database
await mcp.call('database_delete', {
  table: 'tasks',
  id: task_id
});
```

**Option B: Soft Delete (Recommended)**
```javascript
// Mark as deleted but keep in database
await mcp.call('database_update', {
  table: 'tasks',
  id: task_id,
  data: {
    deleted: true,
    deleted_at: new Date().toISOString()
  }
});
```

### 2. Multiple Title Matches
If natural language matches multiple tasks:
```
I found 2 tasks matching "groceries":
1. ☐ Buy groceries
2. ✓ Return grocery bags

Which one do you want to delete? (say "delete task 1" or "delete task 2")
```

### 3. Delete Completed vs Pending
Some users may want to delete only completed tasks:
```
User: "Delete all completed tasks"
Agent: "I found 5 completed tasks. Delete all of them? (yes/no)"
```

### 4. Invalid Format
If user provides non-numeric task_id:
```
User: "delete task abc"
Agent: "I didn't catch that task number. Please use a number like: 'delete task 3'"
```

### 5. Undo Capability
If implementing soft delete, allow undo:
```
User: "Undo"
Agent: "I restored your last deleted task: 'Buy groceries'"
```

---

## Integration Checklist

- [ ] MCP server has `database_query` tool available
- [ ] MCP server has `database_delete` tool available
- [ ] Tasks table schema supports deletion
- [ ] User authentication provides valid `user_id`
- [ ] Agent enforces user isolation (can only delete own tasks)
- [ ] Task ownership verified before deletion
- [ ] Appropriate indexes on `id` and `user_id` for performance
- [ ] Consider implementing soft delete for undo capability
- [ ] Audit trail logs all deletions with user_id and timestamp

---

## Security Considerations

1. **User Isolation**: Always filter by `user_id` in WHERE clause
2. **Ownership Verification**: Query task before deletion to verify ownership
3. **No Direct ID Access**: Never allow deleting tasks without user context
4. **Audit Trail**: Log all deletion actions with user_id and timestamp
5. **Input Validation**: Sanitize task_id to prevent SQL injection
6. **Confirmation**: Consider requiring confirmation for important tasks
7. **Rate Limiting**: Prevent bulk deletion abuse

---

## Optional Features

### 1. Confirmation Prompt
For tasks with certain criteria (not completed, recent, etc.):
```
Agent: "⚠️ This task isn't complete yet. Delete anyway? (yes/no)"
```

### 2. Undo Window
Keep recently deleted tasks for 24 hours:
```
Agent: "🗑️ Task deleted. Type 'undo' within 24 hours to restore it."
```

### 3. Bulk Delete
Support deleting multiple tasks:
```
User: "Delete tasks 1, 2, and 3"
Agent: "Deleted 3 tasks successfully!"
```

### 4. Delete by Status
```
User: "Delete all completed tasks"
Agent: "Found 8 completed tasks. Delete all? (yes/no)"
```

---

## Performance Notes

- **Query Optimization**: Use indexed fields (`id`, `user_id`)
- **Soft Delete Recommended**: Allows undo and maintains audit trail
- **Batch Operations**: Support deleting multiple tasks efficiently
- **Cascade Rules**: Ensure related data (tags, attachments) handled properly

---

## Related Skills

- `list_tasks` - View all tasks
- `add_task` - Create new task
- `complete_task` - Mark task as done
- `uncomplete_task` - Mark task as pending
- `edit_task` - Modify task details
- `restore_task` - Undo deletion (if soft delete implemented)
