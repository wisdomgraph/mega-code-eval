---
name: react-multi-chat-sessions
description: Implement persistent multi-session chat functionality in React using localStorage
---

# React Multi-Session Chat with Persistence

## Overview

This guide demonstrates how to build a multi-session chat interface in React where users can create, switch between, and persist chat conversations using browser localStorage.

## Architecture

Use a sessions object to manage multiple chats, with each session containing messages and metadata. Persist everything to localStorage on each update and restore on mount.

## State Structure

```javascript
const [sessions, setSessions] = useState({
  'session-1': {
    id: 'session-1',
    name: 'General Chat',
    messages: [{ id: 1, text: 'Hello!', sender: 'user', timestamp: Date.now() }],
    createdAt: Date.now()
  }
});
const [activeSessionId, setActiveSessionId] = useState('session-1');
```

## Core Implementation

```javascript
import { useState, useEffect } from 'react';

const STORAGE_KEY = 'chat-sessions';

function ChatApp() {
  const [sessions, setSessions] = useState(() => {
    // Load from localStorage on mount
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved ? JSON.parse(saved) : {
      'session-1': {
        id: 'session-1',
        name: 'Chat 1',
        messages: [],
        createdAt: Date.now()
      }
    };
  });
  
  const [activeSessionId, setActiveSessionId] = useState(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved);
      return Object.keys(parsed)[0];
    }
    return 'session-1';
  });

  // Persist to localStorage whenever sessions change
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
  }, [sessions]);

  const createSession = () => {
    const newId = `session-${Date.now()}`;
    setSessions(prev => ({
      ...prev,
      [newId]: {
        id: newId,
        name: `Chat ${Object.keys(prev).length + 1}`,
        messages: [],
        createdAt: Date.now()
      }
    }));
    setActiveSessionId(newId);
  };

  const sendMessage = (text) => {
    setSessions(prev => ({
      ...prev,
      [activeSessionId]: {
        ...prev[activeSessionId],
        messages: [
          ...prev[activeSessionId].messages,
          {
            id: Date.now(),
            text,
            sender: 'user',
            timestamp: Date.now()
          }
        ]
      }
    }));
  };

  const deleteSession = (sessionId) => {
    setSessions(prev => {
      const updated = { ...prev };
      delete updated[sessionId];
      return updated;
    });
    // Switch to another session if deleting active one
    if (sessionId === activeSessionId) {
      const remainingSessions = Object.keys(sessions).filter(id => id !== sessionId);
      setActiveSessionId(remainingSessions[0] || null);
    }
  };

  return (
    <div className="chat-app">
      <SessionList 
        sessions={sessions}
        activeId={activeSessionId}
        onSelect={setActiveSessionId}
        onCreate={createSession}
        onDelete={deleteSession}
      />
      <ChatWindow 
        session={sessions[activeSessionId]}
        onSendMessage={sendMessage}
      />
    </div>
  );
}
```

## Session List Component

```javascript
function SessionList({ sessions, activeId, onSelect, onCreate, onDelete }) {
  return (
    <div className="session-list">
      <button onClick={onCreate}>+ New Chat</button>
      {Object.values(sessions).map(session => (
        <div 
          key={session.id}
          className={activeId === session.id ? 'active' : ''}
          onClick={() => onSelect(session.id)}
        >
          {session.name}
          <button onClick={(e) => {
            e.stopPropagation();
            onDelete(session.id);
          }}>×</button>
        </div>
      ))}
    </div>
  );
}
```

## Best Practices

1. **Initialize from localStorage** – Use lazy initial state to avoid unnecessary reads.
2. **Debounce writes** – For large chat histories, consider debouncing localStorage updates.
3. **Handle quota errors** – Wrap localStorage calls in try-catch to handle quota exceeded errors.
4. **Validate stored data** – Check that loaded data has expected structure before using it.
5. **Limit storage size** – Consider limiting messages per session or total sessions to prevent hitting localStorage limits (typically 5-10MB).

## Common Pitfalls

- Don't store functions or non-serializable data in sessions.
- Always provide fallback values when loading from storage.
- Remember localStorage is synchronous—avoid storing huge objects.