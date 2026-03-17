---
name: react-multi-chat-sessions
description: |
  Implementing state management for conversation history and switching between multiple chat sessions in a React frontend application using localStorage and key-based component remounting.
---

# React Client-Side State Persistence and Session Management

This skill covers the implementation of a multi-session chat interface that persists data locally in the browser. It focuses on managing a list of conversations and ensuring that the UI correctly resets when switching between different sessions without a backend database.

## When to Use
- When building a single-user React application that requires data to survive page refreshes.
- When implementing a "Chat History" or "Session Switcher" sidebar where multiple independent data streams exist.
- When you need to avoid the complexity of a backend database for simple client-side persistence.

**Keywords:** localStorage, React State, Component Remounting, Session Management  **Domains:** frontend, react, css

## Preconditions
- Existing React project structure with `./frontend/src/App.jsx` and `./frontend/src/components/ChatInterface.jsx`.
- Requirement for client-side persistence without a backend database.

## Workflow
1. **Initialize Task Tracking**: Use `TodoWrite` to list the implementation steps for conversation history and session switching.
2. **Determine Persistence Strategy**: Confirm the use of `localStorage` for storing JSON-serialized conversation objects.
3. **Implement App Logic**: Update `./frontend/src/App.jsx` to manage the list of conversations and the `activeId` state.
4. **Create Sidebar UI**: Build `./frontend/src/components/Sidebar.jsx` to allow users to select or create new sessions.
5. **Update Chat Interface**: Modify `./frontend/src/components/ChatInterface.jsx` to accept the active conversation data and apply a unique `key` prop.
6. **Apply Styling**: Update `./frontend/src/index.css` to handle the sidebar layout (e.g., flexbox or grid).
7. **Finalize**: Verify that switching sessions in the sidebar correctly updates the chat view and that data persists after a manual page refresh.

## Rules
### Always
- **Use the 'key' prop with a unique ID when switching items** — *Why*: Forces React to discard the old component instance and remount a new one with fresh internal state. — *Effect*: Prevents state leakage (e.g., text from Chat A appearing in the input box of Chat B).

### Prefer
- **Use browser localStorage for simple client-side persistence** — *Why*: Zero-setup, persists across refreshes, and avoids backend complexity for single-user apps. — *Effect*: Data survives page refreshes without requiring a database.

## Code Examples
### Correct Approach
```jsx
// In App.jsx
function App() {
  const [activeId, setActiveId] = useState('session-1');

  return (
    <div className="app-container">
      <Sidebar onSelect={setActiveId} />
      {/* The 'key' prop ensures the component resets completely on ID change */}
      <ChatInterface key={activeId} sessionId={activeId} />
    </div>
  );
}
```
Using the `key` prop tied to the `activeId` ensures that `ChatInterface` internal states (like a message input string) are wiped clean when the user clicks a different session.

### Incorrect Approach (Avoid)
```jsx
// In App.jsx
function App() {
  const [activeId, setActiveId] = useState('session-1');

  return (
    <div className="app-container">
      <Sidebar onSelect={setActiveId} />
      {/* WRONG: Missing 'key' prop */}
      <ChatInterface sessionId={activeId} />
    </div>
  );
}
```
Without the `key` prop, if `ChatInterface` has a local state like `const [text, setText] = useState('')`, the text typed into Session 1 will remain in the input box when the user switches to Session 2 because React reuses the same component instance.

## Common Mistakes
- **State Leakage**: Forgetting the `key` prop on the main display component, causing data from one session to "bleed" into the next.
- **JSON Parse Errors**: Failing to wrap `localStorage.getItem` in a try/catch or providing a fallback, which crashes the app if the stored data is corrupted or empty.

## Success Indicators
- Sidebar component allows selection of different conversations.
- App correctly manages and saves multiple conversation objects to `localStorage`.
- UI layout reflects the active conversation data immediately upon selection.
- All `TodoWrite` tasks are marked as complete.
