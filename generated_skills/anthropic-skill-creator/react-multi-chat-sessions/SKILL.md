---
name: react-multi-chat-sessions
description: >
  Add multi-session chat with persistent history to a React chat app. Users get a session list
  (sidebar or panel), can create/switch/delete chat sessions, and all history survives page refresh
  via localStorage — no database needed. Use this skill whenever someone wants multiple conversations,
  chat history persistence, session switching, or a "new chat" button in a React app. Also trigger
  when the user mentions localStorage chat, saving conversations, or restoring chat after refresh,
  even if they don't say "multi-session" explicitly.
---

# React Multi-Session Chat

Add multiple chat sessions with persistent localStorage history to an existing React chat app. This skill covers the data model, state management, persistence layer, and session-switcher UI.

## Core Architecture

The approach keeps things simple: centralized state in a root component (or the component that owns chat), a thin `save()` helper that writes to localStorage on every mutation, and a sidebar/panel that lists sessions.

### Data Model

Each session is a plain object:

```js
{
  id: string,          // unique identifier (e.g. Date.now().toString())
  title: string,       // auto-generated from first message, editable later
  messages: [           // the chat history
    { role: "user" | "assistant", content: string }
  ],
  createdAt: number,   // Date.now() at creation
  updatedAt: number    // Date.now() on last message
}
```

Keep the shape minimal. Don't add fields the app doesn't need yet — it's easy to extend later.

### State Management

Use the simplest approach that fits the existing app:

- **If the app uses Zustand**, use the `persist` middleware — it handles localStorage automatically:

```js
import { create } from "zustand";
import { persist } from "zustand/middleware";

const useChatStore = create(
  persist(
    (set, get) => ({
      sessions: [makeSession()],
      activeId: null,

      getActiveSession: () => {
        const { sessions, activeId } = get();
        return sessions.find(s => s.id === activeId) ?? sessions[0] ?? null;
      },

      createSession: () => {
        const session = makeSession();
        set(state => ({
          sessions: [session, ...state.sessions],
          activeId: session.id,
        }));
      },

      deleteSession: (id) => set(state => {
        const updated = state.sessions.filter(s => s.id !== id);
        if (updated.length === 0) {
          const fresh = makeSession();
          return { sessions: [fresh], activeId: fresh.id };
        }
        return {
          sessions: updated,
          activeId: state.activeId === id ? updated[0].id : state.activeId,
        };
      }),

      switchSession: (id) => set({ activeId: id }),

      addMessage: (role, content) => set(state => ({
        sessions: state.sessions.map(s =>
          s.id === state.activeId
            ? {
                ...s,
                messages: [...s.messages, { role, content }],
                title: s.messages.length === 0 && role === "user"
                  ? content.slice(0, 50) : s.title,
                updatedAt: Date.now(),
              }
            : s
        ),
      })),
    }),
    { name: "chat_sessions" }  // localStorage key
  )
);

function makeSession() {
  return {
    id: Date.now().toString(),
    title: "New Chat",
    messages: [],
    createdAt: Date.now(),
    updatedAt: Date.now(),
  };
}
```

  The `persist` middleware handles save/load automatically — no manual `localStorage.getItem`/`setItem` needed. This is the most idiomatic Zustand approach.

- **If the app uses another state library** (Redux, Jotai, etc.), add session state there following existing patterns.
- **If the app uses plain hooks**, centralize in the component that owns chat:

```jsx
const STORAGE_KEY = "chat_sessions";

function App() {
  const [sessions, setSessions] = useState([]);
  const [activeId, setActiveId] = useState(null);

  // Derived — no need to store separately
  const activeSession = sessions.find(s => s.id === activeId) ?? null;

  // Single save helper keeps state and localStorage in sync
  function save(updated) {
    setSessions(updated);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
  }

  // Load on mount
  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      setSessions(parsed);
      if (parsed.length > 0) setActiveId(parsed[0].id);
    }
  }, []);
}
```

The `save()` pattern is the key insight: every mutation goes through it, so localStorage is always in sync. No separate "persist" logic needed.

### Session Operations

Implement these as plain functions in the component that calls `save()`:

```jsx
function createSession() {
  const newSession = {
    id: Date.now().toString(),
    title: "New Chat",
    messages: [],
    createdAt: Date.now(),
    updatedAt: Date.now(),
  };
  const updated = [newSession, ...sessions];
  save(updated);
  setActiveId(newSession.id);
}

function deleteSession(id) {
  const updated = sessions.filter(s => s.id !== id);
  save(updated);
  if (activeId === id) {
    setActiveId(updated.length > 0 ? updated[0].id : null);
  }
}

function addMessage(role, content) {
  const updated = sessions.map(s =>
    s.id === activeId
      ? {
          ...s,
          messages: [...s.messages, { role, content }],
          title: s.messages.length === 0 && role === "user"
            ? content.slice(0, 50)
            : s.title,
          updatedAt: Date.now(),
        }
      : s
  );
  save(updated);
}
```

Auto-titling from the first user message keeps the sidebar useful without requiring the user to name sessions manually.

### Sidebar / Session Switcher UI

Add a session list alongside the chat. The sidebar pattern works well:

```
┌──────────────────┬─────────────────────────────┐
│  [+ New Chat]    │                             │
│                  │      Chat Messages          │
│  • Session 1  ×  │                             │
│  • Session 2  ×  │                             │
│  • Session 3  ×  │      [Input box]            │
└──────────────────┴─────────────────────────────┘
```

Each session item needs:
- Click to switch (`setActiveId(session.id)`)
- Delete button (with `e.stopPropagation()` so clicking delete doesn't also switch)
- Visual highlight on the active session

Example sidebar component:

```jsx
function SessionSidebar({ sessions, activeId, onSelect, onNew, onDelete }) {
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <span>Chats</span>
        <button onClick={onNew}>+ New</button>
      </div>
      <div className="session-list">
        {sessions.map(s => (
          <div
            key={s.id}
            className={`session-item ${s.id === activeId ? "active" : ""}`}
            onClick={() => onSelect(s.id)}
          >
            <span className="session-title">{s.title}</span>
            <button
              className="delete-btn"
              onClick={e => { e.stopPropagation(); onDelete(s.id); }}
            >×</button>
          </div>
        ))}
      </div>
    </div>
  );
}
```

### Wiring It Together

Pass session data and handlers down to both the sidebar and the chat interface:

```jsx
<div className="app-layout">
  <SessionSidebar
    sessions={sessions}
    activeId={activeId}
    onSelect={setActiveId}
    onNew={createSession}
    onDelete={deleteSession}
  />
  <ChatInterface
    messages={activeSession?.messages ?? []}
    onSend={(content) => addMessage("user", content)}
  />
</div>
```

When the chat component receives a response from the AI (whether via API call, streaming, or any other method), it should call `addMessage("assistant", responseText)` to persist it.

## Adapting to Existing Apps

When applying this to an app that already has chat working for a single session:

1. **Find where messages live** — look for `useState` with a messages array, or a store/context that holds them.
2. **Wrap messages in a sessions array** — each session contains its own messages.
3. **Add the `save()` pattern** — replace direct `setMessages` calls with the save-through-localStorage approach.
4. **Add session switching UI** — the sidebar component, plus a "new chat" button.
5. **Preserve existing chat UI** — the chat input, message list, and any streaming logic stay the same. They just read from `activeSession.messages` instead of a flat `messages` array.

The chat component doesn't need to know about sessions — it just receives messages and an onSend callback.

## Handling Streaming Responses

If the app uses streaming (reading chunks from a ReadableStream or SSE), persist the complete message only after the stream finishes — not on every chunk. During streaming, update a local ref or state for the partial text, then call `addMessage("assistant", fullText)` once the stream is done.

```jsx
// During streaming — update display only
const [streamingText, setStreamingText] = useState("");

// After stream completes — persist
addMessage("assistant", fullText);
setStreamingText("");
```

This avoids writing to localStorage on every chunk, which would be slow and wasteful.

## localStorage Considerations

- **Size limit**: localStorage holds ~5-10 MB depending on the browser. For a chat app this is plenty — thousands of messages before it becomes an issue.
- **Error handling**: Wrap `localStorage.setItem` in a try/catch. If storage is full, show a message suggesting the user delete old sessions.
- **Storage key**: Use a descriptive, app-specific key (e.g., `"myapp_chat_sessions"`) to avoid collisions.
- **No need for debouncing**: Writing on each message (not each keystroke) is infrequent enough that performance isn't a concern.

## What NOT to Do

- Don't use `sessionStorage` — it clears when the tab closes, which defeats the purpose.
- Don't store session metadata separately from messages — keeping everything in one array makes the save/load logic trivial.
- Don't add IndexedDB unless the user specifically asks for it — localStorage is simpler and sufficient for chat history.
- Don't create a context provider just for sessions unless the app has deeply nested components that all need session access. Props work fine for most chat layouts.
