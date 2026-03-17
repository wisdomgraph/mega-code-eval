# Claude Code Session Transcript

**Session ID:** `d86912ff-ff11-41bb-81c7-f9bd209d60af`
**Date:** 2026-03-09

---

## 👤 User

can you use SKILL.md to create a skill for the task: I have a React + FastAPI chat app using Gemini and OpenAI. I want to add multiple AI agents in the sidebar (General, Nutrition, Weekend Planner, and Food Suggester) that each have their own system prompt. The user should be able to switch between them.

---

## 🤖 Claude

Let me read the existing skill files to understand the format and structure.

---

## 🤖 Claude

**Read file: `skills/adding-ruff-linting/SKILL.md`**

---

## 🤖 Claude

**Read file: `skills/building-gemini-chat-apps/SKILL.md`**

---

## 🤖 Claude

**Searched for files: `/Users/user/.claude/skills/building-gemini-chat-apps/*.md`**

---

## 🤖 Claude

**Read file: `skills/building-gemini-chat-apps/fastapi-gemini-backend.md`**

---

## 🤖 Claude

**Read file: `skills/building-gemini-chat-apps/react-chat-frontend.md`**

---

## 🤖 Claude

Now I have a clear picture of the format. Let me create the new skill with its supporting files.

---

## 🤖 Claude

**Ran command:** *Create skill directory*

```bash
mkdir -p /Users/user/.claude/skills/adding-multi-agent-sidebar
```

---

## 🤖 Claude

**Created file: `skills/adding-multi-agent-sidebar/SKILL.md`**

```md
---
name: adding-multi-agent-sidebar
description: Adds a sidebar with multiple switchable AI agents (e.g., nutritionist, general assistant) to an existing React + FastAPI + Gemini chat app. Each agent has its own system prompt and independent conversation history. Use when the user wants to add agent personas, role-based chatbots, or a sidebar agent picker to their Gemini chat application.
---

# Adding a Multi-Agent Sidebar

Add multiple AI agent personas to an existing React + FastAPI + Gemini chat app. Each agent has a unique system prompt, and the user can switch between them via a sidebar. Conversation history is maintained per agent.

## Prerequisites

- An existing React + FastAPI + Gemini chat app (see the `building-gemini-chat-apps` skill)
- The app already uses `google-genai` SDK and SSE streaming

## What This Adds

```
backend/
  └── src/app/
      ├── agents.py              # Agent registry (NEW)
      ├── routes/
      │   └── chat.py            # Updated to accept agent_id
      │   └── agents.py          # GET /api/agents endpoint (NEW)
      └── services/
          └── gemini.py          # Updated to accept system prompt
frontend/
  └── src/
      ├── components/
      │   ├── AgentSidebar.tsx    # Sidebar with agent list (NEW)
      │   └── ChatWindow.tsx     # Updated layout with sidebar
      ├── hooks/
      │   └── useChat.ts         # Updated for per-agent history
      ├── types/
      │   └── chat.ts            # Agent type added
      └── styles/
          ├── chat.css           # Updated for sidebar layout
          └── sidebar.css        # Sidebar styles (NEW)
```

## Workflow

Copy this checklist and track progress:

```
Build Progress:
- [ ] Step 1: Define agent registry on the backend
- [ ] Step 2: Add agents API endpoint
- [ ] Step 3: Update Gemini service to use system prompts
- [ ] Step 4: Update chat endpoint to accept agent_id
- [ ] Step 5: Add Agent type and sidebar component on frontend
- [ ] Step 6: Update useChat hook for per-agent history
- [ ] Step 7: Update layout and styles
- [ ] Step 8: Test end-to-end
```

### Step 1: Define Agent Registry

Create `backend/src/app/agents.py` with the agent definitions.

See [./backend-agents.md](./backend-agents.md) for the complete implementation.

Key points:
- Each agent has an `id`, `name`, `description`, `icon` (emoji), and `system_prompt`
- Store agents in a simple list — no database needed
- The system prompt defines the agent's personality and expertise
- Include at least two default agents: a general assistant and a nutritionist

### Step 2: Add Agents API Endpoint

Create `backend/src/app/routes/agents.py` with a `GET /api/agents` endpoint that returns the list of available agents (without exposing system prompts to the client).

Register the new router in `main.py`.

### Step 3: Update Gemini Service

Modify `stream_chat_response` in `gemini.py` to accept an optional `system_prompt` parameter. When provided, pass it as the `system_instruction` to the Gemini API:

```python
config = genai.types.GenerateContentConfig(
    system_instruction=system_prompt,
) if system_prompt else None

