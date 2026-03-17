"""
scaffold_project.py

Generates the full monorepo directory structure and all starter files
for the Gemini Chat App (FastAPI backend + React frontend).

Run this script from the directory where you want the project created:
    python scaffold_project.py --name my-chat-app
"""

import os
import argparse
from pathlib import Path


# ---------------------------------------------------------------------------
# File content templates
# ---------------------------------------------------------------------------

BACKEND_PYPROJECT = """\
[project]
name = "{project_name}-backend"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.111.0",
    "uvicorn[standard]>=0.29.0",
    "google-generativeai>=0.7.0",
    "python-dotenv>=1.0.0",
    "sse-starlette>=2.1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
"""

BACKEND_ENV_EXAMPLE = """\
# Copy this file to .env and fill in your values.
# Never commit .env to version control.

GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
ALLOWED_ORIGINS=http://localhost:5173
"""

BACKEND_CONFIG = """\
\"\"\"
config.py

Loads environment variables and initialises the Gemini client.
Import `settings` and `gemini_model` from this module everywhere else.
\"\"\"

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL: str = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
ALLOWED_ORIGINS: list[str] = os.environ.get(
    "ALLOWED_ORIGINS", "http://localhost:5173"
).split(",")

# ---------------------------------------------------------------------------
# Validate required secrets at startup
# ---------------------------------------------------------------------------

if not GEMINI_API_KEY:
    raise EnvironmentError(
        "GEMINI_API_KEY is not set. "
        "Create a .env file based on .env.example and add your key."
    )

genai.configure(api_key=GEMINI_API_KEY)

# Shared model instance — re-used across requests
gemini_model = genai.GenerativeModel(model_name=GEMINI_MODEL)
"""

BACKEND_CHAT = """\
\"\"\"
chat.py

Business logic for the chat feature.
Handles conversation history and streams Gemini responses as SSE events.
\"\"\"

from typing import AsyncGenerator
from sse_starlette.sse import ServerSentEvent
from config import gemini_model


async def stream_gemini_response(
    history: list[dict],
    user_message: str,
) -> AsyncGenerator[ServerSentEvent, None]:
    \"\"\"
    Append the new user message to history, call Gemini with streaming,
    and yield each token as an SSE event.

    Args:
        history: List of previous turns in Gemini `contents` format.
                 Each item is {"role": "user"|"model", "parts": ["text"]}
        user_message: The latest message from the user.

    Yields:
        ServerSentEvent with delta text or a [DONE] sentinel.
    \"\"\"
    contents = history + [{"role": "user", "parts": [user_message]}]

    try:
        response = await gemini_model.generate_content_async(
            contents,
            stream=True,
        )
        async for chunk in response:
            if chunk.text:
                yield ServerSentEvent(data=chunk.text)

        # Signal the client that the stream is complete
        yield ServerSentEvent(data="[DONE]")

    except Exception as exc:  # noqa: BLE001
        yield ServerSentEvent(data=f"[ERROR] {exc}")
"""

BACKEND_MAIN = """\
\"\"\"
main.py

FastAPI application entry point.
Exposes a single POST /chat/stream endpoint that streams Gemini replies via SSE.
\"\"\"

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from config import ALLOWED_ORIGINS
from chat import stream_gemini_response

app = FastAPI(title="Gemini Chat API")

# ---------------------------------------------------------------------------
# CORS — allow the React dev server to call this API
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request / response models
# ---------------------------------------------------------------------------

class ChatTurn(BaseModel):
    role: str          # "user" or "model"
    parts: list[str]   # list of text parts


class ChatRequest(BaseModel):
    history: list[ChatTurn] = []
    message: str


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health")
async def health() -> dict:
    \"\"\"Simple health check.\"\"\"
    return {"status": "ok"}


@app.post("/chat/stream")
async def chat_stream(body: ChatRequest) -> EventSourceResponse:
    \"\"\"
    Stream a Gemini reply for the given message and conversation history.

    The client should read the response as text/event-stream and accumulate
    token chunks until it receives the [DONE] sentinel.
    \"\"\"
    history = [turn.model_dump() for turn in body.history]

    return EventSourceResponse(
        stream_gemini_response(history, body.message)
    )
"""

