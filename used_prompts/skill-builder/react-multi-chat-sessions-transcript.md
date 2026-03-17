# Claude Code Session Transcript

**Session ID:** `e8e4a403-3250-4ecd-972b-b75f9e69bd72`
**Date:** 2026-03-09

---

## 👤 User

can you use SKILL.md to create a skill for the task: I have a React chat app and I want users to be able to have multiple chat sessions and switch between them. The history should persist after a page refresh. No database needed.

---

## 🤖 Claude

Let me read the existing SKILL.md to understand the format, then create the new skill.

---

## 🤖 Claude

**Read file: `skills/adding-ruff-linting/SKILL.md`**

---

## 🤖 Claude

**Ran command:** *List existing skills*

```bash
ls /Users/user/.claude/skills/
```

---

## 🤖 Claude

**Read file: `skills/building-gemini-chat-apps/SKILL.md`**

---

## 🤖 Claude

Now I have a clear picture of the format. Let me create the new skill.

---

## 🤖 Claude

**Ran command:** *Create skill directory*

```bash
mkdir -p /Users/user/.claude/skills/react-multi-session-chat
```

---

## 🤖 Claude

**Created file: `skills/react-multi-session-chat/SKILL.md`**

```md
---
name: react-multi-session-chat
description: Use this skill when adding multi-session chat support to a React app, enabling users to create, switch between, and delete chat sessions with message history that persists across page refreshes using localStorage. No backend required. Covers TypeScript interfaces, custom hooks, sidebar UI, and localStorage persistence.
---

# Multi-Session Chat with Persistent History (React + localStorage)

Add the ability for users to manage multiple independent chat sessions, switch between them, and retain all history across page refreshes — entirely client-side.

## Prerequisites

- An existing React (Vite + TypeScript) project with a basic single-session chat already working
- No additional npm dependencies required — uses built-in `localStorage` and React hooks

## Target Structure

Add these files to the existing frontend `src/` tree:

```
src/
├── types/
│   └── chat.ts            # Updated with Session type
├── hooks/
│   ├── useChat.ts          # Updated to be session-aware
│   └── useChatSessions.ts  # NEW — session CRUD + persistence
├── components/
│   ├── Sidebar.tsx          # NEW — session list + controls
│   ├── ChatWindow.tsx       # Updated to receive active session
│   ├── MessageList.tsx      # No changes needed
│   ├── MessageBubble.tsx    # No changes needed
│   └── ChatInput.tsx        # No changes needed
└── App.tsx                  # Updated layout with sidebar
```

## Workflow

Copy this checklist and track progress:

```
Build Progress:
- [ ] Step 1: Define TypeScript types for sessions
- [ ] Step 2: Implement localStorage helpers
- [ ] Step 3: Create useChatSessions hook
- [ ] Step 4: Update useChat to be session-aware
- [ ] Step 5: Build Sidebar component
- [ ] Step 6: Update App layout
- [ ] Step 7: Test persistence and edge cases
```

### Step 1: Define TypeScript Types

Update or create `src/types/chat.ts` with session-related types:

```typescript
export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: number;
}

export interface ChatSession {
  id: string;
  title: string;
  messages: Message[];
  createdAt: number;
  updatedAt: number;
}
```

- Use `crypto.randomUUID()` for generating IDs
- `title` should default to the first user message (truncated to ~40 chars), or "New Chat" if empty

### Step 2: Implement localStorage Helpers

Create `src/hooks/useChatSessions.ts` with persistence logic:

```typescript
const STORAGE_KEY = "chat-sessions";
const ACTIVE_SESSION_KEY = "active-session-id";

