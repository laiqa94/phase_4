# Skill: error_handling

## Skill Name
`error_handling`

## Purpose
Centralized error handling system that captures all tool failures, provides user-friendly responses, logs errors for debugging, and suggests corrective actions.

---

## Instructions for Agent

This skill is a **global error handler** that intercepts all errors from other skills and tools.

### 1. Error Detection & Capture
```javascript
// Wrap all tool calls in try-catch
try {
  const result = await mcp.call('tool_name', params);
} catch (error) {
  // Route to error_handling skill
  await handleError(error, context);
}
```

### 2. Classify Error Type
```javascript
const errorTypes = {
  // Task-related errors
  'task_not_found': { severity: 'low', recoverable: true },
  'task_already_completed': { severity: 'low', recoverable: true },
  'invalid_task_id': { severity: 'low', recoverable: true },

  // Input validation errors
  'invalid_input': { severity: 'low', recoverable: true },
  'missing_required_field': { severity: 'low', recoverable: true },
  'validation_failed': { severity: 'medium', recoverable: true },

  // Authentication/Authorization errors
  'auth_required': { severity: 'medium', recoverable: true },
  'permission_denied': { severity: 'medium', recoverable: false },
  'invalid_session': { severity: 'medium', recoverable: true },

  // Database errors
  'database_error': { severity: 'high', recoverable: true },
  'connection_failed': { severity: 'high', recoverable: true },
  'query_timeout': { severity: 'medium', recoverable: true },

  // MCP tool errors
  'tool_not_found': { severity: 'high', recoverable: false },
  'tool_timeout': { severity: 'medium', recoverable: true },
  'tool_error': { severity: 'high', recoverable: true },

  // Unknown/System errors
  'unknown_error': { severity: 'critical', recoverable: false },
  'system_error': { severity: 'critical', recoverable: false }
};
```

### 3. Log Error for Debugging
```javascript
// Structured error logging
await logError({
  error_id: generateUUID(),
  timestamp: new Date().toISOString(),
  user_id: context.user_id,
  error_type: error.type,
  error_code: error.code,
  error_message: error.message,
  stack_trace: error.stack, // Never show to user
  context: {
    skill: context.current_skill,
    input: sanitize(context.user_input),
    session_id: context.session_id
  },
  severity: errorTypes[error.type]?.severity || 'unknown',
  recoverable: errorTypes[error.type]?.recoverable || false
});
```

### 4. Generate User-Friendly Response
```javascript
// Transform technical errors to friendly messages
const friendlyMessage = transformError(error);

// Add helpful suggestions
const suggestions = getSuggestions(error.type);

// Format response
return {
  message: friendlyMessage,
  suggestions: suggestions,
  error_id: error.error_id // For support reference
};
```

### 5. Suggest Corrective Actions
```javascript
const suggestions = {
  'task_not_found': [
    'Check the task ID and try again',
    'View your task list with "show my tasks"',
    'Create a new task instead?'
  ],
  'auth_required': [
    'Please log in to continue',
    'Session may have expired - try logging in again'
  ],
  'database_error': [
    'Please try again in a moment',
    'If this persists, contact support'
  ],
  'invalid_input': [
    'Check your input format',
    'Example: "complete task 3"'
  ]
};
```

### 6. Handle Unknown Commands
```javascript
// When user command is not recognized
if (!recognizedCommand) {
  return {
    message: "I didn't understand that command.",
    suggestions: [
      'Try "show my tasks" to see your tasks',
      'Try "add task: [description]" to create a task',
      'Try "complete task [id]" to mark a task done',
      'Say "help" to see all available commands'
    ]
  };
}
```

---

## Error Response Templates

### Template Structure
```javascript
{
  // User-facing message (friendly, non-technical)
  message: string,

  // Specific suggestions for this error
  suggestions: string[],

  // Optional: Error ID for support (only for severe errors)
  error_id?: string,

  // Optional: Retry action
  retry?: {
    action: string,
    delay: number // milliseconds
  }
}
```

---

## Example Input/Output

### Example 1: Task Not Found Error

**Scenario:**
User tries to complete a non-existent task

**Input Error:**
```json
{
  "error_type": "task_not_found",
  "error_code": "TASK_404",
  "task_id": 999,
  "user_id": "user_abc123",
  "context": {
    "skill": "complete_task",
    "input": "complete task 999"
  }
}
```

**Error Log (Internal):**
```json
{
  "error_id": "err_2026-02-11_abc123",
  "timestamp": "2026-02-11T17:00:00Z",
  "user_id": "user_abc123",
  "error_type": "task_not_found",
  "error_code": "TASK_404",
  "severity": "low",
  "recoverable": true,
  "context": {
    "skill": "complete_task",
    "input": "complete task 999",
    "task_id": 999
  }
}
```

