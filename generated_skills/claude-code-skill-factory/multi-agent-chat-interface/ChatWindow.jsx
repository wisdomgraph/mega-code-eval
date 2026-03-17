/**
 * ChatWindow.jsx
 *
 * A full-featured chat UI that sends messages to the currently active agent.
 *
 * Props:
 *   activeAgent  {Object|null}  - The currently selected agent from useAgents
 *   history      {Array}        - Conversation history [{ role, parts }]
 *   onNewMessage {Function}     - Called with each new { role, parts } message
 *                                 (both user and model turns) so the parent can persist them
 *
 * The component is intentionally self-contained:
 *  - Manages its own input state and sending state
 *  - Auto-scrolls to the latest message
 *  - Shows a "Now chatting with <Agent>" banner when activeAgent changes
 *  - Sends { agent_id, message, history } to POST /api/agents/chat
 *
 * Styling uses plain inline styles — replace with your CSS/Tailwind as needed.
 */

import { useState, useEffect, useRef } from "react";

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";

const styles = {
  container: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    background: "#181825",
    color: "#cdd6f4",
    height: "100vh",
    overflow: "hidden",
  },
  agentBanner: {
    padding: "10px 20px",
    background: "#313244",
    fontSize: "13px",
    color: "#cba6f7",
    fontWeight: 500,
    borderBottom: "1px solid #45475a",
    display: "flex",
    alignItems: "center",
    gap: "8px",
  },
  messageList: {
    flex: 1,
    overflowY: "auto",
    padding: "20px",
    display: "flex",
    flexDirection: "column",
    gap: "12px",
  },
  messageBubble: {
    maxWidth: "75%",
    padding: "10px 14px",
    borderRadius: "12px",
    fontSize: "14px",
    lineHeight: 1.6,
    whiteSpace: "pre-wrap",
    wordBreak: "break-word",
  },
  userBubble: {
    alignSelf: "flex-end",
    background: "#cba6f7",
    color: "#1e1e2e",
    borderBottomRightRadius: "4px",
  },
  modelBubble: {
    alignSelf: "flex-start",
    background: "#313244",
    color: "#cdd6f4",
    borderBottomLeftRadius: "4px",
  },
  roleLabel: {
    fontSize: "11px",
    fontWeight: 600,
    marginBottom: "4px",
    opacity: 0.7,
  },
  inputRow: {
    display: "flex",
    gap: "8px",
    padding: "16px 20px",
    borderTop: "1px solid #313244",
    background: "#1e1e2e",
  },
  textInput: {
    flex: 1,
    background: "#313244",
    border: "1px solid #45475a",
    borderRadius: "8px",
    padding: "10px 14px",
    color: "#cdd6f4",
    fontSize: "14px",
    outline: "none",
    resize: "none",
    fontFamily: "inherit",
  },
  sendButton: {
    background: "#cba6f7",
    color: "#1e1e2e",
    border: "none",
    borderRadius: "8px",
    padding: "10px 18px",
    fontWeight: 600,
    fontSize: "14px",
    cursor: "pointer",
    alignSelf: "flex-end",
    transition: "opacity 0.15s",
  },
  sendButtonDisabled: {
    opacity: 0.4,
    cursor: "not-allowed",
  },
  switchNotice: {
    alignSelf: "center",
    background: "#45475a",
    color: "#bac2de",
    fontSize: "12px",
    borderRadius: "12px",
    padding: "4px 14px",
    fontStyle: "italic",
  },
  errorText: {
    color: "#f38ba8",
    fontSize: "13px",
    padding: "8px 20px",
  },
};

export default function ChatWindow({ activeAgent, history = [], onNewMessage }) {
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [apiError, setApiError] = useState(null);
  const [switchNotice, setSwitchNotice] = useState(null);

  const messagesEndRef = useRef(null);
  const prevAgentIdRef = useRef(null);

  // Auto-scroll to the latest message whenever history changes
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [history]);

  // Show a brief notice when the user switches agents
  useEffect(() => {
    if (!activeAgent) return;
    if (prevAgentIdRef.current && prevAgentIdRef.current !== activeAgent.id) {
      setSwitchNotice(`Switched to ${activeAgent.name}`);
      const timer = setTimeout(() => setSwitchNotice(null), 3000);
      return () => clearTimeout(timer);
    }
    prevAgentIdRef.current = activeAgent.id;
  }, [activeAgent]);

  async function handleSend() {
    const trimmed = input.trim();
    if (!trimmed || sending || !activeAgent) return;

    setApiError(null);

    // Optimistically append the user's message
    const userMessage = { role: "user", parts: [trimmed] };
    onNewMessage(userMessage);
    setInput("");
    setSending(true);

    try {
      const res = await fetch(`${API_BASE}/agents/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          agent_id: activeAgent.id,
          message: trimmed,
          // Send history WITHOUT the message we just added — the backend
          // will receive the new message as the `message` field separately
          history: history,
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: res.statusText }));
        throw new Error(err.detail ?? `HTTP ${res.status}`);
      }

      const data = await res.json();
      const modelMessage = { role: "model", parts: [data.reply] };
      onNewMessage(modelMessage);
    } catch (err) {
      setApiError(err.message);
    } finally {
      setSending(false);
    }
  }

  function handleKeyDown(e) {
    // Send on Enter, allow newline with Shift+Enter
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  }

  return (
    <div style={styles.container}>
      {/* Agent banner */}
      <div style={styles.agentBanner}>
        <span>Chatting with</span>
        <strong>{activeAgent?.name ?? "..."}</strong>
      </div>

      {/* Message list */}
      <div style={styles.messageList}>
        {history.map((msg, idx) => {
          const isUser = msg.role === "user";
          return (
            <div
              key={idx}
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: isUser ? "flex-end" : "flex-start",
              }}
            >
              <div style={styles.roleLabel}>
                {isUser ? "You" : activeAgent?.name ?? "Agent"}
              </div>
              <div
                style={{
                  ...styles.messageBubble,
                  ...(isUser ? styles.userBubble : styles.modelBubble),
                }}
              >
                {msg.parts.join("")}
              </div>
            </div>
          );
        })}

        {/* Agent-switch notice */}
        {switchNotice && (
          <div style={styles.switchNotice}>{switchNotice}</div>
        )}

        {/* Sending indicator */}
        {sending && (
          <div
            style={{
              ...styles.messageBubble,
              ...styles.modelBubble,
              opacity: 0.5,
              fontStyle: "italic",
            }}
          >
            {activeAgent?.name ?? "Agent"} is typing...
          </div>
        )}

        {/* Scroll anchor */}
        <div ref={messagesEndRef} />
      </div>

      {/* API error */}
      {apiError && (
        <div style={styles.errorText}>Error: {apiError}</div>
      )}

      {/* Input row */}
      <div style={styles.inputRow}>
        <textarea
          style={styles.textInput}
          rows={1}
          placeholder={`Message ${activeAgent?.name ?? "agent"}... (Enter to send)`}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={sending || !activeAgent}
        />
        <button
          style={{
            ...styles.sendButton,
            ...(sending || !input.trim() ? styles.sendButtonDisabled : {}),
          }}
          onClick={handleSend}
          disabled={sending || !input.trim() || !activeAgent}
        >
          {sending ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
}
