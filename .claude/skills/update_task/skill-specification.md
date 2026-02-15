# Skill: update_task

**Prepared for:** Laiqa Khan
**Date:** 2026-02-11

---

## Skill Name
`update_task`

## Purpose
Update task details (title and/or description) in the database after verifying user ownership and validating input.

---

## Instructions for Agent

When the user wants to update a task, execute this skill:

### 1. Parse Input
- Extract `user_id` from authenticated session
- Extract `task_id` from user message
- Extract optional `title` (new task title)
- Extract optional `description` (new task description)

**Parsing Examples:**
- "update task 5 title to 'Buy organic groceries'" → `task_id: 5, title: "Buy organic groceries"`
- "change task 3 description to 'Pick up at 3pm'" → `task_id: 3, description: "Pick up at 3pm"`
- "rename task 7 to 'Call dentist tomorrow'" → `task_id: 7, title: "Call dentist tomorrow"`
- "edit task 2" → `task_id: 2` (prompt for what to change)

### 2. Validate Input
```javascript
// At least one field must be provided
if (!title && !description) {
  return error_response('no_updates_provided');
}

// Validate title length (if provided)
if (title && (title.length < 1 || title.length > 200)) {
  return error_response('invalid_title_length');
}

// Validate description length (if provided)
if (description && description.length > 1000) {
  return error_response('invalid_description_length');
}
```

### 3. Verify Task Ownership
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

// Store original values for comparison
const originalTitle = task[0].title;
const originalDescription = task[0].description;
```

### 4. Update Task via MCP Tool
```javascript
const updates = {};
if (title) updates.title = title;
if (description) updates.description = description;
updates.updated_at = new Date().toISOString();

const result = await mcp.call('database_update', {
  table: 'tasks',
  id: task_id,
  data: updates,
  where: {
    user_id: user_id // Ensure user owns this task
  }
});
```

### 5. Confirm to User
- Show what was changed (before/after comparison)
- Use clear, friendly language
- Suggest viewing the updated task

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
    "description": "Numeric ID of the task to update"
  },
  "title": {
    "type": "string",
    "required": false,
    "min_length": 1,
    "max_length": 200,
    "description": "New task title (optional)"
  },
  "description": {
    "type": "string",
    "required": false,
    "max_length": 1000,
    "description": "New task description (optional)"
  }
}
```

### Validation Rules
```json
{
  "at_least_one_field": "Either title or description must be provided",
  "title_length": "Title must be 1-200 characters",
  "description_length": "Description must be ≤1000 characters",
  "title_not_empty": "Title cannot be empty string",
  "sanitization": "Remove leading/trailing whitespace"
}
```

### MCP Tool Calls

**Step 1: Verify Task (database_query)**
```json
{
  "tool": "database_query",
  "params": {
    "table": "tasks",
    "select": ["id", "title", "description", "completed", "user_id"],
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
      "title": "{{title}}",
      "description": "{{description}}",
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
  "status": "updated",
  "title": "string",
  "description": "string",
  "updated_at": "ISO8601 timestamp",
  "changes": {
    "title_changed": "boolean",
    "description_changed": "boolean"
  }
}
```

---

## Example Input/Output

### Example 1: Update Title Only

**User Input:**
```
"Update task 3 title to 'Buy organic groceries'"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 3,
  "title": "Buy organic groceries"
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
  "description": null,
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
    "title": "Buy organic groceries",
    "updated_at": "2026-02-11T16:30:00Z"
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
  "status": "updated",
  "title": "Buy organic groceries",
  "description": null,
  "updated_at": "2026-02-11T16:30:00Z",
  "changes": {
    "title_changed": true,
    "description_changed": false
  }
}
```

**Agent Response:**
```
✏️ Task updated successfully, Laiqa!

Before: Buy groceries
After: Buy organic groceries

Your task list is up to date!
```

---

### Example 2: Update Description Only

**User Input:**
```
"Change task 5 description to 'Pick up at Whole Foods at 3pm'"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 5,
  "description": "Pick up at Whole Foods at 3pm"
}
```