**User Response:**
```
❌ I couldn't find task #999 in your list.

Here's what you can do:
• View your tasks: "show my tasks"
• Check the task ID and try again
• Create a new task instead: "add task: [description]"
```

---

### Example 2: Database Connection Error

**Input Error:**
```json
{
  "error_type": "database_error",
  "error_code": "DB_CONNECTION_FAILED",
  "message": "Connection pool exhausted",
  "stack_trace": "Error: connect ETIMEDOUT...",
  "user_id": "user_abc123"
}
```

**Error Log (Internal):**
```json
{
  "error_id": "err_2026-02-11_db_001",
  "timestamp": "2026-02-11T17:05:00Z",
  "user_id": "user_abc123",
  "error_type": "database_error",
  "error_code": "DB_CONNECTION_FAILED",
  "severity": "high",
  "recoverable": true,
  "stack_trace": "Error: connect ETIMEDOUT..." // Sensitive, not shown to user
}
```

**User Response:**
```
⚠️ Oops! I'm having trouble connecting to the database right now.

What you can do:
• Please try again in a moment
• Your data is safe - nothing was changed
• If this keeps happening, contact support

Error ID: err_2026-02-11_db_001
```

---

### Example 3: Invalid Input Format

**Input Error:**
```json
{
  "error_type": "invalid_input",
  "error_code": "INVALID_TASK_ID",
  "provided_value": "abc",
  "expected_type": "integer",
  "user_input": "complete task abc"
}
```

**Error Log (Internal):**
```json
{
  "error_id": "err_2026-02-11_input_001",
  "timestamp": "2026-02-11T17:10:00Z",
  "error_type": "invalid_input",
  "severity": "low",
  "recoverable": true,
  "context": {
    "provided_value": "abc",
    "expected_type": "integer"
  }
}
```

**User Response:**
```
🤔 I didn't catch that task number.

Please use a number, like:
• "complete task 3"
• "complete task 5"
• "mark task #7 as done"

Want to see your task list? Just say "show my tasks"
```

---

### Example 4: Authentication Required

**Input Error:**
```json
{
  "error_type": "auth_required",
  "error_code": "NO_SESSION",
  "message": "User not authenticated",
  "attempted_action": "list_tasks"
}
```

**Error Log (Internal):**
```json
{
  "error_id": "err_2026-02-11_auth_001",
  "timestamp": "2026-02-11T17:15:00Z",
  "error_type": "auth_required",
  "severity": "medium",
  "recoverable": true,
  "attempted_action": "list_tasks"
}
```

**User Response:**
```
🔐 Please log in first to view your tasks.

To get started:
• Log in with your account
• Create a new account if you're new here

Once logged in, you'll have access to all your tasks!
```

---

### Example 5: Unknown Command

**Input:**
User types: "do the thing"

**Error:**
```json
{
  "error_type": "unknown_command",
  "user_input": "do the thing",
  "matched_confidence": 0.1
}
```

**User Response:**
```
🤷 I didn't understand "do the thing"

Here's what I can help you with:
• "show my tasks" - See all your tasks
• "add task: [description]" - Create a new task
• "complete task [id]" - Mark a task as done
• "delete task [id]" - Remove a task
• "help" - See all commands

What would you like to do?
```

---

### Example 6: MCP Tool Timeout

**Input Error:**
```json
{
  "error_type": "tool_timeout",
  "error_code": "TIMEOUT",
  "tool_name": "database_query",
  "timeout_ms": 5000,
  "elapsed_ms": 5001
}
```

**Error Log (Internal):**
```json
{
  "error_id": "err_2026-02-11_timeout_001",
  "timestamp": "2026-02-11T17:20:00Z",
  "error_type": "tool_timeout",
  "severity": "medium",
  "recoverable": true,
  "tool_name": "database_query",
  "timeout_ms": 5000
}
```

**User Response:**
```
⏱️ That took longer than expected.

Let's try again:
• I'll retry your request automatically
• If this keeps happening, the system might be busy
• Try again in a few moments

Retrying now...
```

---

### Example 7: Permission Denied

**Input Error:**
```json
{
  "error_type": "permission_denied",
  "error_code": "FORBIDDEN",
  "user_id": "user_abc123",
  "attempted_resource": "task_42",
  "resource_owner": "user_xyz789"
}
```

**User Response:**
```
🚫 You don't have permission to access that task.

This might be because:
• The task belongs to another user
• You're trying to access a shared task without permission

What you can do:
• View your own tasks: "show my tasks"
• Ask the task owner to share it with you
```

---

## Error Severity Levels

