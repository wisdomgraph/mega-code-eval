"""
React Chat Sessions scaffolding module.
Generates boilerplate file structure and starter code for a multi-session
React chat app with localStorage persistence. No backend required.
"""

import json
import os
from typing import Dict, List, Any, Optional


class ChatSessionsScaffolder:
    """Scaffold a React chat sessions implementation."""

    DEFAULT_STATE_SHAPE = {
        "activeSessonId": "string (UUID)",
        "sessions": {
            "<session-id>": {
                "id": "string (UUID)",
                "title": "string",
                "createdAt": "ISO 8601 timestamp",
                "updatedAt": "ISO 8601 timestamp",
                "messages": [
                    {
                        "id": "string (UUID)",
                        "role": "user | assistant",
                        "content": "string",
                        "timestamp": "ISO 8601 timestamp"
                    }
                ]
            }
        }
    }

    STORAGE_KEY_PREFIX = "chat_sessions_v1"

    def __init__(self, output_dir: str, state_manager: str = "useReducer"):
        """
        Initialize the scaffolder.

        Args:
            output_dir: Directory where generated files will be written
            state_manager: React state approach ('useState', 'useReducer', 'zustand', 'context')
        """
        self.output_dir = output_dir
        self.state_manager = state_manager
        self.generated_files: List[str] = []

    def safe_write(self, relative_path: str, content: str) -> str:
        """
        Write a file to the output directory safely.

        Args:
            relative_path: Path relative to output_dir
            content: File content to write

        Returns:
            Absolute path of the written file
        """
        abs_path = os.path.join(self.output_dir, relative_path)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w", encoding="utf-8") as f:
            f.write(content)
        self.generated_files.append(abs_path)
        return abs_path

    def generate_storage_utils(self) -> str:
        """Generate localStorage utility functions as a JS module."""
        return """\
// src/utils/chatStorage.js
// localStorage utilities for chat session persistence.
// All keys are namespaced to avoid collisions.

const STORAGE_KEY = "chat_sessions_v1";

/**
 * Load all sessions from localStorage.
 * Returns an empty object if data is missing or corrupt.
 */
export function loadSessions() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    return JSON.parse(raw);
  } catch (err) {
    console.warn("[chatStorage] Failed to parse sessions:", err);
    return {};
  }
}

/**
 * Persist all sessions to localStorage.
 * Silently handles QuotaExceededError.
 */
export function saveSessions(sessions) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
  } catch (err) {
    if (err.name === "QuotaExceededError") {
      console.error("[chatStorage] Storage quota exceeded. Consider pruning old sessions.");
    } else {
      console.error("[chatStorage] Failed to save sessions:", err);
    }
  }
}

/**
 * Clear all chat session data from localStorage.
 */
export function clearSessions() {
  localStorage.removeItem(STORAGE_KEY);
}

/**
 * Estimate storage usage in bytes for chat sessions.
 */
export function getStorageUsageBytes() {
  const raw = localStorage.getItem(STORAGE_KEY) || "";
  return new Blob([raw]).size;
}
"""

    def generate_reducer(self) -> str:
        """Generate a useReducer-based sessions reducer."""
        return """\
// src/reducers/sessionsReducer.js
// Manages multi-session chat state with pure reducer functions.

import { v4 as uuidv4 } from "uuid";

export const initialState = {
  activeSessonId: null,
  sessions: {},
};

/**
 * @param {object} state
 * @param {{ type: string, payload?: any }} action
 */
export function sessionsReducer(state, action) {
  switch (action.type) {
    case "CREATE_SESSION": {
      const id = uuidv4();
      const now = new Date().toISOString();
      return {
        ...state,
        activeSessonId: id,
        sessions: {
          ...state.sessions,
          [id]: {
            id,
            title: action.payload?.title || "New Chat",
            createdAt: now,
            updatedAt: now,
            messages: [],
          },
        },
      };
    }

    case "DELETE_SESSION": {
      const { [action.payload.sessionId]: _, ...remaining } = state.sessions;
      const ids = Object.keys(remaining);
      return {
        ...state,
        activeSessonId: ids.length > 0 ? ids[ids.length - 1] : null,
        sessions: remaining,
      };
    }

    case "RENAME_SESSION": {
      const { sessionId, title } = action.payload;
      if (!state.sessions[sessionId]) return state;
      return {
        ...state,
        sessions: {
          ...state.sessions,
          [sessionId]: {
            ...state.sessions[sessionId],
            title,
            updatedAt: new Date().toISOString(),
          },
        },
      };
    }

    case "SWITCH_SESSION": {
      return { ...state, activeSessonId: action.payload.sessionId };
    }

    case "ADD_MESSAGE": {
      const { sessionId, message } = action.payload;
      if (!state.sessions[sessionId]) return state;
      const session = state.sessions[sessionId];
      return {
        ...state,
        sessions: {
          ...state.sessions,
          [sessionId]: {
            ...session,
            updatedAt: new Date().toISOString(),
            messages: [
              ...session.messages,
              { id: uuidv4(), ...message, timestamp: new Date().toISOString() },
            ],
          },
        },
      };
    }

    case "LOAD_FROM_STORAGE": {
      const sessions = action.payload.sessions || {};
      const ids = Object.keys(sessions);
      return {
        activeSessonId: ids.length > 0 ? ids[ids.length - 1] : null,
        sessions,
      };
    }

    default:
      return state;
  }
}
"""

    def generate_hook(self) -> str:
        """Generate a custom React hook that wires state + localStorage."""
        return """\
// src/hooks/useChatSessions.js
// Custom hook: manages session state and keeps localStorage in sync.

import { useReducer, useEffect, useCallback, useRef } from "react";
import { sessionsReducer, initialState } from "../reducers/sessionsReducer";
import { loadSessions, saveSessions } from "../utils/chatStorage";

const SAVE_DEBOUNCE_MS = 300;

export function useChatSessions() {
  const [state, dispatch] = useReducer(sessionsReducer, initialState);
  const saveTimerRef = useRef(null);

  // Hydrate from localStorage on mount
  useEffect(() => {
    const persisted = loadSessions();
    if (Object.keys(persisted).length > 0) {
      dispatch({ type: "LOAD_FROM_STORAGE", payload: { sessions: persisted } });
    }
  }, []);

  // Debounced persist to localStorage on every state change
  useEffect(() => {
    if (saveTimerRef.current) clearTimeout(saveTimerRef.current);
    saveTimerRef.current = setTimeout(() => {
      saveSessions(state.sessions);
    }, SAVE_DEBOUNCE_MS);
    return () => clearTimeout(saveTimerRef.current);
  }, [state.sessions]);

  const createSession = useCallback((title) => {
    dispatch({ type: "CREATE_SESSION", payload: { title } });
  }, []);

  const deleteSession = useCallback((sessionId) => {
    dispatch({ type: "DELETE_SESSION", payload: { sessionId } });
  }, []);

  const renameSession = useCallback((sessionId, title) => {
    dispatch({ type: "RENAME_SESSION", payload: { sessionId, title } });
  }, []);

  const switchSession = useCallback((sessionId) => {
    dispatch({ type: "SWITCH_SESSION", payload: { sessionId } });
  }, []);

  const addMessage = useCallback((sessionId, message) => {
    dispatch({ type: "ADD_MESSAGE", payload: { sessionId, message } });
  }, []);

  const activeSession = state.sessions[state.activeSessonId] || null;

  return {
    sessions: state.sessions,
    activeSession,
    activeSessonId: state.activeSessonId,
    createSession,
    deleteSession,
    renameSession,
    switchSession,
    addMessage,
  };
}
"""

    def generate_state_schema(self) -> Dict[str, Any]:
        """Return the recommended state shape as a dictionary."""
        return self.DEFAULT_STATE_SHAPE

    def scaffold_all(self) -> Dict[str, Any]:
        """
        Generate all boilerplate files.

        Returns:
            Summary of generated files and the recommended state shape
        """
        self.safe_write("src/utils/chatStorage.js", self.generate_storage_utils())
        self.safe_write("src/reducers/sessionsReducer.js", self.generate_reducer())
        self.safe_write("src/hooks/useChatSessions.js", self.generate_hook())

        return {
            "generated_files": self.generated_files,
            "state_manager": self.state_manager,
            "state_shape": self.generate_state_schema(),
            "storage_key": self.STORAGE_KEY_PREFIX,
            "status": "success",
        }


def main():
    """Run the scaffolder from the command line."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Scaffold React multi-session chat app with localStorage persistence"
    )
    parser.add_argument(
        "--output-dir",
        default="./react-chat-app",
        help="Directory to write generated files (default: ./react-chat-app)",
    )
    parser.add_argument(
        "--state-manager",
        choices=["useState", "useReducer", "zustand", "context"],
        default="useReducer",
        help="React state management approach (default: useReducer)",
    )
    args = parser.parse_args()

    scaffolder = ChatSessionsScaffolder(
        output_dir=args.output_dir,
        state_manager=args.state_manager,
    )

    result = scaffolder.scaffold_all()

    print(json.dumps(result, indent=2))
    print(f"\nScaffolding complete. {len(result['generated_files'])} files written to: {args.output_dir}")


if __name__ == "__main__":
    main()