VITE_CONFIG = """\
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Proxy /api calls to the FastAPI backend during development
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\\/api/, ''),
      },
    },
  },
})
"""

FRONTEND_USE_CHAT_STREAM = """\
// useChatStream.js
// Custom React hook that POSTs a message to the FastAPI SSE endpoint
// and streams the response token-by-token into component state.

import { useState, useRef } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

/**
 * @typedef {{ role: 'user' | 'model', parts: string[] }} ChatTurn
 */

export function useChatStream() {
  const [messages, setMessages] = useState(/** @type {ChatTurn[]} */ ([]))
  const [streaming, setStreaming] = useState(false)
  const abortRef = useRef(/** @type {AbortController|null} */ (null))

  /**
   * Send a user message and stream the model reply.
   * @param {string} userText
   */
  async function sendMessage(userText) {
    if (!userText.trim() || streaming) return

    const userTurn = { role: 'user', parts: [userText] }
    const updatedHistory = [...messages, userTurn]

    // Optimistically add user message and a placeholder for the model reply
    setMessages([...updatedHistory, { role: 'model', parts: [''] }])
    setStreaming(true)

    abortRef.current = new AbortController()

    try {
      const response = await fetch(`${API_URL}/chat/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          history: messages,   // history BEFORE the new user message
          message: userText,
        }),
        signal: abortRef.current.signal,
      })

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\\n')
        buffer = lines.pop() // keep incomplete last line

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const chunk = line.slice(6)
            if (chunk === '[DONE]') break
            if (chunk.startsWith('[ERROR]')) {
              console.error('Stream error:', chunk)
              break
            }
            // Append token to the last (model) message
            setMessages((prev) => {
              const next = [...prev]
              const last = next[next.length - 1]
              next[next.length - 1] = {
                ...last,
                parts: [last.parts[0] + chunk],
              }
              return next
            })
          }
        }
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        console.error('Stream failed:', err)
      }
    } finally {
      setStreaming(false)
      abortRef.current = null
    }
  }

  function stopStream() {
    abortRef.current?.abort()
  }

  return { messages, streaming, sendMessage, stopStream }
}
"""

FRONTEND_CHAT_WINDOW = """\
// ChatWindow.jsx
// Renders the conversation and the message input form.

import { useRef, useEffect } from 'react'
import './ChatWindow.css'

/**
 * @param {{ messages: import('./useChatStream').ChatTurn[], streaming: boolean,
 *           onSend: (text: string) => void, onStop: () => void }} props
 */
export function ChatWindow({ messages, streaming, onSend, onStop }) {
  const inputRef = useRef(null)
  const bottomRef = useRef(null)

  // Auto-scroll to the latest message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  function handleSubmit(e) {
    e.preventDefault()
    const text = inputRef.current.value.trim()
    if (!text) return
    onSend(text)
    inputRef.current.value = ''
  }

  return (
    <div className="chat-window">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <span className="role-label">{msg.role === 'user' ? 'You' : 'Gemini'}</span>
            <p>{msg.parts[0]}</p>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <form className="input-row" onSubmit={handleSubmit}>
        <input
          ref={inputRef}
          type="text"
          placeholder="Type a message..."
          disabled={streaming}
        />
        {streaming ? (
          <button type="button" onClick={onStop}>Stop</button>
        ) : (
          <button type="submit">Send</button>
        )}
      </form>
    </div>
  )
}
"""