function loadSessions(): ChatSession[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveSessions(sessions: ChatSession[]): void {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
}
```

**Important:**
- Wrap `JSON.parse` in try/catch to handle corrupted data gracefully
- Save on every state change (create, update, delete) — do NOT debounce, as the user may close the tab at any time
- Store the active session ID separately so it survives refresh

### Step 3: Create `useChatSessions` Hook

This hook manages the list of sessions and which one is active:

```typescript
export function useChatSessions() {
  const [sessions, setSessions] = useState<ChatSession[]>(loadSessions);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(
    () => localStorage.getItem(ACTIVE_SESSION_KEY)
  );

  // Persist sessions whenever they change
  useEffect(() => {
    saveSessions(sessions);
  }, [sessions]);

  // Persist active session ID
  useEffect(() => {
    if (activeSessionId) {
      localStorage.setItem(ACTIVE_SESSION_KEY, activeSessionId);
    }
  }, [activeSessionId]);

  const activeSession = sessions.find((s) => s.id === activeSessionId) ?? null;

  function createSession(): string { /* ... */ }
  function deleteSession(id: string): void { /* ... */ }
  function updateSessionMessages(id: string, messages: Message[]): void { /* ... */ }

  return {
    sessions,
    activeSession,
    activeSessionId,
    setActiveSessionId,
    createSession,
    deleteSession,
    updateSessionMessages,
  };
}
```

Key behaviors:
- `createSession` — creates a new empty session, sets it as active, returns its ID
- `deleteSession` — removes the session; if it was active, switch to the most recent remaining session or set `null`
- `updateSessionMessages` — replaces messages for a given session and updates `updatedAt`. Also auto-generates the session title from the first user message if the title is still "New Chat"
- If `activeSessionId` on load refers to a session that no longer exists, fall back to the first session or `null`

### Step 4: Update `useChat` to Be Session-Aware

Modify the existing `useChat` hook to accept messages from the active session and report changes back:

```typescript
export function useChat(
  initialMessages: Message[],
  onMessagesChange: (messages: Message[]) => void
) {
  const [messages, setMessages] = useState<Message[]>(initialMessages);

  // Sync when active session changes
  useEffect(() => {
    setMessages(initialMessages);
  }, [initialMessages]);

  function sendMessage(content: string) {
    const userMsg: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content,
      timestamp: Date.now(),
    };
    const updated = [...messages, userMsg];
    setMessages(updated);
    onMessagesChange(updated);

    // If chat has an AI backend, call it here and append the response
    // Then call onMessagesChange again with the assistant message included
  }

  return { messages, sendMessage };
}
```

- The hook receives `initialMessages` (from the active session) and a callback `onMessagesChange` to persist updates
- When the active session switches, `initialMessages` changes and the hook resets

### Step 5: Build Sidebar Component

Create `src/components/Sidebar.tsx`:

```
┌──────────────────────┐
│  + New Chat           │
├──────────────────────┤
│  ● Session Title 1   │  ← active (highlighted)
│    Session Title 2   │
│    Session Title 3   │
└──────────────────────┘
```

Key implementation points:
- "New Chat" button at the top calls `createSession`
- List sessions sorted by `updatedAt` descending (most recent first)
- Highlight the active session with a distinct background color
- Each session row shows the title (truncated with ellipsis via CSS `text-overflow: ellipsis`)
- Add a delete button (trash icon or "×") on hover for each session — confirm before deleting, or allow undo
- Sidebar should be collapsible on narrow screens (toggle button)

### Step 6: Update App Layout

Update `App.tsx` to render the sidebar alongside the chat:

```typescript
function App() {
  const {
    sessions,
    activeSession,
    setActiveSessionId,
    createSession,
    deleteSession,
    updateSessionMessages,
  } = useChatSessions();

  // Auto-create a first session if none exist
  useEffect(() => {
    if (sessions.length === 0) {
      createSession();
    }
  }, []);

  return (
    <div style={{ display: "flex", height: "100vh" }}>
      <Sidebar
        sessions={sessions}
        activeSessionId={activeSession?.id ?? null}
        onSelectSession={setActiveSessionId}
        onNewSession={createSession}
        onDeleteSession={deleteSession}
      />
      <main style={{ flex: 1 }}>
        {activeSession ? (
          <ChatWindow
            key={activeSession.id}
            session={activeSession}
            onMessagesChange={(msgs) =>
              updateSessionMessages(activeSession.id, msgs)
            }
          />
        ) : (
          <EmptyState onNewSession={createSession} />
        )}
      </main>
    </div>
  );
}
```

- Use `key={activeSession.id}` on `ChatWindow` to force remount when switching sessions — this resets scroll position and internal state cleanly
- Show an empty state with a "Start a new chat" button when no sessions exist
- The sidebar width should be around 260px with a `border-right` separator

### Step 7: Test Persistence and Edge Cases

Verify these scenarios manually:

1. **Create and switch** — create 3 sessions, add messages to each, switch between them and confirm messages are correct
2. **Refresh** — reload the page and confirm all sessions and messages survive, and the same session is still active
3. **Delete active** — delete the active session and confirm it switches to another
4. **Delete all** — delete every session and confirm a new empty one is auto-created
5. **Corrupted storage** — in DevTools, set `localStorage.chat-sessions` to `"garbage"` and reload — should recover gracefully with an empty state
6. **Large history** — test with many messages to ensure localStorage doesn't hit the ~5MB limit silently. If the app needs to handle very large histories, add a check:

```typescript
function isStorageAvailable(): boolean {
  try {
    localStorage.setItem("__test__", "1");
    localStorage.removeItem("__test__");
    return true;
  } catch {
    return false;
  }
}
```

## Key Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Storage | localStorage | Simple, synchronous, no database needed, ~5MB per origin |
| Session ID | crypto.randomUUID() | Built-in, collision-free, no dependency |
| State sync | Save on every change | Prevents data loss if tab is closed unexpectedly |
| Session switch | Remount via `key` prop | Clean reset of scroll, input state, and hooks |
| Title generation | First user message | Gives meaningful labels without requiring user input |

## Common Issues

- **Messages disappear on switch**: Ensure `onMessagesChange` is called before switching sessions so the latest state is persisted
- **Stale data after switch**: Use `key={activeSession.id}` on the chat component to force a fresh mount
- **localStorage quota exceeded**: Catch the `QuotaExceededError` from `setItem` and warn the user to delete old sessions
- **Hydration mismatch (SSR)**: If using Next.js or similar, lazy-load sessions in `useEffect`, not during initial render
```

---

## 🤖 Claude

Created the skill at [SKILL.md](../.claude/skills/react-multi-session-chat/SKILL.md). Here's what it covers:

**Skill: `react-multi-session-chat`**

7 steps walking through the full implementation:

1. **TypeScript types** — `ChatSession` and `Message` interfaces with IDs, timestamps, and titles
2. **localStorage helpers** — load/save with try/catch for corrupted data resilience
3. **`useChatSessions` hook** — session CRUD (create, delete, update messages), active session tracking, auto-persist on every change
4. **Session-aware `useChat`** — modified to accept `initialMessages` and an `onMessagesChange` callback so it integrates with the session layer
5. **Sidebar component** — session list sorted by recency, new chat button, delete with confirmation, active session highlight
6. **App layout update** — flex layout with sidebar + chat area, `key` prop for clean remounts on session switch, auto-create first session
7. **Testing checklist** — covers refresh persistence, delete-active fallback, corrupted storage recovery, and quota limits

The skill requires no backend and no extra npm dependencies — just `localStorage`, `crypto.randomUUID()`, and React hooks.

---
