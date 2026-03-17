# Frontend: Agent Sidebar and Multi-Agent Chat

## Updated Types (src/types/chat.ts)

```typescript
export interface Message {
  id: string;
  role: "user" | "model";
  content: string;
}

export interface Agent {
  id: string;
  name: string;
  description: string;
  icon: string;
}
```

## Updated useChat Hook (src/hooks/useChat.ts)

```typescript
import { useState, useCallback, useRef, useEffect } from "react";
import type { Message, Agent } from "../types/chat";

export function useChat() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [activeAgentId, setActiveAgentId] = useState<string>("");
  const [historyMap, setHistoryMap] = useState<Record<string, Message[]>>({});
  const [isStreaming, setIsStreaming] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  // Fetch available agents on mount
  useEffect(() => {
    fetch("/api/agents")
      .then((res) => res.json())
      .then((data: Agent[]) => {
        setAgents(data);
        if (data.length > 0 && !activeAgentId) {
          setActiveAgentId(data[0].id);
        }
      })
      .catch(console.error);
  }, []);

  const messages = historyMap[activeAgentId] ?? [];

  const setMessages = useCallback(
    (updater: Message[] | ((prev: Message[]) => Message[])) => {
      setHistoryMap((prev) => {
        const current = prev[activeAgentId] ?? [];
        const next =
          typeof updater === "function" ? updater(current) : updater;
        return { ...prev, [activeAgentId]: next };
      });
    },
    [activeAgentId]
  );

  const sendMessage = useCallback(
    async (content: string) => {
      if (!activeAgentId) return;

      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: "user",
        content,
      };

      const currentMessages = historyMap[activeAgentId] ?? [];
      const updatedMessages = [...currentMessages, userMessage];

      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "model",
        content: "",
      };

      setHistoryMap((prev) => ({
        ...prev,
        [activeAgentId]: [...updatedMessages, assistantMessage],
      }));
      setIsStreaming(true);

      try {
        abortRef.current = new AbortController();

        const response = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            messages: updatedMessages.map(({ role, content }) => ({
              role,
              content,
            })),
            agent_id: activeAgentId,
          }),
          signal: abortRef.current.signal,
        });

        if (!response.ok) throw new Error("Chat request failed");

        const reader = response.body!.getReader();
        const decoder = new TextDecoder();
        let accumulated = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const text = decoder.decode(value, { stream: true });
          const lines = text.split("\n");

          for (const line of lines) {
            if (line.startsWith("data: ")) {
              const data = line.slice(6);
              if (data === "[DONE]") break;
              accumulated += data;

              setHistoryMap((prev) => ({
                ...prev,
                [activeAgentId]: (prev[activeAgentId] ?? []).map((msg) =>
                  msg.id === assistantMessage.id
                    ? { ...msg, content: accumulated }
                    : msg
                ),
              }));
            }
          }
        }
      } catch (error) {
        if ((error as Error).name !== "AbortError") {
          console.error("Chat error:", error);
        }
      } finally {
        setIsStreaming(false);
        abortRef.current = null;
      }
    },
    [activeAgentId, historyMap]
  );

  const stopStreaming = useCallback(() => {
    abortRef.current?.abort();
  }, []);

  const clearMessages = useCallback(() => {
    setHistoryMap((prev) => ({ ...prev, [activeAgentId]: [] }));
  }, [activeAgentId]);

  const switchAgent = useCallback(
    (agentId: string) => {
      if (isStreaming) {
        abortRef.current?.abort();
      }
      setActiveAgentId(agentId);
    },
    [isStreaming]
  );

  return {
    agents,
    activeAgentId,
    messages,
    isStreaming,
    sendMessage,
    stopStreaming,
    clearMessages,
    switchAgent,
  };
}
```

## AgentSidebar Component (src/components/AgentSidebar.tsx)