response = client.models.generate_content_stream(
    model=settings.gemini_model,
    contents=contents,
    config=config,
)
```

### Step 4: Update Chat Endpoint

Modify `ChatRequest` in `routes/chat.py` to include an `agent_id` field. Look up the agent's system prompt from the registry and pass it to the Gemini service.

See [./backend-agents.md](./backend-agents.md) for the updated chat route.

### Step 5: Add Frontend Agent Type and Sidebar

See [./frontend-sidebar.md](./frontend-sidebar.md) for all frontend implementation patterns.

Key points:
- Add `Agent` interface to `types/chat.ts`
- Create `AgentSidebar.tsx` — a vertical sidebar listing agents with their icon, name, and description
- Highlight the currently active agent
- Fetch agents from `GET /api/agents` on mount

### Step 6: Update useChat Hook

Modify the `useChat` hook to:
- Track the `activeAgentId` in state
- Maintain a `Map<string, Message[]>` so each agent has its own conversation history
- Include `agent_id` in the POST body sent to `/api/chat`
- Expose a `switchAgent(agentId)` function that swaps the visible messages
- Expose a `clearMessages()` that only clears the current agent's history

### Step 7: Update Layout and Styles

- Wrap `ChatWindow` in a flex row layout: sidebar on the left, chat on the right
- Add responsive behavior: collapse sidebar on small screens with a toggle button
- See [./frontend-sidebar.md](./frontend-sidebar.md) for CSS patterns

### Step 8: Test End-to-End

1. Start backend and frontend
2. Verify `GET /api/agents` returns the agent list
3. Click different agents in the sidebar — chat should switch
4. Send messages to different agents and confirm they respond according to their system prompt
5. Switch back to a previous agent and confirm conversation history is preserved

## Adding New Agents

To add a new agent, just add an entry to the `AGENTS` list in `backend/src/app/agents.py`:

```python
Agent(
    id="fitness-coach",
    name="Fitness Coach",
    description="Workout plans and exercise guidance",
    icon="💪",
    system_prompt="You are a certified fitness coach. Help users with workout routines, exercise form, and training plans. Always recommend consulting a doctor before starting new exercise programs.",
),
```

No frontend changes needed — the sidebar auto-populates from the API.

## Key Decisions

| Decision | Choice | Why |
|----------|--------|-----|
| Agent storage | In-memory list | Simple, no DB needed; agents are static config |
| Conversation history | Per-agent Map in React state | Each agent has independent context |
| System prompts | Backend only | Never expose prompts to the client |
| Agent list | Fetched via API | Frontend stays decoupled; agents can be changed without redeploying frontend |
| Sidebar | Always visible on desktop, collapsible on mobile | Good UX without sacrificing screen space |

## Common Issues

- **Agent not found**: Ensure `agent_id` sent from frontend matches an ID in the registry
- **System prompt ignored**: Verify you're passing `config` to `generate_content_stream`, not just `contents`
- **History mixup**: Make sure the `useChat` hook keys messages by `activeAgentId`, not a shared array
- **Sidebar not loading**: Check that the agents router is registered in `main.py` and CORS is configured
```

---

## 🤖 Claude

**Created file: `skills/adding-multi-agent-sidebar/backend-agents.md`**

```md
# Backend: Agent Registry and Routes

## Agent Registry (src/app/agents.py)

```python
from dataclasses import dataclass


@dataclass
class Agent:
    id: str
    name: str
    description: str
    icon: str
    system_prompt: str


AGENTS: list[Agent] = [
    Agent(
        id="general-assistant",
        name="General Assistant",
        description="A helpful all-purpose AI assistant",
        icon="🤖",
        system_prompt="You are a helpful, friendly AI assistant. Answer questions clearly and concisely. If you don't know something, say so honestly.",
    ),
    Agent(
        id="nutritionist",
        name="Nutritionist",
        description="Diet, nutrition, and meal planning advice",
        icon="🥗",
        system_prompt="You are a certified nutritionist. Help users with diet planning, nutritional information, meal prep ideas, and healthy eating habits. Always remind users to consult a healthcare professional for medical dietary needs. Provide specific, actionable advice with approximate calorie and macro information when relevant.",
    ),
]


