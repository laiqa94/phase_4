// Test script to verify proxy path transformation fix
console.log('Testing proxy path transformations...\n');

// Simulate the original broken logic
function oldTransformPath(pathArray) {
  let transformedPath = `/${pathArray.join("/")}`;

  // Old broken logic
  if (transformedPath.match(/^\/\d+\/chat$/)) {
    transformedPath = transformedPath.replace(/^\/(\d+)\/chat$/, '/api/v1/$1/chat');
  }
  else if (!transformedPath.startsWith('/api/v1/')) {
    transformedPath = `/api/v1${transformedPath}`;
  }

  return transformedPath;
}

// New fixed logic
function newTransformPath(pathArray) {
  let transformedPath = `/${pathArray.join("/")}`;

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

// Test cases
const testCases = [
  ['1', 'chat'],           // Should become /api/v1/1/chat
  ['2', 'chat'],           // Should become /api/v1/2/chat
  ['1', 'new_conversation'], // Should become /api/v1/1/new_conversation
  ['conversations', '1', '123'], // Should become /api/v1/conversations/1/123
  ['me'],                  // Should become /api/v1/auth/me
  ['tasks'],               // Should become /api/v1/tasks
  ['tasks', '1'],          // Should become /api/v1/tasks/1
  ['api', 'v1', 'test'],   // Should become /api/v1/test (already has prefix)
];

console.log('Test Results:');
console.log('=============');

testCases.forEach((testCase, index) => {
  const oldResult = oldTransformPath(testCase);
  const newResult = newTransformPath(testCase);

  console.log(`Test ${index + 1}: [${testCase.join(', ')}]`);
  console.log(`  Old (broken): ${oldResult}`);
  console.log(`  New (fixed):  ${newResult}`);
  console.log(`  Fixed: ${oldResult !== newResult && newResult.includes('/api/v1/') && !newResult.includes('/api/v1/api/v1/') ? '✓' : '✗'}`);
  console.log('');
});

// Specific test for the reported issue
console.log('Specific Issue Test:');
console.log('===================');
const issueCase = ['1', 'chat'];
const oldIssueResult = oldTransformPath(issueCase);
const newIssueResult = newTransformPath(issueCase);

console.log(`Input: [${issueCase.join(', ')}]`);
console.log(`Old result: ${oldIssueResult} (contains duplicate prefix: ${oldIssueResult.includes('/api/v1/api/v1/') ? 'YES' : 'NO'})`);
console.log(`New result: ${newIssueResult} (contains duplicate prefix: ${newIssueResult.includes('/api/v1/api/v1/') ? 'YES' : 'NO'})`);
console.log(`Issue fixed: ${!newIssueResult.includes('/api/v1/api/v1/') ? '✓ YES' : '✗ NO'}`);

console.log('\nDone!');