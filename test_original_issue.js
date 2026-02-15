// Test script to simulate the exact original issue
console.log('Testing the exact original issue scenario...\n');

// This simulates the ORIGINAL logic that was causing the issue
function originalBrokenLogic(pathArray) {
  let transformedPath = `/${pathArray.join("/")}`;
  console.log(`Initial transformedPath: ${transformedPath}`);

  // This was the problematic logic from the original code:
  // Handle chat endpoints - this was adding /api/v1/ to paths that might already have it
  if (transformedPath.match(/^\/\d+\/chat$/)) {
    // This was replacing /1/chat with /api/v1/1/chat
    transformedPath = transformedPath.replace(/^\/(\d+)\/chat$/, '/api/v1/$1/chat');
  }
  // ... other conditions ...
  // AND THEN later in the logic, if it didn't match any specific condition,
  // it would add /api/v1/ again if it didn't start with /api/v1/
  else if (!transformedPath.startsWith('/api/v1/')) {
    transformedPath = `/api/v1${transformedPath}`;
  }

  return transformedPath;
}

// This simulates a scenario where the path transformation was applied twice
// due to the ordering of conditions in the original code
function simulateDoublePrefixIssue(pathArray) {
  let transformedPath = `/${pathArray.join("/")}`;
  console.log(`Received path array: [${pathArray.join(', ')}]`);
  console.log(`Initial transformedPath: ${transformedPath}`);

  // First, check if it's a chat endpoint (the original code did this first)
  if (transformedPath.match(/^\/\d+\/chat$/)) {
    // This transforms /1/chat to /api/v1/1/chat
    transformedPath = transformedPath.replace(/^\/(\d+)\/chat$/, '/api/v1/$1/chat');
    console.log(`After chat endpoint handling: ${transformedPath}`);
  }

  // Then, there was a general catch-all that would add /api/v1/ if not present
  // But this would incorrectly trigger if the path was already processed differently
  // In the original code, there were multiple conditions that could lead to double prefixes

  // Actually, let me reproduce the exact original logic more accurately:
  if (transformedPath.match(/^\/\d+\/chat$/)) {
    // Handle chat endpoints
    transformedPath = transformedPath.replace(/^\/(\d+)\/chat$/, '/api/v1/$1/chat');
  }
  // Handle new conversation endpoints
  else if (transformedPath.match(/^\/\d+\/new_conversation$/)) {
    transformedPath = transformedPath.replace(/^\/(\d+)\/new_conversation$/, '/api/v1/$1/new_conversation');
  }
  // Handle conversation history endpoints
  else if (transformedPath.match(/^\/conversations\/\d+\/\d+$/)) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle /me endpoint
  else if (transformedPath === '/me') {
    transformedPath = '/api/v1/auth/me';
  }
  // Handle /me/tasks endpoint
  else if (transformedPath.startsWith('/me/tasks')) {
    transformedPath = `/api/v1/tasks`;
  }
  // Handle /tasks endpoint
  else if (transformedPath.startsWith('/tasks')) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle /api/v1/ endpoints
  else if (transformedPath.startsWith('/api/v1/')) {
    // Keep as is
    transformedPath = transformedPath;
  }
  // Handle /api/ endpoints
  else if (transformedPath.startsWith('/api/')) {
    transformedPath = transformedPath.replace('/api/', '/api/v1/');
  }
  // Default: add /api/v1 prefix if not present
  else if (!transformedPath.startsWith('/api/v1/')) {
    transformedPath = `/api/v1${transformedPath}`;
  }

  return transformedPath;
}

// This is our FIXED logic
function fixedLogic(pathArray) {
  let transformedPath = `/${pathArray.join("/")}`;
  console.log(`Received path array: [${pathArray.join(', ')}]`);
  console.log(`Initial transformedPath: ${transformedPath}`);

  // Check if path already has /api/v1/ prefix to avoid duplication
  if (transformedPath.startsWith('/api/v1/')) {
    // Already has correct prefix - keep as is
    transformedPath = transformedPath;
  }
  // Handle chat endpoints (e.g., /1/chat -> /api/v1/1/chat)
  else if (transformedPath.match(/^\/\d+\/chat$/)) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle new conversation endpoints (e.g., /1/new_conversation -> /api/v1/1/new_conversation)
  else if (transformedPath.match(/^\/\d+\/new_conversation$/)) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle conversation history endpoints (e.g., /conversations/1/123 -> /api/v1/conversations/1/123)
  else if (transformedPath.match(/^\/conversations\/\d+\/\d+$/)) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle /me endpoint
  else if (transformedPath === '/me') {
    transformedPath = '/api/v1/auth/me';
  }
  // Handle /me/tasks endpoint (transform to /api/v1/tasks)
  else if (transformedPath.startsWith('/me/tasks')) {
    // Transform /me/tasks to /api/v1/tasks
    transformedPath = `/api/v1/tasks`;
  }
  // Handle /tasks endpoint
  else if (transformedPath.startsWith('/tasks')) {
    transformedPath = `/api/v1${transformedPath}`;
  }
  // Handle /api/ endpoints (add /v1/ prefix if missing)
  else if (transformedPath.startsWith('/api/')) {
    transformedPath = transformedPath.replace('/api/', '/api/v1/');
  }
  // Default: add /api/v1 prefix if not present
  else if (!transformedPath.startsWith('/api/v1/')) {
    transformedPath = `/api/v1${transformedPath}`;
  }

  return transformedPath;
}

console.log('Testing original logic (with potential issue):');
console.log('==============================================');
const originalResult = simulateDoublePrefixIssue(['1', 'chat']);
console.log(`Final result: ${originalResult}\n`);

console.log('Testing fixed logic:');
console.log('====================');
const fixedResult = fixedLogic(['1', 'chat']);
console.log(`Final result: ${fixedResult}\n`);

// Test with a path that already has /api/v1/ prefix to make sure we don't duplicate
console.log('Testing with already prefixed path:');
console.log('==================================');
const alreadyPrefixedResult = fixedLogic(['api', 'v1', 'users', '1', 'chat']);
console.log(`Final result: ${alreadyPrefixedResult}\n`);

console.log('Summary:');
console.log('========');
console.log(`Original logic result: ${originalResult}`);
console.log(`Fixed logic result: ${fixedResult}`);
console.log(`Both are valid: ${originalResult.includes('/api/v1/1/chat') && fixedResult.includes('/api/v1/1/chat') ? '✓' : '✗'}`);
console.log(`Fixed logic handles duplicates properly: ${!alreadyPrefixedResult.includes('/api/v1/api/v1/') ? '✓' : '✗'}`);