**Database Query:**
```json
{
  "id": 5,
  "title": "Buy groceries",
  "description": "Get milk and bread",
  "completed": false,
  "user_id": "user_abc123"
}
```

**Database Update:**
```json
{
  "description": "Pick up at Whole Foods at 3pm",
  "updated_at": "2026-02-11T16:35:00Z"
}
```

**Agent Response:**
```
✏️ Task description updated, Laiqa!

Task: Buy groceries

Old description: Get milk and bread
New description: Pick up at Whole Foods at 3pm

All set!
```

---

### Example 3: Update Both Title and Description

**User Input:**
```
"Update task 7: change title to 'Call dentist tomorrow' and add description 'Ask about teeth cleaning appointment'"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 7,
  "title": "Call dentist tomorrow",
  "description": "Ask about teeth cleaning appointment"
}
```

**Database Query:**
```json
{
  "id": 7,
  "title": "Call dentist",
  "description": null,
  "completed": false,
  "user_id": "user_abc123"
}
```

**Database Update:**
```json
{
  "title": "Call dentist tomorrow",
  "description": "Ask about teeth cleaning appointment",
  "updated_at": "2026-02-11T16:40:00Z"
}
```

**Agent Response:**
```
✏️ Task fully updated, Laiqa!

Changes:
• Title: "Call dentist" → "Call dentist tomorrow"
• Description added: "Ask about teeth cleaning appointment"

Updated successfully!
```

---

### Example 4: Task Not Found

**User Input:**
```
"Update task 999 title to 'New title'"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 999,
  "title": "New title"
}
```

**Database Query Result:**
```json
[]
```

**Output:**
```json
{
  "error": "task_not_found",
  "task_id": 999
}
```

**Agent Response:**
```
❌ I couldn't find task #999 in your list, Laiqa.

Nothing was updated. Want to see your current tasks?
```

---

### Example 5: No Updates Provided

**User Input:**
```
"Update task 3"
```

**Parsed Parameters:**
```json
{
  "user_id": "user_abc123",
  "task_id": 3
}
```

**Validation Error:**
```json
{
  "error": "no_updates_provided"
}
```

**Agent Response:**
```
🤔 What would you like to update for task #3, Laiqa?

You can:
• Change the title: "update task 3 title to '[new title]'"
• Change the description: "update task 3 description to '[new description]'"
• Change both: "update task 3: title '[new title]', description '[details]'"
```

---

### Example 6: Invalid Title Length

**User Input:**
```
"Update task 2 title to ''"
```
*(Empty title)*

**Validation Error:**
```json
{
  "error": "invalid_title_length",
  "provided_length": 0,
  "min_length": 1,
  "max_length": 200
}
```

**Agent Response:**
```
❌ The title can't be empty, Laiqa!

Please provide a title between 1 and 200 characters.
```

---

## Error Handling

| Scenario | Error Code | Agent Response (to Laiqa Khan) |
|----------|------------|--------------------------------|
| **Task not found** | `task_not_found` | "❌ I couldn't find task #{{task_id}}, Laiqa. Nothing was updated." |
| **No updates provided** | `no_updates_provided` | "🤔 What would you like to update, Laiqa? Please specify title or description." |
| **Title too short** | `invalid_title_length` | "❌ The title can't be empty! Please provide a title (1-200 characters)." |
| **Title too long** | `invalid_title_length` | "❌ That title is too long, Laiqa! Please keep it under 200 characters." |
| **Description too long** | `invalid_description_length` | "❌ That description is too long! Please keep it under 1000 characters." |
| **Missing user_id** | `auth_required` | "Please log in first, Laiqa, to manage your tasks." |
| **Database error** | `database_error` | "Oops! I couldn't update that task. Please try again in a moment." |
| **Permission denied** | `permission_denied` | "You don't have permission to update this task, Laiqa." |

---

## Natural Language Triggers

The agent should activate this skill when users say:
- "update task [id] title to [text]"
- "change task [id] description to [text]"
- "rename task [id] to [text]"
- "edit task [id]"
- "modify task [id]"
- "update task [id]: [changes]"
- "change [task title] to [new title]"

