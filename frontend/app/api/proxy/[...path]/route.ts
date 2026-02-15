import { NextResponse } from "next/server";
import { getSessionServer } from "@/lib/auth";

function isDevelopment() {
  return process.env.NODE_ENV !== 'production';
}

function generateMockChatResponse(body: string): { conversation_id: number; response: string; has_tools_executed: boolean; tool_results: never[]; message_id: null } {
  let userMessage = '';
  try {
    const parsed = JSON.parse(body);
    userMessage = (parsed.message || '').toLowerCase().trim();
  } catch { /* ignore parse errors */ }

  let response = '';
  const words = userMessage.split(/\s+/);
  const greetings = ['hello', 'hi', 'hey', 'salam', 'namaste', 'assalam'];
  const greetingPhrases = ['good morning', 'good afternoon', 'good evening'];
  const helpWords = ['help', 'madad', 'capabilities'];
  const helpPhrases = ['what can you do', 'kya kar sakte'];
  const addWords = ['add', 'create', 'banao', 'banana', 'naya'];
  const addPhrases = ['new task', 'add karo'];
  const listWords = ['show', 'list', 'view', 'dikhao', 'dikha', 'batao'];
  const listPhrases = ['mere task', 'my task', 'mera kaam'];
  const completeWords = ['complete', 'done', 'finish', 'khatam'];
  const completePhrases = ['ho gaya', 'mark done'];
  const deleteWords = ['delete', 'remove', 'hatao', 'nikalo', 'mita'];

  const matchesWord = (wordList: string[]) => words.some(w => wordList.includes(w));
  const matchesPhrase = (phraseList: string[]) => phraseList.some(p => userMessage.includes(p));

  if (matchesWord(greetings) || matchesPhrase(greetingPhrases)) {
    response = "Hello! I'm your AI task assistant. I can help you manage your tasks - add new ones, view your list, mark them complete, or delete them. What would you like to do?";
  } else if (matchesWord(helpWords) || matchesPhrase(helpPhrases)) {
    response = "I can help you with:\n\n- Add new tasks (e.g., 'add task buy groceries')\n- View your tasks (e.g., 'show my tasks')\n- Complete tasks (e.g., 'complete task 1')\n- Delete tasks (e.g., 'delete task 2')\n- Update tasks (e.g., 'update task 1 title')\n\nJust tell me what you need!";
  } else if (matchesWord(addWords) || matchesPhrase(addPhrases)) {
    const title = userMessage.replace(/add|create|new|task|banao|banana|karo|naya|please/gi, '').trim() || 'New Task';
    response = `I'd add the task "${title}" for you, but the backend server isn't running right now. Please start the backend server at localhost:8000 to enable task operations.`;
  } else if (matchesWord(listWords) || matchesPhrase(listPhrases)) {
    response = "I'd show your tasks, but the backend server isn't running. Please start the backend at localhost:8000 to view your tasks.";
  } else if (matchesWord(completeWords) || matchesPhrase(completePhrases)) {
    response = "I'd mark that task as complete, but the backend server isn't running. Please start the backend at localhost:8000.";
  } else if (matchesWord(deleteWords)) {
    response = "I'd delete that task, but the backend server isn't running. Please start the backend at localhost:8000.";
  } else {
    response = `I understand: "${userMessage || 'your message'}". I'm your task management assistant! I can add, view, complete, update, or delete tasks. What would you like to do?`;
  }

  return {
    conversation_id: 1,
    response,
    has_tools_executed: false,
    tool_results: [],
    message_id: null
  };
}

function baseUrl() {
  // First try API_BASE_URL (server-side env var)
  const url = process.env.API_BASE_URL;
  if (url) return url;
  
  // Fall back to NEXT_PUBLIC_API_BASE_URL (client-side env var, also available server-side)
  const publicUrl = process.env.NEXT_PUBLIC_API_BASE_URL;
  if (publicUrl) return publicUrl;
  
  return null;
}