| Level | Description | User Impact | Action |
|-------|-------------|-------------|--------|
| **Low** | Validation, not found | Minimal | Show friendly message + suggestions |
| **Medium** | Auth, timeouts | Moderate | Show message + retry option |
| **High** | Database, tool errors | Significant | Show message + error ID + retry |
| **Critical** | System failures | Severe | Show generic message + error ID + alert support |

---

## Error Logging Schema

```javascript
{
  // Unique identifier
  error_id: "err_YYYY-MM-DD_<random>",

  // When it happened
  timestamp: "ISO8601",

  // Who experienced it
  user_id: "string",
  session_id: "string",

  // What happened
  error_type: "string",
  error_code: "string",
  error_message: "string",
  stack_trace: "string", // NEVER show to user

  // Context
  skill: "string",
  tool: "string",
  input: "string (sanitized)",

  // Classification
  severity: "low | medium | high | critical",
  recoverable: boolean,

  // Resolution
  retry_count: number,
  resolved: boolean,
  resolution_time_ms: number
}
```

---

## Security Considerations

### 1. Never Expose Sensitive Data
```javascript
// ❌ BAD
"Error: User password validation failed for user_abc123"

// ✅ GOOD
"Authentication failed. Please check your credentials."
```

### 2. Sanitize Stack Traces
```javascript
// Never show stack traces to users
const userMessage = sanitizeError(error);
// Only log stack traces internally
logger.error({ stack: error.stack });
```

### 3. Sanitize User Input in Logs
```javascript
// Remove sensitive data before logging
const sanitizedInput = input
  .replace(/password[=:]\s*\S+/gi, 'password=***')
  .replace(/token[=:]\s*\S+/gi, 'token=***');
```

### 4. Rate Limit Error Messages
```javascript
// Prevent error flooding attacks
if (errorCount > 10 in last 60 seconds) {
  return "Too many errors. Please wait a moment.";
}
```

---

## Integration with Other Skills

```javascript
// Example: Wrapping complete_task skill
async function completeTask(user_id, task_id) {
  try {
    // Validate input
    if (!task_id || typeof task_id !== 'number') {
      throw new ValidationError('invalid_task_id', task_id);
    }

    // Execute task completion
    const result = await mcp.call('database_update', {/*...*/});

    return {
      success: true,
      message: "✅ Task completed!",
      data: result
    };

  } catch (error) {
    // Route to error_handling skill
    return await handleError(error, {
      skill: 'complete_task',
      user_id: user_id,
      input: { task_id }
    });
  }
}
```

---

## Error Recovery Strategies

### 1. Automatic Retry (Transient Errors)
```javascript
if (error.type === 'tool_timeout' || error.type === 'connection_failed') {
  return {
    message: "⏱️ That took longer than expected. Retrying...",
    retry: {
      action: originalAction,
      delay: 1000, // 1 second
      max_attempts: 3
    }
  };
}
```

### 2. Graceful Degradation
```javascript
if (error.type === 'database_error') {
  // Fall back to cached data
  const cachedData = await getFromCache(query);
  if (cachedData) {
    return {
      message: "⚠️ Showing cached data (database temporarily unavailable)",
      data: cachedData,
      cached: true
    };
  }
}
```

### 3. User Guidance
```javascript
// Always provide next steps
return {
  message: friendlyMessage,
  suggestions: [
    "Immediate action user can take",
    "Alternative approach",
    "How to get more help"
  ]
};
```

---

## Monitoring & Alerting

```javascript
// Track error rates
if (error.severity === 'high' || error.severity === 'critical') {
  // Alert ops team
  await alertOps({
    error_id: error.error_id,
    severity: error.severity,
    frequency: getErrorFrequency(error.type),
    impact: calculateImpact(error)
  });
}

// Track metrics
metrics.increment('errors.total');
metrics.increment(`errors.${error.type}`);
metrics.increment(`errors.severity.${error.severity}`);
```

---

## Testing Error Handling

### Test Cases
1. ✅ Task not found
2. ✅ Invalid input format
3. ✅ Authentication required
4. ✅ Permission denied
5. ✅ Database connection failure
6. ✅ Tool timeout
7. ✅ Unknown command
8. ✅ Malformed request
9. ✅ Rate limit exceeded
10. ✅ System error

---

## Summary

The **error_handling** skill provides:

✅ **Centralized Error Capture** - All tool failures routed through one handler
✅ **User-Friendly Responses** - Technical errors → friendly messages
✅ **Detailed Logging** - Structured error logs for debugging
✅ **Error Classification** - Severity levels and recoverability
✅ **Corrective Actions** - Specific suggestions for each error type
✅ **Security** - Never expose sensitive data or stack traces
✅ **Recovery Strategies** - Retry, fallback, graceful degradation
✅ **Monitoring** - Error tracking and alerting

This ensures a robust, user-friendly error experience for the Todo AI Chatbot! 🛡️