---

## Edge Cases & Validation

### 1. Whitespace Handling
```javascript
// Trim whitespace
title = title?.trim();
description = description?.trim();

// Reject if empty after trimming
if (title === '') {
  return error_response('invalid_title_length');
}
```

### 2. No Actual Changes
If the new values match the old values:
```
✓ Task already has that title/description, Laiqa!

No changes needed. Your task is up to date.
```

### 3. Special Characters
```javascript
// Sanitize input to prevent XSS
title = sanitizeHtml(title);
description = sanitizeHtml(description);
```

### 4. Multiple Title Matches (Natural Language)
If user says "update buy groceries to buy organic groceries":
```
I found 2 tasks with "buy groceries":
1. ☐ Buy groceries (ID: 3)
2. ☐ Buy groceries for party (ID: 8)

Which one do you want to update, Laiqa? (say "update task 3" or "update task 8")
```

### 5. Update Completed Task
Allow updating completed tasks but notify:
```
✏️ Task updated, Laiqa!

Note: This task is marked as completed. Want to mark it as pending again?
```

---

## Integration Checklist

- [ ] MCP server has `database_query` tool available
- [ ] MCP server has `database_update` tool available
- [ ] Tasks table has `title`, `description`, and `updated_at` columns
- [ ] User authentication provides valid `user_id`
- [ ] Agent enforces user isolation (can only update own tasks)
- [ ] Task ownership verified before update
- [ ] Input validation enforced (length limits, required fields)
- [ ] XSS protection implemented (sanitize HTML)
- [ ] Appropriate indexes on `id` and `user_id` for performance
- [ ] Optimistic locking to prevent race conditions

---

## Security Considerations

1. **User Isolation**: Always filter by `user_id` in WHERE clause
2. **Ownership Verification**: Query task before update to verify ownership
3. **Input Validation**: Enforce length limits and sanitize input
4. **XSS Prevention**: Sanitize title and description to prevent script injection
5. **SQL Injection**: Use parameterized queries, validate task_id is numeric
6. **Audit Trail**: Log all updates with user_id, timestamp, and changed fields
7. **Rate Limiting**: Prevent spam updates

---

## Performance Notes

- **Query Optimization**: Use indexed fields (`id`, `user_id`)
- **Selective Updates**: Only update changed fields
- **Batch Operations**: Support updating multiple tasks efficiently
- **Caching**: Invalidate cache after successful update

---

## Optional Features

### 1. Change History
Track all changes to a task:
```javascript
// Insert into task_history table
await mcp.call('database_insert', {
  table: 'task_history',
  data: {
    task_id: task_id,
    user_id: user_id,
    field: 'title',
    old_value: originalTitle,
    new_value: title,
    changed_at: timestamp
  }
});
```

### 2. Undo Update
Allow reverting recent changes:
```
User: "Undo"
Agent: "Reverted task #3 title back to 'Buy groceries'"
```

### 3. Bulk Update
Update multiple tasks at once:
```
User: "Update tasks 1, 2, and 3 to mark as urgent"
Agent: "Added 'urgent' tag to 3 tasks successfully!"
```

### 4. Smart Suggestions
Suggest corrections:
```
Agent: "Did you mean: 'Buy groceries' → 'Buy organic groceries'?"
```

---

## Related Skills

- `list_tasks` - View all tasks
- `add_task` - Create new task
- `complete_task` - Mark task as done
- `delete_task` - Remove task
- `view_task_history` - See change history

---

## Summary for Laiqa Khan

This **update_task** skill provides:
- ✅ Flexible updates (title and/or description)
- ✅ Comprehensive validation (length, format, ownership)
- ✅ Friendly error messages personalized to you
- ✅ Before/after change comparisons
- ✅ Security (user isolation, input sanitization)
- ✅ Performance optimizations
- ✅ Optional features (change history, undo, bulk updates)

The skill ensures your Todo AI Chatbot agent can safely and efficiently update task details! 🚀