FRONTEND_CHAT_WINDOW_CSS = """\
/* ChatWindow.css */

.chat-window {
  display: flex;
  flex-direction: column;
  height: 100%;
  max-width: 720px;
  margin: 0 auto;
  font-family: system-ui, sans-serif;
}

.messages {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.message {
  padding: 0.6rem 1rem;
  border-radius: 8px;
  max-width: 80%;
  line-height: 1.5;
}

.message.user {
  background: #e8f0fe;
  align-self: flex-end;
}

.message.model {
  background: #f1f3f4;
  align-self: flex-start;
}

.role-label {
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  opacity: 0.5;
  display: block;
  margin-bottom: 0.25rem;
}

.input-row {
  display: flex;
  gap: 0.5rem;
  padding: 1rem;
  border-top: 1px solid #e0e0e0;
}

.input-row input {
  flex: 1;
  padding: 0.5rem 0.75rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  font-size: 1rem;
}

.input-row button {
  padding: 0.5rem 1.25rem;
  background: #1a73e8;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
}

.input-row button:hover {
  background: #1557b0;
}
"""

FRONTEND_APP = """\
// App.jsx
import { useChatStream } from './useChatStream'
import { ChatWindow } from './ChatWindow'

export default function App() {
  const { messages, streaming, sendMessage, stopStream } = useChatStream()

  return (
    <div style={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      <header style={{ padding: '1rem', borderBottom: '1px solid #e0e0e0' }}>
        <h1 style={{ margin: 0, fontSize: '1.25rem' }}>Gemini Chat</h1>
      </header>
      <ChatWindow
        messages={messages}
        streaming={streaming}
        onSend={sendMessage}
        onStop={stopStream}
      />
    </div>
  )
}
"""

FRONTEND_ENV_EXAMPLE = """\
# Copy to .env.local — Vite only exposes variables prefixed with VITE_
VITE_API_URL=http://localhost:8000
"""

GITIGNORE = """\
# Python
__pycache__/
*.pyc
*.pyo
.venv/
.env

# Node
node_modules/
dist/
.env.local

# OS
.DS_Store
Thumbs.db
"""

SETUP_COMMANDS = """\
# ============================================================
# QUICK START COMMANDS
# ============================================================
# Run these from the project root after scaffolding.

# --- Backend ---
cd backend

# 1. Create virtual environment and install deps with uv
uv venv
uv sync

# 2. Copy and fill in environment variables
cp .env.example .env
# Edit .env and set your GEMINI_API_KEY

# 3. Start the FastAPI server (hot-reload)
uv run uvicorn main:app --reload --port 8000

# --- Frontend (new terminal) ---
cd frontend

# 4. Install Node dependencies
npm install

# 5. Copy environment variables
cp .env.example .env.local
# Edit .env.local if your backend runs on a different port

# 6. Start the Vite dev server
npm run dev

# Open http://localhost:5173 in your browser
# ============================================================
"""

README_CONTENT = """\
# {project_name}

A full-stack chat application built with:
- **Backend**: FastAPI + `uv` + Google Gemini API (SSE streaming)
- **Frontend**: React + Vite

## Project Structure

```
{project_name}/
├── backend/
│   ├── pyproject.toml       # uv-managed dependencies
│   ├── .env.example         # environment variable template
│   ├── config.py            # Gemini client initialisation
│   ├── chat.py              # streaming business logic
│   └── main.py              # FastAPI app and routes
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── .env.example
│   └── src/
│       ├── App.jsx
│       ├── ChatWindow.jsx
│       ├── ChatWindow.css
│       └── useChatStream.js
├── .gitignore
└── SETUP.sh                 # quick-start command reference
```

## Quick Start

See `SETUP.sh` for the full command sequence, or follow the README for your IDE.

### Prerequisites

- Python 3.11+
- Node.js 18+
- `uv` installed (`pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- A Google Gemini API key from https://aistudio.google.com

### 1. Backend

```bash
cd backend
uv venv && uv sync
cp .env.example .env   # then add your GEMINI_API_KEY
uv run uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:5173.
"""


