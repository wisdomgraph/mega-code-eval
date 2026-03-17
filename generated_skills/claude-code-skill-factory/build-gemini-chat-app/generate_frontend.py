"""
generate_frontend.py

Prints or writes the React frontend files for the Gemini Chat App.
Useful when you want to regenerate the frontend layer in isolation.

Usage:
    python generate_frontend.py                        # print to stdout
    python generate_frontend.py --write ./frontend/src # write src files
"""

import argparse
from pathlib import Path


# ---------------------------------------------------------------------------
# Frontend file contents
# ---------------------------------------------------------------------------

FILES: dict[str, str] = {
    "useChatStream.js": '''\
// useChatStream.js
// Custom React hook that POSTs a message to the FastAPI SSE endpoint
// and streams the response token-by-token into component state.

import { useState, useRef } from \'react\'

const API_URL = import.meta.env.VITE_API_URL || \'http://localhost:8000\'

export function useChatStream() {
  const [messages, setMessages] = useState([])
  const [streaming, setStreaming] = useState(false)
  const abortRef = useRef(null)

  async function sendMessage(userText) {
    if (!userText.trim() || streaming) return

    const userTurn = { role: \'user\', parts: [userText] }
    const historyBeforeThisTurn = [...messages]

    setMessages((prev) => [
      ...prev,
      userTurn,
      { role: \'model\', parts: [\'\'] },
    ])
    setStreaming(true)

    abortRef.current = new AbortController()

    try {
      const response = await fetch(`${API_URL}/chat/stream`, {
        method: \'POST\',
        headers: { \'Content-Type\': \'application/json\' },
        body: JSON.stringify({
          history: historyBeforeThisTurn,
          message: userText,
        }),
        signal: abortRef.current.signal,
      })

      if (!response.ok) throw new Error(`HTTP ${response.status}`)

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = \'\'

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split(\'\\n\')
        buffer = lines.pop()

        for (const line of lines) {
          if (line.startsWith(\'data: \')) {
            const chunk = line.slice(6)
            if (chunk === \'[DONE]\') break
            if (chunk.startsWith(\'[ERROR]\')) {
              console.error(\'Stream error:\', chunk)
              break
            }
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
      if (err.name !== \'AbortError\') console.error(\'Stream failed:\', err)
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
''',

    "ChatWindow.jsx": '''\
// ChatWindow.jsx
import { useRef, useEffect } from \'react\'
import \'./ChatWindow.css\'

export function ChatWindow({ messages, streaming, onSend, onStop }) {
  const inputRef = useRef(null)
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: \'smooth\' })
  }, [messages])

  function handleSubmit(e) {
    e.preventDefault()
    const text = inputRef.current.value.trim()
    if (!text) return
    onSend(text)
    inputRef.current.value = \'\'
  }

  return (
    <div className="chat-window">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <span className="role-label">
              {msg.role === \'user\' ? \'You\' : \'Gemini\'}
            </span>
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
''',

    "ChatWindow.css": '''\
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
.message.user { background: #e8f0fe; align-self: flex-end; }
.message.model { background: #f1f3f4; align-self: flex-start; }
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
.input-row button:hover { background: #1557b0; }
''',

    "App.jsx": '''\
import { useChatStream } from \'./useChatStream\'
import { ChatWindow } from \'./ChatWindow\'

export default function App() {
  const { messages, streaming, sendMessage, stopStream } = useChatStream()

  return (
    <div style={{ height: \'100vh\', display: \'flex\', flexDirection: \'column\' }}>
      <header style={{ padding: \'1rem\', borderBottom: \'1px solid #e0e0e0\' }}>
        <h1 style={{ margin: 0, fontSize: \'1.25rem\' }}>Gemini Chat</h1>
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
''',

    "main.jsx": '''\
import { StrictMode } from \'react\'
import { createRoot } from \'react-dom/client\'
import App from \'./App\'

createRoot(document.getElementById(\'root\')).render(
  <StrictMode>
    <App />
  </StrictMode>
)
''',
}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def print_all() -> None:
    for filename, content in FILES.items():
        separator = "=" * 60
        print(f"\n{separator}")
        print(f"FILE: {filename}")
        print(separator)
        print(content)


def write_all(target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for filename, content in FILES.items():
        path = target_dir / filename
        path.write_text(content, encoding="utf-8")
        print(f"  written  {path}")
    print(f"\nFrontend source files written to {target_dir}")
    print("\nNext steps (from frontend/):")
    print("  npm install")
    print("  cp .env.example .env.local")
    print("  npm run dev")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate React frontend files.")
    parser.add_argument(
        "--write",
        metavar="DIR",
        help="Write files to this directory instead of printing to stdout",
    )
    args = parser.parse_args()

    if args.write:
        write_all(Path(args.write))
    else:
        print_all()


if __name__ == "__main__":
    main()
