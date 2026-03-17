---
name: react-multi-chat-sessions
description: Guides implementation of multi-session React chat apps with localStorage persistence, session switching, and history management without a backend
---

# React Chat Sessions

This skill helps you design and implement a React chat application that supports multiple named chat sessions, seamless switching between them, and full chat history persistence using localStorage — no backend required.

## Capabilities

- **Session Management**: Create, rename, delete, and switch between multiple chat sessions
- **localStorage Persistence**: Serialize and restore full chat history across page refreshes
- **Session State Design**: Architect React state shape for sessions, messages, and active session tracking
- **Component Blueprints**: Generate component trees (SessionSidebar, ChatWindow, MessageList, MessageInput)
- **Storage Utilities**: Provide Python-generated boilerplate for localStorage read/write helpers and data migration patterns
- **Edge Case Handling**: Advise on storage quota limits, corrupt data recovery, and key naming conventions

## Input Requirements

- Description of your current React app structure (optional)
- Preferred state management approach: `useState`/`useReducer`, Zustand, Redux, or Context API
- Number of sessions to support (unlimited vs. capped)
- Any existing data shape you want to preserve
- React version (17, 18, 19+)

## Output Formats

- Recommended state shape (JSON schema)
- React component structure with prop definitions
- localStorage utility functions (read, write, clear, migrate)
- Python script to scaffold boilerplate files
- Sample input/output JSON for session data
- Inline code snippets with explanations

## How to Use

"Hey Claude, I just added the react-chat-sessions skill. Help me add multiple chat sessions with localStorage persistence to my React app."

"Hey Claude, I just added the react-chat-sessions skill. Design the state shape for a chat app where users can create and switch between sessions."

"Hey Claude, I just added the react-chat-sessions skill. Generate the localStorage helper functions for saving and loading chat history."

## Scripts

- `scaffold_chat_sessions.py`: Generates the boilerplate file structure and starter code for a React chat sessions implementation

## Best Practices

1. Namespace all localStorage keys (e.g., `chat_sessions_v1`) to avoid collisions with other app data
2. Always JSON.parse with try/catch to handle corrupt or missing localStorage data
3. Store sessions as an object keyed by session ID, not an array, for O(1) lookups
4. Keep message payloads small — store only `id`, `role`, `content`, and `timestamp`
5. Debounce localStorage writes (e.g., 300ms) to avoid blocking the main thread on every keystroke
6. Generate session IDs with `crypto.randomUUID()` or a UUID library — never use array index
7. Implement a storage quota check before writing; gracefully alert users when near the 5–10MB limit

## Limitations

- localStorage is synchronous and limited to ~5–10MB per origin; not suitable for very large chat histories
- Not suitable for multi-tab real-time sync (use BroadcastChannel or a backend for that)
- No server-side backup — users lose history if they clear browser data
- This skill focuses on the frontend data layer; it does not cover API integration or authentication
