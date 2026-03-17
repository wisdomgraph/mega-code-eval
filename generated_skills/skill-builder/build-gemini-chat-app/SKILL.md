---
name: build-gemini-chat-app
description: Builds full-stack chat applications with a FastAPI (Python) backend and React (Vite) frontend that integrate the Google Gemini API for AI-powered conversations. Use when the user wants to create a chat app, chatbot, or conversational UI using Gemini, FastAPI, and React. Covers project scaffolding with uv and npm, streaming responses via SSE, and a polished chat interface.
---

# Building Gemini Chat Apps

Build a full-stack chat application with FastAPI backend, React frontend, and Gemini API integration.

## Prerequisites

- **uv** for Python dependency management
- **Node.js / npm** for React frontend
- A Google Gemini API key (set as `GEMINI_API_KEY` environment variable)

## Project Structure

```
project-name/
├── backend/
│   ├── pyproject.toml
│   ├── .env
│   ├── .python-version
│   └── src/
│       └── app/
│           ├── __init__.py
│           ├── main.py          # FastAPI app entry point
│           ├── config.py        # Settings and env vars
│           ├── routes/
│           │   └── chat.py      # Chat endpoint
│           └── services/
│               └── gemini.py    # Gemini API client
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── index.html
│   └── src/
│       ├── App.tsx
│       ├── main.tsx
│       ├── components/
│       │   ├── ChatWindow.tsx   # Main chat container
│       │   ├── MessageList.tsx  # Scrollable message list
│       │   ├── MessageBubble.tsx # Individual message
│       │   └── ChatInput.tsx    # Input with send button
│       ├── hooks/
│       │   └── useChat.ts      # Chat state and API calls
│       ├── types/
│       │   └── chat.ts         # TypeScript interfaces
│       └── styles/
│           └── chat.css        # Chat-specific styles
└── README.md
```

## Workflow

Copy this checklist and track progress:

```
Build Progress:
- [ ] Step 1: Scaffold backend with uv
- [ ] Step 2: Implement Gemini service and chat endpoint
- [ ] Step 3: Scaffold frontend with Vite + React
- [ ] Step 4: Build chat UI components
- [ ] Step 5: Connect frontend to backend
- [ ] Step 6: Test end-to-end
```

### Step 1: Scaffold Backend

```bash
mkdir -p backend && cd backend
uv init --name chat-backend
uv add fastapi "uvicorn[standard]" google-genai python-dotenv pydantic-settings
```

Create `.env` file:
```
GEMINI_API_KEY=your-key-here
```

See [./fastapi-gemini-backend.md](./fastapi-gemini-backend.md) for complete backend implementation patterns.

### Step 2: Implement Backend

Key implementation points:
- Use `google-genai` SDK (the official Google GenAI client)
- Stream responses using FastAPI's `StreamingResponse` with SSE
- Enable CORS for `http://localhost:5173` (Vite dev server)
- Maintain conversation history in memory (list of messages)
- Use Pydantic models for request/response validation

### Step 3: Scaffold Frontend

```bash
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

No additional dependencies needed — use native `fetch` with `ReadableStream` for SSE.

See [./react-chat-frontend.md](./react-chat-frontend.md) for complete frontend implementation patterns.

### Step 4: Build Chat UI

Key implementation points:
- `useChat` hook manages messages state, streaming, and API calls
- Parse SSE stream using `getReader()` on the response body
- Auto-scroll to bottom on new messages
- Show typing indicator while streaming
- Support Enter to send, Shift+Enter for newline

### Step 5: Connect and Configure

Vite proxy config in `vite.config.ts`:
```typescript
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```

### Step 6: Run and Test

Terminal 1 — Backend:
```bash
cd backend
uv run uvicorn src.app.main:app --reload --port 8000
```

Terminal 2 — Frontend:
```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` and test the chat.

## Key Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Python pkg manager | uv | Fast, user has it installed |
| Gemini SDK | google-genai | Official Google GenAI Python SDK |
| Streaming | SSE via StreamingResponse | Simple, works over HTTP, no WebSocket complexity |
| Frontend bundler | Vite | Fast HMR, great React support |
| State management | React hooks | Sufficient for chat state, no extra deps |
| Styling | Plain CSS | Minimal dependencies, easy to customize |

## Common Issues

- **CORS errors**: Ensure FastAPI CORS middleware allows `http://localhost:5173`
- **Stream not updating**: Make sure to flush/yield each SSE chunk properly
- **API key missing**: Check `.env` file exists and `python-dotenv` loads it
- **Port conflicts**: Backend on 8000, frontend on 5173 by default
