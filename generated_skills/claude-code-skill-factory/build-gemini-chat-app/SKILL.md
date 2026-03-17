---
name: build-gemini-chat-app
description: Scaffolds and guides a full-stack chat app with FastAPI backend, React frontend, and Gemini API integration using uv for Python dependency management
---

# Gemini Chat App Builder

This skill helps Python backend developers scaffold, configure, and wire up a production-ready chat application using FastAPI (with `uv`), React, and the Google Gemini API. It covers project structure best practices, environment management, real-time streaming via Server-Sent Events (SSE), and working code templates for every layer of the stack.

## Capabilities

- **Project scaffolding**: Generate a clean monorepo layout with `backend/` and `frontend/` separation
- **FastAPI setup with uv**: Bootstrap the backend using `uv init`, `uv add`, and `pyproject.toml`-based dependency management
- **Gemini API integration**: Wire up `google-generativeai` with streaming support and safe error handling
- **React frontend**: Scaffold a Vite + React chat UI with SSE-based streaming and proper state management
- **Environment variable management**: Generate `.env.example` files and validate secrets at startup
- **SSE streaming**: Implement real-time token-by-token streaming from Gemini to the browser
- **CORS and middleware**: Configure FastAPI CORS for local development and production
- **Code generation**: Produce runnable Python and TypeScript/JSX templates ready to paste or extend

## Input Requirements

Provide any combination of:
- A description of the chat feature you want (e.g., "multi-turn conversation with history")
- Specific Gemini model to use (default: `gemini-1.5-flash`)
- Preferred React styling approach (default: plain CSS; Tailwind supported)
- Any constraints (Python version, port numbers, deployment target)

Formats accepted:
- Plain text description
- JSON config (see `sample_input.json`)
- Bullet-point requirements

## Output Formats

The skill produces:
- **Directory tree**: Full annotated project layout
- **Python files**: `main.py`, `chat.py`, `config.py` ready for FastAPI
- **React files**: `App.jsx`, `ChatWindow.jsx`, `useChatStream.js` custom hook
- **Config files**: `.env.example`, `pyproject.toml` snippet, `vite.config.js`
- **Step-by-step commands**: Every `uv` and `npm` command needed to run the app

## How to Use

"Hey Claude, I just added the gemini-chat-app-builder skill. Scaffold a chat app with FastAPI and React using the Gemini API."

"Hey Claude, I just added the gemini-chat-app-builder skill. Generate the FastAPI streaming endpoint for Gemini and the React hook to consume it."

"Hey Claude, I just added the gemini-chat-app-builder skill. Show me the full project layout and the commands to get it running with uv."

## Scripts

- `scaffold_project.py`: Generates the full directory structure and all starter files programmatically
- `generate_backend.py`: Produces the FastAPI application code with Gemini streaming integration
- `generate_frontend.py`: Produces the React component and custom SSE hook code

## Best Practices

1. Store `GEMINI_API_KEY` in a `.env` file and never commit it; validate at startup with a clear error message
2. Use `uv` workspaces or a simple `pyproject.toml` at `backend/`; never mix `pip` and `uv` in the same project
3. Stream responses with SSE (`text/event-stream`) rather than WebSockets for simple chat — easier to debug and works with any HTTP client
4. Keep conversation history in React state and send the full `contents` array to Gemini on every request to maintain context
5. Set `CORS` origins explicitly — avoid `allow_origins=["*"]` in production
6. Separate Gemini client initialization into `config.py` so it is easy to swap models or add safety settings
7. Use `gemini-1.5-flash` for low latency during development; switch to `gemini-1.5-pro` for higher quality if needed

## Limitations

- Gemini API key must be obtained separately from Google AI Studio (https://aistudio.google.com)
- SSE streaming works in all modern browsers but not in Internet Explorer
- Multi-modal (image/file) input requires additional handling not covered by the base scaffold
- Production deployment (Docker, cloud run) requires additional configuration beyond this skill's scope
- Rate limits and token quotas are governed by your Gemini API tier