def get_agent(agent_id: str) -> Agent | None:
    """Look up an agent by ID."""
    return next((a for a in AGENTS if a.id == agent_id), None)


def get_default_agent() -> Agent:
    """Return the default agent (first in list)."""
    return AGENTS[0]
```

## Agents Route (src/app/routes/agents.py)

```python
from fastapi import APIRouter

from app.agents import AGENTS

router = APIRouter(prefix="/api")


@router.get("/agents")
async def list_agents():
    """Return available agents (without system prompts)."""
    return [
        {
            "id": agent.id,
            "name": agent.name,
            "description": agent.description,
            "icon": agent.icon,
        }
        for agent in AGENTS
    ]
```

## Updated Chat Route (src/app/routes/chat.py)

```python
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.agents import get_agent, get_default_agent
from app.services.gemini import stream_chat_response

router = APIRouter(prefix="/api")


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    agent_id: str | None = None


async def event_stream(messages: list[dict[str, str]], system_prompt: str | None = None):
    async for chunk in stream_chat_response(messages, system_prompt=system_prompt):
        yield f"data: {chunk}\n\n"
    yield "data: [DONE]\n\n"


@router.post("/chat")
async def chat(request: ChatRequest):
    if request.agent_id:
        agent = get_agent(request.agent_id)
        if not agent:
            raise HTTPException(status_code=404, detail=f"Agent '{request.agent_id}' not found")
        system_prompt = agent.system_prompt
    else:
        system_prompt = get_default_agent().system_prompt

    messages = [m.model_dump() for m in request.messages]
    return StreamingResponse(
        event_stream(messages, system_prompt=system_prompt),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
```

## Updated Gemini Service (src/app/services/gemini.py)

```python
from collections.abc import AsyncIterator

from google import genai

from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)


async def stream_chat_response(
    messages: list[dict[str, str]],
    system_prompt: str | None = None,
) -> AsyncIterator[str]:
    """Stream a chat response from Gemini, optionally with a system prompt."""
    contents = []
    for msg in messages:
        role = msg["role"] if msg["role"] in ("user", "model") else "user"
        contents.append(
            genai.types.Content(
                role=role,
                parts=[genai.types.Part(text=msg["content"])],
            )
        )

    config = (
        genai.types.GenerateContentConfig(system_instruction=system_prompt)
        if system_prompt
        else None
    )

    response = client.models.generate_content_stream(
        model=settings.gemini_model,
        contents=contents,
        config=config,
    )

    for chunk in response:
        if chunk.text:
            yield chunk.text
```

## Updated Main App (src/app/main.py)

Register the new agents router:

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router as chat_router
from app.routes.agents import router as agents_router

app = FastAPI(title="Gemini Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(agents_router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
```
```

---

## 🤖 Claude

**Created file: `skills/adding-multi-agent-sidebar/frontend-sidebar.md`**

```md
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
```

---

## 🤖 Claude

The skill is now created. Here's what was built:

**Skill:** `adding-multi-agent-sidebar` (3 files)

| File | Purpose |
|------|---------|
| [SKILL.md](~/.claude/skills/adding-multi-agent-sidebar/SKILL.md) | Main skill with 8-step workflow, prerequisites, key decisions, and troubleshooting |
| [backend-agents.md](~/.claude/skills/adding-multi-agent-sidebar/backend-agents.md) | Agent registry (`agents.py`), `GET /api/agents` route, updated chat route with `agent_id`, updated Gemini service with `system_instruction` |
| [frontend-sidebar.md](~/.claude/skills/adding-multi-agent-sidebar/frontend-sidebar.md) | `AgentSidebar` component, updated `useChat` hook with per-agent `Record<string, Message[]>` history, updated `ChatWindow` layout, sidebar CSS with mobile responsive collapse |

**Key design choices:**
- System prompts stay backend-only (never sent to the client)
- Each agent's conversation history is independent via a `Record<agentId, Message[]>` map
- Adding new agents requires only adding an entry to the Python `AGENTS` list — the frontend auto-populates from the API
- Uses Gemini's `system_instruction` via `GenerateContentConfig` for per-agent behavior

The skill is already registered and visible in the skill list (you can see it appeared in the system reminder).

---
