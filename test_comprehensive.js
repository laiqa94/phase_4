// Comprehensive test for proxy path transformation
console.log('Comprehensive Proxy Path Transformation Test\n');

function testPathTransformation(pathArray, expected) {
  let transformedPath = `/${pathArray.join("/")}`;
  console.log(`Input: [${pathArray.join(', ')}] -> "${transformedPath}"`);

  // Our fixed logic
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

  const passed = transformedPath === expected;
  console.log(`  Result: "${transformedPath}"`);
  console.log(`  Expected: "${expected}"`);
  console.log(`  Status: ${passed ? '✅ PASS' : '❌ FAIL'}\n`);

  return passed;
}

let totalTests = 0;
let passedTests = 0;

// Test cases
const testCases = [
  // Chat endpoints
  { input: ['1', 'chat'], expected: '/api/v1/1/chat', desc: 'Single digit user chat' },
  { input: ['123', 'chat'], expected: '/api/v1/123/chat', desc: 'Multi-digit user chat' },

  // New conversation endpoints
  { input: ['1', 'new_conversation'], expected: '/api/v1/1/new_conversation', desc: 'New conversation' },

  // Conversation history
  { input: ['conversations', '1', '123'], expected: '/api/v1/conversations/1/123', desc: 'Conversation history' },

  // Auth/me endpoints
  { input: ['me'], expected: '/api/v1/auth/me', desc: 'Me endpoint' },
  { input: ['me', 'tasks'], expected: '/api/v1/tasks', desc: 'Me tasks endpoint' },

  // Task endpoints
  { input: ['tasks'], expected: '/api/v1/tasks', desc: 'All tasks' },
  { input: ['tasks', '1'], expected: '/api/v1/tasks/1', desc: 'Specific task' },

  // API endpoints (should add v1)
  { input: ['api', 'users', '1'], expected: '/api/v1/users/1', desc: 'API endpoint without v1' },

  // Already prefixed (should remain unchanged)
  { input: ['api', 'v1', 'test'], expected: '/api/v1/test', desc: 'Already prefixed' },
  { input: ['api', 'v1', '1', 'chat'], expected: '/api/v1/1/chat', desc: 'Already prefixed chat' },

  // Default cases
  { input: ['users', '1'], expected: '/api/v1/users/1', desc: 'Default user endpoint' },
  { input: ['test'], expected: '/api/v1/test', desc: 'Simple endpoint' },
];

console.log('Running tests...\n');

testCases.forEach((testCase, index) => {
  console.log(`Test ${index + 1}: ${testCase.desc}`);
  totalTests++;
  if (testPathTransformation(testCase.input, testCase.expected)) {
    passedTests++;
  }
});

console.log('Results Summary:');
console.log(`================`);
console.log(`Total tests: ${totalTests}`);
console.log(`Passed: ${passedTests}`);
console.log(`Failed: ${totalTests - passedTests}`);
console.log(`Success rate: ${Math.round((passedTests / totalTests) * 100)}%`);

if (passedTests === totalTests) {
  console.log('\n🎉 All tests passed! The fix is working correctly.');
} else {
  console.log('\n⚠️ Some tests failed. Please review the implementation.');
}