---
name: build-gemini-chat-app
description: >
  Scaffold a full-stack chat application with a FastAPI backend and a modern
  JavaScript frontend (React, Vue, or Svelte) that connects to an LLM API
  (Gemini, OpenAI, or Anthropic). Use this skill whenever the user wants to
  build a chat app, conversational UI, AI assistant interface, or multi-agent
  chat system — especially when they mention FastAPI, streaming responses, or
  connecting a frontend to an LLM. Trigger even if the user says something
  casual like "make me a chatbot" or "I want to talk to Gemini in a web app."
---

# FastAPI + LLM Chat App Scaffold

Build a production-ready chat application with streaming responses, multiple
specialized agents, and a polished dark-theme UI. The app uses `uv` for Python
dependency management and Vite for the frontend.

## When to use this skill

- User wants a chat app with a Python backend and JS frontend
- User wants to connect a web UI to Gemini, OpenAI, or another LLM
- User mentions FastAPI + React/Vue/Svelte + any LLM provider
- User wants a multi-agent chat system

## Quick overview

The app you'll build has:
- **Backend**: FastAPI with streaming endpoints, 4 specialized agents, and
  pluggable LLM services
- **Frontend**: React (default), Vue, or Svelte with Vite — dark theme, sidebar
  with agent tabs, conversation management, real-time streaming
- **LLM**: Gemini (default), with optional OpenAI/Anthropic support

## Step 1: Determine the stack

Ask the user (or infer from their message) which frontend framework and LLM
provider they want. Defaults:
- **Frontend**: React (no extra libraries — just React + Vite)
- **LLM**: Gemini via `google-genai`
- **Python env**: `uv`

If the user mentions a specific framework or provider, use that. If they just
say "chat app" without specifics, go with the defaults.

## Step 2: Scaffold the project

### Project structure

```
project-name/
├── pyproject.toml
├── backend/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, CORS, router mounts
│   ├── config.py         # env vars, model lists
│   ├── agents.py         # 4 specialized agents with system prompts
│   ├── models/
│   │   ├── __init__.py
│   │   ├── chat.py       # Message, ChatRequest
│   │   └── agents.py     # AgentInfo
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── chat.py       # POST /api/chat (streaming)
│   │   └── agents.py     # GET /api/agents
│   └── services/
│       ├── __init__.py
│       └── gemini.py     # (or openai.py, anthropic.py)
├── frontend/
│   ├── package.json
│   ├── index.html
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── index.css
│       ├── App.jsx
│       └── components/
│           ├── Sidebar.jsx
│           └── ChatInterface.jsx
└── .env                  # (user creates this with their API key)
```

### Backend setup

Read `references/backend.md` for the complete backend code patterns including:
- `pyproject.toml` with uv-compatible dependencies
- FastAPI app with CORS middleware
- Streaming chat endpoint
- Agent definitions and routing
- LLM service implementations (Gemini, OpenAI, Anthropic)

Key architectural decisions:
- Use `StreamingResponse` with `text/plain` for real-time token streaming
- Agents are dataclasses with `id`, `name`, `emoji`, and `system_prompt`
- The chat router dispatches to the right LLM service based on model name
- Keep the `.env` file inside `backend/` and load it in `config.py`

### Frontend setup

Read `references/frontend.md` for the complete frontend code patterns including:
- React app with Vite (or Vue/Svelte equivalents)
- Dark-themed CSS
- Sidebar with agent tabs and conversation list
- Chat interface with streaming display
- localStorage persistence

Key architectural decisions:
- Conversations are stored in localStorage, keyed by a constant
- Each conversation tracks its `agentId` and `model`
- Streaming reads the response body as chunks via `ReadableStream`
- The sidebar filters conversations by the active agent
- Agent tabs are laid out in a 2x2 grid

## Step 3: The 4 Agents

Every app built with this skill includes these 4 specialized agents. They
provide a good out-of-the-box experience and demonstrate the multi-agent
pattern:

1. **General** (💬) — General-purpose assistant. Its system prompt is aware of
   the other 3 agents and can suggest switching when relevant.
2. **Weekend Planner** (🏕️) — Fun activities, weekend ideas, trip planning.
3. **Nutrition Coach** (🥗) — Evidence-based health and diet advice.
4. **Food Expert** (🍽️) — Recipes, restaurants, cuisines, cooking techniques.

The General agent's system prompt should mention the other agents by name and
emoji so it can suggest them contextually. The other agents should stay focused
on their domain.

## Step 4: Create files and set up

After writing all the code:

1. Create the `.env` file with a placeholder:
   ```
   GEMINI_API_KEY=your-api-key-here
   ```

2. Initialize the Python project:
   ```bash
   uv sync
   ```

3. Install frontend dependencies:
   ```bash
   cd frontend && npm install
   ```

4. Tell the user how to run it:
   ```bash
   # Terminal 1 - Backend
   uv run uvicorn backend.main:app --reload

   # Terminal 2 - Frontend
   cd frontend && npm run dev
   ```

5. Remind them to paste their API key into `.env`

## Adapting to different stacks

### Different LLM providers

- **Gemini** (default): Use `google-genai` package. The chat session API
  (`client.chats.create`) handles history natively.
- **OpenAI**: Use `openai` package. Map the Gemini "model" role to "assistant"
  for compatibility. System prompts go as a system message.
- **Anthropic**: Use `anthropic` package. System prompts go in the `system`
  parameter, not as a message.

When multiple providers are supported, the config maintains separate model sets
and the chat router dispatches based on which set contains the requested model.

### Different frontend frameworks

The core patterns (streaming, localStorage, agent tabs) translate directly. For
Vue, use `ref()` and `onMounted()`. For Svelte, use `$state` and `onMount()`.
The CSS is framework-agnostic. Read `references/frontend.md` for React-specific
patterns; adapt the component structure for other frameworks.

## Common pitfalls to avoid

- Don't forget CORS — the FastAPI app needs `CORSMiddleware` allowing the Vite
  dev server origin (default `http://localhost:5173`)
- Don't use `async for` with the Gemini streaming API — it's synchronous. Use a
  regular `for` loop inside a generator function
- Don't hardcode API keys — always load from `.env`
- Make sure the frontend reads the stream correctly: use
  `response.body.getReader()` and `TextDecoder`, not `response.json()`
- The Gemini API uses "model" as the assistant role, not "assistant" — keep this
  consistent in the frontend message display