```tsx
import type { Agent } from "../types/chat";
import "../styles/sidebar.css";

interface Props {
  agents: Agent[];
  activeAgentId: string;
  onSelect: (agentId: string) => void;
}

export function AgentSidebar({ agents, activeAgentId, onSelect }: Props) {
  return (
    <aside className="agent-sidebar">
      <h2 className="sidebar-title">Agents</h2>
      <ul className="agent-list">
        {agents.map((agent) => (
          <li key={agent.id}>
            <button
              className={`agent-item ${agent.id === activeAgentId ? "active" : ""}`}
              onClick={() => onSelect(agent.id)}
            >
              <span className="agent-icon">{agent.icon}</span>
              <div className="agent-info">
                <span className="agent-name">{agent.name}</span>
                <span className="agent-description">{agent.description}</span>
              </div>
            </button>
          </li>
        ))}
      </ul>
    </aside>
  );
}
```

## Updated ChatWindow (src/components/ChatWindow.tsx)

```tsx
import { MessageList } from "./MessageList";
import { ChatInput } from "./ChatInput";
import { AgentSidebar } from "./AgentSidebar";
import { useChat } from "../hooks/useChat";
import "../styles/chat.css";

export function ChatWindow() {
  const {
    agents,
    activeAgentId,
    messages,
    isStreaming,
    sendMessage,
    stopStreaming,
    clearMessages,
    switchAgent,
  } = useChat();

  const activeAgent = agents.find((a) => a.id === activeAgentId);

  return (
    <div className="app-layout">
      <AgentSidebar
        agents={agents}
        activeAgentId={activeAgentId}
        onSelect={switchAgent}
      />
      <div className="chat-window">
        <div className="chat-header">
          <h1>{activeAgent ? `${activeAgent.icon} ${activeAgent.name}` : "Chat"}</h1>
          <button onClick={clearMessages} className="clear-btn">
            Clear
          </button>
        </div>
        <MessageList messages={messages} isStreaming={isStreaming} />
        <ChatInput
          onSend={sendMessage}
          onStop={stopStreaming}
          isStreaming={isStreaming}
        />
      </div>
    </div>
  );
}
```

## Sidebar Styles (src/styles/sidebar.css)

```css
.agent-sidebar {
  width: 260px;
  min-width: 260px;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
  background: #fafafa;
  height: 100vh;
  overflow-y: auto;
}

.sidebar-title {
  font-size: 0.9rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #666;
  padding: 1.25rem 1rem 0.75rem;
  margin: 0;
}

.agent-list {
  list-style: none;
  margin: 0;
  padding: 0 0.5rem;
}

.agent-item {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  width: 100%;
  padding: 0.75rem;
  border: none;
  border-radius: 8px;
  background: transparent;
  cursor: pointer;
  text-align: left;
  transition: background 0.15s;
}

.agent-item:hover {
  background: #eee;
}

.agent-item.active {
  background: #e3f0ff;
}

.agent-icon {
  font-size: 1.5rem;
  line-height: 1;
  flex-shrink: 0;
}

.agent-info {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  min-width: 0;
}

.agent-name {
  font-weight: 600;
  font-size: 0.9rem;
  color: #222;
}

.agent-description {
  font-size: 0.78rem;
  color: #888;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

@media (max-width: 768px) {
  .agent-sidebar {
    position: fixed;
    left: -260px;
    top: 0;
    z-index: 100;
    transition: left 0.2s;
    box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
  }

  .agent-sidebar.open {
    left: 0;
  }
}
```

## Updated Chat Styles (src/styles/chat.css)

Add the app-layout wrapper and adjust the chat-window:

```css
.app-layout {
  display: flex;
  height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
}

.chat-window {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-width: 0;
}

/* ... keep all existing chat styles below unchanged ... */
```

Remove the `max-width: 800px`, `margin: 0 auto`, `height: 100vh`, and `font-family` from the old `.chat-window` rule since those are now on `.app-layout` or the flex child.
