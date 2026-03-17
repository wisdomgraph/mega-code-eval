/**
 * useAgents.js
 *
 * Custom React hook that manages:
 *  - Fetching the list of available agents from the backend
 *  - Tracking which agent is currently active
 *  - Persisting the active agent selection to localStorage
 *  - Storing per-agent conversation history in localStorage
 *
 * Usage:
 *   const {
 *     agents,           // array of { id, name, description }
 *     activeAgent,      // the currently selected agent object
 *     setActiveAgent,   // call with an agent object to switch agents
 *     history,          // conversation history for the active agent
 *     addMessage,       // append a { role, parts } message to active agent history
 *     clearHistory,     // clear history for the active agent
 *     loading,          // true while fetching the agents list
 *     error,            // fetch error string or null
 *   } = useAgents();
 */

import { useState, useEffect, useCallback } from "react";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";

// localStorage keys
const ACTIVE_AGENT_KEY = "active_agent_id";
const historyKey = (agentId) => `chat_history_${agentId}`;

/**
 * Load per-agent chat history from localStorage.
 * Returns an empty array if nothing is stored yet.
 *
 * @param {string} agentId
 * @returns {{ role: string, parts: string[] }[]}
 */
function loadHistory(agentId) {
  try {
    const raw = localStorage.getItem(historyKey(agentId));
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

/**
 * Persist per-agent chat history to localStorage.
 *
 * @param {string} agentId
 * @param {{ role: string, parts: string[] }[]} messages
 */
function saveHistory(agentId, messages) {
  try {
    localStorage.setItem(historyKey(agentId), JSON.stringify(messages));
  } catch (e) {
    // localStorage can throw if storage quota is exceeded
    console.warn("Could not save chat history to localStorage:", e);
  }
}

export function useAgents() {
  const [agents, setAgents] = useState([]);
  const [activeAgent, setActiveAgentState] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch agent list from the backend on mount
  useEffect(() => {
    let cancelled = false;

    async function fetchAgents() {
      try {
        const res = await fetch(`${API_BASE}/agents`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();

        if (cancelled) return;

        setAgents(data);

        // Restore the previously selected agent from localStorage,
        // falling back to the first agent in the list
        const savedId = localStorage.getItem(ACTIVE_AGENT_KEY);
        const restored = data.find((a) => a.id === savedId) ?? data[0] ?? null;

        if (restored) {
          setActiveAgentState(restored);
          setHistory(loadHistory(restored.id));
        }
      } catch (err) {
        if (!cancelled) setError(err.message);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    fetchAgents();
    return () => {
      cancelled = true;
    };
  }, []);

  /**
   * Switch the active agent.
   * Saves the selection to localStorage and loads that agent's history.
   *
   * @param {{ id: string, name: string, description: string }} agent
   */
  const setActiveAgent = useCallback((agent) => {
    localStorage.setItem(ACTIVE_AGENT_KEY, agent.id);
    setActiveAgentState(agent);
    setHistory(loadHistory(agent.id));
  }, []);

  /**
   * Append a message to the active agent's history and persist it.
   *
   * @param {{ role: string, parts: string[] }} message
   */
  const addMessage = useCallback(
    (message) => {
      if (!activeAgent) return;
      setHistory((prev) => {
        const updated = [...prev, message];
        saveHistory(activeAgent.id, updated);
        return updated;
      });
    },
    [activeAgent]
  );

  /**
   * Clear the conversation history for the active agent.
   */
  const clearHistory = useCallback(() => {
    if (!activeAgent) return;
    localStorage.removeItem(historyKey(activeAgent.id));
    setHistory([]);
  }, [activeAgent]);

  return {
    agents,
    activeAgent,
    setActiveAgent,
    history,
    addMessage,
    clearHistory,
    loading,
    error,
  };
}
