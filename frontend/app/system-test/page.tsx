'use client';

import { useEffect, useState } from 'react';

interface TestResult {
  name: string;
  status: 'pending' | 'success' | 'error';
  message: string;
  details?: any;
}

export default function SystemTest() {
  const [results, setResults] = useState<TestResult[]>([
    { name: 'Frontend Server', status: 'pending', message: 'Checking...' },
    { name: 'Backend Connection', status: 'pending', message: 'Checking...' },
    { name: 'Proxy Route', status: 'pending', message: 'Checking...' },
    { name: 'Chat API', status: 'pending', message: 'Checking...' },
    { name: 'localStorage', status: 'pending', message: 'Checking...' },
    { name: 'Chatbot Component', status: 'pending', message: 'Checking...' },
  ]);

  useEffect(() => {
    const runTests = async () => {
      const newResults = [...results];

      // Test 1: Frontend Server
      newResults[0] = { name: 'Frontend Server', status: 'success', message: 'Frontend is running' };
      setResults([...newResults]);

      // Test 2: Backend Connection
      try {
        const response = await fetch('http://localhost:8000/test', { 
          method: 'GET',
          headers: { 'Accept': 'application/json' }
        });
        if (response.ok) {
          newResults[1] = { name: 'Backend Connection', status: 'success', message: 'Backend is responding', details: await response.json() };
        } else {
          newResults[1] = { name: 'Backend Connection', status: 'error', message: `Status ${response.status}` };
        }
      } catch (error) {
        newResults[1] = { name: 'Backend Connection', status: 'error', message: 'Cannot connect to http://localhost:8000' };
      }
      setResults([...newResults]);

      // Test 3: Proxy Route
      try {
        const response = await fetch('/api/proxy/test', { method: 'GET' });
        if (response.ok) {
          newResults[2] = { name: 'Proxy Route', status: 'success', message: 'Proxy route is working' };
        } else {
          newResults[2] = { name: 'Proxy Route', status: 'error', message: `Status ${response.status}` };
        }
      } catch (error) {
        newResults[2] = { name: 'Proxy Route', status: 'error', message: error instanceof Error ? error.message : 'Failed' };
      }
      setResults([...newResults]);

      // Test 4: Chat API
      try {
        const response = await fetch('/api/proxy/1/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: 'test' })
        });
        if (response.ok) {
          const data = await response.json();
          newResults[3] = { 
            name: 'Chat API', 
            status: 'success', 
            message: 'Chat API is responding', 
            details: { response: data.response?.substring(0, 100) + '...' } 
          };
        } else {
          newResults[3] = { name: 'Chat API', status: 'error', message: `Status ${response.status}` };
        }
      } catch (error) {
        newResults[3] = { name: 'Chat API', status: 'error', message: error instanceof Error ? error.message : 'Failed' };
      }
      setResults([...newResults]);

      // Test 5: localStorage
      try {
        localStorage.setItem('test-key', 'test-value');
        const value = localStorage.getItem('test-key');
        if (value === 'test-value') {
          newResults[4] = { name: 'localStorage', status: 'success', message: 'localStorage is working' };
        } else {
          newResults[4] = { name: 'localStorage', status: 'error', message: 'localStorage failed' };
        }
        localStorage.removeItem('test-key');
      } catch (error) {
        newResults[4] = { name: 'localStorage', status: 'error', message: error instanceof Error ? error.message : 'Failed' };
      }
      setResults([...newResults]);

      // Test 6: Chatbot Component Render
      const chatbot = document.querySelector('[data-testid="chatbot-widget"]');
      if (chatbot) {
        newResults[5] = { name: 'Chatbot Component', status: 'success', message: 'Chatbot widget is rendered' };
      } else {
        newResults[5] = { name: 'Chatbot Component', status: 'error', message: 'Chatbot widget not found on page' };
      }
      setResults([...newResults]);
    };

    runTests();
  }, []);

  return (
    <div className="p-8 max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">System Diagnostics</h1>
      
      <div className="space-y-3">
        {results.map((result, index) => (
          <div
            key={index}
            className={`p-4 rounded-lg border-2 ${
              result.status === 'success'
                ? 'border-green-500 bg-green-50'
                : result.status === 'error'
                ? 'border-red-500 bg-red-50'
                : 'border-blue-500 bg-blue-50'
            }`}
          >
            <div className="flex items-center gap-2">
              <span className="text-2xl">
                {result.status === 'success' ? '✅' : result.status === 'error' ? '❌' : '⏳'}
              </span>
              <div className="flex-1">
                <div className="font-bold">{result.name}</div>
                <div className="text-sm text-gray-700">{result.message}</div>
                {result.details && (
                  <pre className="mt-2 text-xs bg-gray-100 p-2 rounded overflow-auto">
                    {JSON.stringify(result.details, null, 2)}
                  </pre>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8 p-4 bg-gray-100 rounded-lg">
        <h2 className="font-bold mb-2">Instructions:</h2>
        <ol className="text-sm space-y-1">
          <li>1. Go to <a href="/login" className="text-blue-600 underline">/login</a> and log in with any email/password</li>
          <li>2. After logging in, you'll be redirected to the dashboard</li>
          <li>3. Look for the chat button in the bottom-right corner (blue gradient button wit chat icon)</li>
          <li>4. Click the button to open the chatbot</li>
          <li>5. Type a message and click send</li>
          <li>6. The chatbot should respond</li>
        </ol>
      </div>
    </div>
  );
}
