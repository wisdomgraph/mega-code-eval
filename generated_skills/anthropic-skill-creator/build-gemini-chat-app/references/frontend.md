# Frontend Reference

Complete code patterns for the React + Vite frontend. For Vue or Svelte, adapt
the component structure while keeping the same CSS and streaming logic.

## Table of Contents
- [package.json](#packagejson)
- [Vite config](#vite-config)
- [index.html](#indexhtml)
- [Entry point](#entry-point)
- [App component](#app-component)
- [Sidebar component](#sidebar-component)
- [ChatInterface component](#chatinterface-component)
- [CSS](#css)

## package.json

```json
{
  "name": "chat-frontend",
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^5.4.0"
  }
}
```

No extra libraries needed — no axios, no styled-components, no state management
library. Plain React with fetch and CSS.

## Vite config

```js
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});
```

## index.html

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>AI Chat</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

## Entry point

```jsx
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./index.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
```

## App component

The App component manages all state: agents, conversations, active selections.
Conversations are persisted to localStorage.

```jsx
import { useState, useEffect } from "react";
import ChatInterface from "./components/ChatInterface";
import Sidebar from "./components/Sidebar";

const STORAGE_KEY = "chat_conversations";
const AGENTS_URL = "http://localhost:8000/api/agents";

export default function App() {
  const [agents, setAgents] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [activeAgentId, setActiveAgentId] = useState("general");

  useEffect(() => {
    fetch(AGENTS_URL)
      .then((r) => r.json())
      .then(setAgents)
      .catch(() => {});
  }, []);

  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      const convs = JSON.parse(stored);
      setConversations(convs);
      if (convs.length > 0) {
        setActiveId(convs[0].id);
        setActiveAgentId(convs[0].agentId ?? "general");
      }
    }
  }, []);

  function save(convs) {
    setConversations(convs);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(convs));
  }

  function selectAgent(agentId) {
    setActiveAgentId(agentId);
    const first = conversations.find((c) => c.agentId === agentId);
    setActiveId(first?.id ?? null);
  }

  function createConversation() {
    const newConv = {
      id: Date.now().toString(),
      title: "New conversation",
      model: "gemini-2.0-flash",
      agentId: activeAgentId,
      messages: [],
      createdAt: Date.now(),
      updatedAt: Date.now(),
    };
    const updated = [newConv, ...conversations];
    save(updated);
    setActiveId(newConv.id);
  }

  function updateConversation(id, messages) {
    const updated = conversations.map((c) => {
      if (c.id !== id) return c;
      const title = messages[0]?.content.slice(0, 50) || "New conversation";
      return { ...c, messages, title, updatedAt: Date.now() };
    });
    save(updated);
  }

  function updateModel(id, model) {
    const updated = conversations.map((c) => (c.id === id ? { ...c, model } : c));
    save(updated);
  }

  function deleteConversation(id) {
    const updated = conversations.filter((c) => c.id !== id);
    save(updated);
    if (activeId === id) {
      const next = updated.find((c) => c.agentId === activeAgentId);
      setActiveId(next?.id ?? null);
    }
  }

  const activeConversation = conversations.find((c) => c.id === activeId);
  const activeAgent = agents.find((a) => a.id === activeAgentId);

  return (
    <div className="app">
      <Sidebar
        agents={agents}
        conversations={conversations}
        activeId={activeId}
        activeAgentId={activeAgentId}
        onSelect={setActiveId}
        onNew={createConversation}
        onDelete={deleteConversation}
        onSelectAgent={selectAgent}
      />
      <ChatInterface
        key={activeId}
        conversation={activeConversation}
        agent={activeAgent}
        onUpdate={(messages) => updateConversation(activeId, messages)}
        onModelChange={(model) => updateModel(activeId, model)}
      />
    </div>
  );
}
```

## Sidebar component

Shows agent tabs in a 2x2 grid, then a filtered conversation list for the
active agent.

```jsx
export default function Sidebar({
  agents, conversations, activeId, activeAgentId,
  onSelect, onNew, onDelete, onSelectAgent,
}) {
  const filtered = conversations.filter((c) => c.agentId === activeAgentId);

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>AI Chat</h2>
        <button className="new-chat-btn" onClick={onNew}>+ New</button>
      </div>
      <div className="agent-tabs">
        {agents.map((agent) => (
          <button
            key={agent.id}
            className={`agent-tab ${agent.id === activeAgentId ? "active" : ""}`}
            onClick={() => onSelectAgent(agent.id)}
            title={agent.name}
          >
            <span className="agent-emoji">{agent.emoji}</span>
            <span className="agent-name">{agent.name}</span>
          </button>
        ))}
      </div>
      <div className="conversation-list">
        {filtered.length === 0 && (
          <p className="no-conversations">No conversations yet</p>
        )}
        {filtered.map((conv) => (
          <div
            key={conv.id}
            className={`conversation-item ${conv.id === activeId ? "active" : ""}`}
            onClick={() => onSelect(conv.id)}
          >
            <span className="conversation-title">{conv.title}</span>
            <button
              className="delete-btn"
              title="Delete"
              onClick={(e) => { e.stopPropagation(); onDelete(conv.id); }}
            >×</button>
          </div>
        ))}
      </div>
    </aside>
  );
}
```

## ChatInterface component

Handles message display, input, model selection, and streaming. The streaming
pattern uses `ReadableStream` — this is the critical part to get right.

```jsx
import { useState, useRef, useEffect } from "react";

const API_URL = "http://localhost:8000/api/chat";

const MODELS = [
  { value: "gemini-2.0-flash", label: "Gemini 2.0 Flash" },
  { value: "gemini-1.5-pro", label: "Gemini 1.5 Pro" },
  { value: "gemini-2.5-pro", label: "Gemini 2.5 Pro" },
];

export default function ChatInterface({ conversation, agent, onUpdate, onModelChange }) {
  const [messages, setMessages] = useState(conversation?.messages ?? []);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function sendMessage(e) {
    e.preventDefault();
    const text = input.trim();
    if (!text || loading) return;

    const userMessage = { role: "user", content: text };
    const updatedHistory = [...messages, userMessage];
    setMessages(updatedHistory);
    setInput("");
    setLoading(true);

    // Add empty assistant message placeholder for streaming
    setMessages([...updatedHistory, { role: "model", content: "" }]);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: text,
          model: conversation.model,
          agent_id: agent?.id ?? "general",
          history: messages.map((m) => ({ role: m.role, content: m.content })),
        }),
      });

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let fullText = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        fullText += decoder.decode(value, { stream: true });
        setMessages([...updatedHistory, { role: "model", content: fullText }]);
      }

      onUpdate([...updatedHistory, { role: "model", content: fullText }]);
    } catch (err) {
      const finalMessages = [
        ...updatedHistory,
        { role: "model", content: "Error: Could not reach the server." },
      ];
      setMessages(finalMessages);
      onUpdate(finalMessages);
    } finally {
      setLoading(false);
    }
  }

  if (!conversation) {
    return (
      <div className="chat-empty">
        <p>Select a conversation or create a new one</p>
      </div>
    );
  }

  return (
    <div className="chat-container">
      <header className="chat-header">
        <div className="chat-header-title">
          {agent && <span className="agent-badge">{agent.emoji} {agent.name}</span>}
          <h1>{conversation.title}</h1>
        </div>
        <select
          className="model-select"
          value={conversation.model}
          onChange={(e) => onModelChange(e.target.value)}
          disabled={loading}
        >
          {MODELS.map((m) => (
            <option key={m.value} value={m.value}>{m.label}</option>
          ))}
        </select>
      </header>

      <div className="messages">
        {messages.length === 0 && (
          <p className="empty-state">
            {agent ? `${agent.emoji} Ask your ${agent.name} agent anything` : "Start a conversation"}
          </p>
        )}
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            <span className="role-label">{msg.role === "user" ? "You" : "Assistant"}</span>
            <p className="message-text">{msg.content}</p>
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <form className="input-form" onSubmit={sendMessage}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a message..."
          disabled={loading}
          autoFocus
        />
        <button type="submit" disabled={loading || !input.trim()}>
          {loading ? "..." : "Send"}
        </button>
      </form>
    </div>
  );
}
```

Adapt the MODELS array based on which LLM providers are supported.

## CSS

Dark theme, responsive layout. This CSS is framework-agnostic — it works with
React, Vue, or Svelte as long as the class names match.

```css
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: #0f0f0f;
  color: #e8e8e8;
  height: 100vh;
}

#root { height: 100vh; }

.app { display: flex; height: 100vh; }

/* Sidebar */
.sidebar {
  width: 260px;
  min-width: 260px;
  background: #111;
  border-right: 1px solid #222;
  display: flex;
  flex-direction: column;
}

.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem;
  border-bottom: 1px solid #222;
}

.sidebar-header h2 { font-size: 0.95rem; font-weight: 600; color: #fff; }

.new-chat-btn {
  padding: 0.35rem 0.75rem;
  background: #2563eb;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 0.8rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s;
}

.new-chat-btn:hover { background: #1d4ed8; }

/* Agent tabs */
.agent-tabs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.4rem;
  padding: 0.75rem;
  border-bottom: 1px solid #222;
}

.agent-tab {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.2rem;
  padding: 0.5rem 0.25rem;
  background: none;
  border: 1px solid transparent;
  border-radius: 8px;
  color: #777;
  cursor: pointer;
  transition: background 0.1s, color 0.1s, border-color 0.1s;
}

.agent-tab:hover { background: #1e1e1e; color: #ccc; }
.agent-tab.active { background: #1e293b; border-color: #2563eb44; color: #fff; }
.agent-emoji { font-size: 1.2rem; line-height: 1; }
.agent-name { font-size: 0.7rem; font-weight: 500; }

/* Conversation list */
.conversation-list { flex: 1; overflow-y: auto; padding: 0.5rem; }
.no-conversations { text-align: center; color: #555; font-size: 0.85rem; margin-top: 2rem; }

.conversation-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.55rem 0.75rem;
  border-radius: 8px;
  cursor: pointer;
  gap: 0.5rem;
  transition: background 0.1s;
}

.conversation-item:hover { background: #1e1e1e; }
.conversation-item.active { background: #1e293b; }

.conversation-title {
  font-size: 0.85rem;
  color: #ccc;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  flex: 1;
}

.conversation-item.active .conversation-title { color: #fff; }

.delete-btn {
  background: none;
  border: none;
  color: #555;
  font-size: 1rem;
  cursor: pointer;
  padding: 0 0.2rem;
  line-height: 1;
  flex-shrink: 0;
  transition: color 0.1s;
}

.delete-btn:hover { color: #e55; }

/* Chat area */
.chat-empty {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #555;
  font-size: 0.95rem;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #1a1a1a;
  min-width: 0;
}

.chat-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.75rem 1.5rem;
  border-bottom: 1px solid #2e2e2e;
  background: #141414;
}

.chat-header-title {
  display: flex;
  flex-direction: column;
  gap: 0.1rem;
  flex: 1;
  min-width: 0;
}

.agent-badge {
  font-size: 0.7rem;
  color: #2563eb;
  font-weight: 600;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}

.chat-header h1 {
  font-size: 1rem;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.model-select {
  padding: 0.35rem 0.65rem;
  background: #1e1e1e;
  border: 1px solid #333;
  border-radius: 6px;
  color: #ccc;
  font-size: 0.8rem;
  cursor: pointer;
  outline: none;
  flex-shrink: 0;
}

.model-select:hover { border-color: #555; }
.model-select:disabled { opacity: 0.5; cursor: not-allowed; }

/* Messages */
.messages {
  flex: 1;
  overflow-y: auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.empty-state { text-align: center; color: #555; margin-top: 4rem; font-size: 0.95rem; }

.message { display: flex; flex-direction: column; gap: 0.25rem; max-width: 85%; }
.message.user { align-self: flex-end; align-items: flex-end; }
.message.model { align-self: flex-start; align-items: flex-start; }

.role-label { font-size: 0.75rem; color: #666; font-weight: 500; }

.message-text {
  padding: 0.65rem 1rem;
  border-radius: 12px;
  line-height: 1.5;
  font-size: 0.95rem;
  white-space: pre-wrap;
  word-break: break-word;
}

.message.user .message-text {
  background: #2563eb;
  color: #fff;
  border-bottom-right-radius: 4px;
}

.message.model .message-text {
  background: #252525;
  color: #e8e8e8;
  border-bottom-left-radius: 4px;
}

/* Input */
.input-form {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #2e2e2e;
  background: #141414;
}

.input-form input {
  flex: 1;
  padding: 0.65rem 1rem;
  background: #252525;
  border: 1px solid #333;
  border-radius: 8px;
  color: #e8e8e8;
  font-size: 0.95rem;
  outline: none;
  transition: border-color 0.15s;
}

.input-form input:focus { border-color: #2563eb; }
.input-form input::placeholder { color: #555; }

.input-form button {
  padding: 0.65rem 1.25rem;
  background: #2563eb;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.15s;
}

.input-form button:hover:not(:disabled) { background: #1d4ed8; }
.input-form button:disabled { opacity: 0.5; cursor: not-allowed; }
```