async function handler(req: Request, ctx: { params: Promise<{ path: string[] }> }) {
  try {
    const { path } = await ctx.params;
    console.log(`[Proxy] DEBUG: Received path array:`, path);
    let requestBody = '';
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      requestBody = await req.text();
    }

    let transformedPath = `/${path.join("/")}`;
    console.log(`[Proxy] DEBUG: Initial transformedPath:`, transformedPath);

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
    // Handle conversation history endpoints (e.g., /1/conversations/123 -> /api/v1/1/conversations/123)
    else if (transformedPath.match(/^\/\d+\/conversations\/\d+$/)) {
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

    const headers: Record<string, string> = {
      Accept: "application/json",
      "Content-Type": "application/json",
    };

    const isPublicEndpoint = transformedPath.includes('/auth');
    if (!isPublicEndpoint) {
      const session = await getSessionServer();
      const token = session?.accessToken || (isDevelopment() ? "mock-token" : null);
      if (token) headers.Authorization = `Bearer ${token}`;
    }

    let res;
    const apiBaseUrl = baseUrl();
    
    if (!apiBaseUrl) {
      // In development, return mock data for task endpoints
      if (isDevelopment() && transformedPath.includes('/tasks')) {
        const mockTasks = [
          {
            id: 1,
            title: "Sample Task",
            description: "This is a sample task for testing",
            completed: false,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
            ownerId: 1,
            priority: "medium",
            dueDate: null,
          },
          {
            id: 2,
            title: "Another Sample Task",
            description: "This is another sample task",
            completed: false,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
            ownerId: 1,
            priority: "high",
            dueDate: new Date(Date.now() + 86400000).toISOString(),
          }
        ];
        return NextResponse.json({ items: mockTasks }, { status: 200 });
      }
      
      // In development, return mock response for conversation history when backend not configured
      if (isDevelopment() && transformedPath.includes('/conversations/')) {
        console.log(`[Proxy] Backend not configured, returning mock response for conversations: ${transformedPath}`);
        return NextResponse.json({
          conversation_id: 1,
          title: "New Chat",
          messages: []
        }, { status: 200 });
      }

      // In development, return intelligent mock response for chat endpoints when backend not configured
      if (isDevelopment() && transformedPath.includes('/chat')) {
        console.log(`[Proxy] Backend not configured, returning mock response for chat: ${transformedPath}`);
        return NextResponse.json(generateMockChatResponse(requestBody), { status: 200 });
      }
      
      return NextResponse.json({ error: "API backend not configured" }, { status: 503 });
    }
    
    try {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 5000);
      res = await fetch(`${apiBaseUrl}${transformedPath}`, {
        method: req.method,
        headers,
        body: req.method === "GET" || req.method === "HEAD" ? undefined : requestBody,
        signal: controller.signal,
      });
      clearTimeout(timeoutId);
      
      // Debug logging for chat endpoints
      if (transformedPath.includes('/chat')) {
        console.log(`[Proxy] Chat request to ${apiBaseUrl}${transformedPath} returned status ${res.status}`);
      }
    } catch (fetchError) {
      // In development, return mock data for task endpoints on network error
      if (isDevelopment() && transformedPath.includes('/tasks')) {
        console.log(`[Proxy] Network error, returning mock data for: ${transformedPath}`);
        const mockTasks = [
          {
            id: 1,
            title: "Sample Task",
            description: "This is a sample task for testing",
            completed: false,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
            ownerId: 1,
            priority: "medium",
            dueDate: null,
          },
          {
            id: 2,
            title: "Another Sample Task",
            description: "This is another sample task",
            completed: false,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString(),
            ownerId: 1,
            priority: "high",
            dueDate: new Date(Date.now() + 86400000).toISOString(),
          }
        ];
        return NextResponse.json({ items: mockTasks }, { status: 200 });
      }
      
      // For conversation history, return mock response on network error
      if (transformedPath.includes('/conversations/')) {
        console.log(`[Proxy] Network error, returning mock data for conversations: ${transformedPath}`);
        return NextResponse.json({
          conversation_id: 1,
          title: "New Chat",
          messages: []
        }, { status: 200 });
      }

      // For chat endpoints, return intelligent mock response
      if (transformedPath.includes('/chat')) {
        console.log(`[Proxy] Network error for chat endpoint, returning mock response for: ${transformedPath}`);
        return NextResponse.json(generateMockChatResponse(requestBody), { status: 200 });
      }
      
      throw new Error(`Failed to connect to backend: ${fetchError instanceof Error ? fetchError.message : String(fetchError)}`);
    }

    if (!res.ok) {
      const errorText = await res.text();
      let errorDetail = errorText;
      try {
        const errorJson = JSON.parse(errorText);
        errorDetail = errorJson.detail || errorJson.message || errorText;
      } catch {}
      
      // For chat endpoints, try to return a helpful error response
      if (transformedPath.includes('/chat')) {
        console.log(`[Proxy] Chat endpoint returned error ${res.status}: ${errorDetail}`);
        return NextResponse.json({
          conversation_id: 1,
          response: `I encountered an issue processing your request. Error: ${errorDetail}. But I'm still here to help! What would you like to do?`,
          has_tools_executed: false,
          tool_results: [],
          message_id: null
        }, { status: 200 });  // Return 200 so the frontend treats it as success
      }
      
      return NextResponse.json({ error: errorDetail }, { status: res.status });
    }

    // Handle successful response
    const contentType = res.headers.get("content-type") ?? "";
    if (contentType.includes("application/json")) {
      const json = await res.json().catch(() => null);
      return NextResponse.json(json, { status: res.status });
    }
    const text = await res.text();
    return new NextResponse(text, { status: res.status });
  } catch (error) {
    return NextResponse.json({
      message: "Proxy error occurred",
      error: error instanceof Error ? error.message : String(error)
    }, { status: 500 });
  }
}

export const GET = handler;
export const POST = handler;
export const PUT = handler;
export const PATCH = handler;
export const DELETE = handler;