# ---------------------------------------------------------------------------
# Scaffold logic
# ---------------------------------------------------------------------------

def create_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  created  {path}")


def scaffold(project_name: str, base_dir: Path) -> None:
    root = base_dir / project_name
    print(f"\nScaffolding '{project_name}' in {root}\n")

    # Backend
    be = root / "backend"
    create_file(be / "pyproject.toml", BACKEND_PYPROJECT.format(project_name=project_name))
    create_file(be / ".env.example", BACKEND_ENV_EXAMPLE)
    create_file(be / "config.py", BACKEND_CONFIG)
    create_file(be / "chat.py", BACKEND_CHAT)
    create_file(be / "main.py", BACKEND_MAIN)

    # Frontend
    fe = root / "frontend" / "src"
    create_file(fe / "App.jsx", FRONTEND_APP)
    create_file(fe / "ChatWindow.jsx", FRONTEND_CHAT_WINDOW)
    create_file(fe / "ChatWindow.css", FRONTEND_CHAT_WINDOW_CSS)
    create_file(fe / "useChatStream.js", FRONTEND_USE_CHAT_STREAM)
    create_file(root / "frontend" / "vite.config.js", VITE_CONFIG)
    create_file(root / "frontend" / ".env.example", FRONTEND_ENV_EXAMPLE)

    # Root files
    create_file(root / ".gitignore", GITIGNORE)
    create_file(root / "SETUP.sh", SETUP_COMMANDS)
    create_file(root / "README.md", README_CONTENT.format(project_name=project_name))

    # Minimal package.json for frontend
    pkg_json = (
        '{\n'
        f'  "name": "{project_name}-frontend",\n'
        '  "version": "0.1.0",\n'
        '  "private": true,\n'
        '  "scripts": {\n'
        '    "dev": "vite",\n'
        '    "build": "vite build",\n'
        '    "preview": "vite preview"\n'
        '  },\n'
        '  "dependencies": {\n'
        '    "react": "^18.3.1",\n'
        '    "react-dom": "^18.3.1"\n'
        '  },\n'
        '  "devDependencies": {\n'
        '    "@vitejs/plugin-react": "^4.3.1",\n'
        '    "vite": "^5.3.4"\n'
        '  }\n'
        '}\n'
    )
    create_file(root / "frontend" / "package.json", pkg_json)

    # Minimal index.html for Vite
    index_html = (
        '<!doctype html>\n'
        '<html lang="en">\n'
        '  <head>\n'
        '    <meta charset="UTF-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f'    <title>{project_name}</title>\n'
        '  </head>\n'
        '  <body>\n'
        '    <div id="root"></div>\n'
        '    <script type="module" src="/src/main.jsx"></script>\n'
        '  </body>\n'
        '</html>\n'
    )
    create_file(root / "frontend" / "index.html", index_html)

    # main.jsx entry point
    main_jsx = (
        "import { StrictMode } from 'react'\n"
        "import { createRoot } from 'react-dom/client'\n"
        "import App from './App'\n\n"
        "createRoot(document.getElementById('root')).render(\n"
        "  <StrictMode>\n"
        "    <App />\n"
        "  </StrictMode>\n"
        ")\n"
    )
    create_file(root / "frontend" / "src" / "main.jsx", main_jsx)

    print(f"\nDone! Next steps:\n")
    print(f"  cat {root / 'SETUP.sh'}\n")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a Gemini Chat App project.")
    parser.add_argument(
        "--name",
        default="gemini-chat-app",
        help="Project folder name (default: gemini-chat-app)",
    )
    parser.add_argument(
        "--output-dir",
        default=".",
        help="Directory where the project folder will be created (default: current dir)",
    )
    args = parser.parse_args()
    scaffold(args.name, Path(args.output_dir).resolve())


if __name__ == "__main__":
    main()
