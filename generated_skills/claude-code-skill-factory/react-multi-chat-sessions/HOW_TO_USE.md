# How to Use This Skill

Hey Claude — I just added the "react-chat-sessions" skill. Can you help me add multiple chat sessions with localStorage persistence to my React app?

## Example Invocations

**Example 1 — State Design:**
Hey Claude — I just added the "react-chat-sessions" skill. Can you design the state shape for a React chat app that supports multiple named sessions, switching between them, and localStorage persistence?

**Example 2 — Generate Boilerplate:**
Hey Claude — I just added the "react-chat-sessions" skill. Can you run the scaffolder to generate the localStorage utilities, reducer, and custom hook for my project at ./my-chat-app?

**Example 3 — Component Architecture:**
Hey Claude — I just added the "react-chat-sessions" skill. What components do I need for a session sidebar and how should they communicate with the sessions state?

**Example 4 — Edge Cases:**
Hey Claude — I just added the "react-chat-sessions" skill. How should I handle corrupt localStorage data and storage quota errors in my chat app?

## What to Provide

- Your current React version (17, 18, 19+)
- Preferred state management (useState, useReducer, Zustand, Context API)
- Whether you have an existing message shape to preserve
- The directory where you want boilerplate files written (for the Python scaffolder)

## Running the Python Scaffolder

```bash
python3 scaffold_chat_sessions.py --output-dir ./my-react-app --state-manager useReducer
```

This generates three ready-to-use files:
- `src/utils/chatStorage.js` — localStorage read/write/clear helpers
- `src/reducers/sessionsReducer.js` — pure reducer for all session actions
- `src/hooks/useChatSessions.js` — custom hook that wires state and persistence

## What You'll Get

- Recommended state shape (sessions keyed by UUID)
- localStorage helper functions with error handling and quota awareness
- A `useReducer`-based sessions reducer covering create, delete, rename, switch, and add-message actions
- A custom `useChatSessions` hook with debounced localStorage writes
- Component architecture recommendations (SessionSidebar, ChatWindow, MessageList, MessageInput)
- Guidance on edge cases: corrupt data recovery, storage quota limits, multi-tab considerations
