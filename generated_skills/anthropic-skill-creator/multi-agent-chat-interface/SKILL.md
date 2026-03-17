---
name: multi-agent-chat-interface
description: >
  Add multiple switchable AI agents (each with their own persona, system prompt,
  and chat history) to a React + FastAPI chat application that uses an LLM like Gemini or OpenAI.
  Use this skill whenever the user wants to add AI personas, characters, specialists, or
  role-based assistants to their chat app — even if they don't say "agent" explicitly.
  Also trigger when the user asks about sidebar navigation for different chat modes,
  switching between AI personalities, or giving their chatbot multiple roles.
---

# Multi-Agent Chat Integration

Add multiple AI agents with distinct personas to a React + FastAPI chat app. Each agent
gets its own system prompt and independent conversation history, and users switch between
them via a sidebar.

## Overview

This skill walks through building a complete multi-agent system across both backend and
frontend. The architecture is intentionally simple — agents are defined in a Python config
file (no database needed), the API is stateless, and conversation history lives in the
browser's localStorage.

## Step 1: Explore and inventory the existing project

Before writing any code, read the user's project to build a checklist of what already
exists vs. what needs to be created. This step is critical — many projects will already
have some or all of the agent infrastructure in place.

Specifically, check for:
- **Backend agent config**: Is there already a file defining agents with system prompts
  (e.g., an `agents.py` with a list of agent objects)? If yes, skip Step 2 entirely —
  just modify the existing agents if the user wants different personas.
- **Agent API endpoint**: Is there already a `GET /api/agents` route? If yes, don't
  recreate it.
- **Chat route with agent_id**: Does the chat endpoint already accept an `agent_id`
  parameter and pass the system prompt to the LLM? If yes, skip Step 3.
- **Frontend sidebar/agent UI**: Does a sidebar or agent-switching component already
  exist? If yes, extend it rather than creating a new one.
- **Conversation management**: How does the frontend manage state and persistence?
  Does it already tag conversations with an agent ID?

After this inventory, only implement the steps below that are actually missing.
Rewriting working code that already exists wastes time and risks introducing bugs.
Adapt all patterns to fit the user's actual file structure and coding style — don't
assume specific file names, discover them.

## Step 2: Define agents on the backend

> **Skip this step** if the project already has agent definitions with system prompts.
> If agents exist but the user wants different personas, just update the existing
> agent entries — don't recreate the file or surrounding infrastructure.

Create an agent configuration file (e.g., `backend/agents.py`) with a simple data
structure for each agent:

```python
from dataclasses import dataclass

@dataclass
class Agent:
    id: str           # URL-safe identifier, e.g. "nutrition"
    name: str         # Display name, e.g. "Nutrition Coach"
    emoji: str        # Visual identifier for the sidebar
    system_prompt: str  # The persona instructions sent to the LLM

AGENTS: list[Agent] = [
    Agent(
        id="general",
        name="General Assistant",
        emoji="💬",
        system_prompt="You are a helpful, friendly assistant. ..."
    ),
    Agent(
        id="nutrition",
        name="Nutrition Coach",
        emoji="🥗",
        system_prompt="You are a knowledgeable nutrition coach. ..."
    ),
    # Add more agents here
]

def get_agent(agent_id: str) -> Agent:
    """Look up an agent by ID, falling back to 'general' if not found."""
    return next((a for a in AGENTS if a.id == agent_id), AGENTS[0])
```

**Why this pattern works:** A flat list of dataclasses is easy to read, easy to extend
(just add another entry), and doesn't require a database. The `get_agent` fallback
prevents crashes from stale or invalid agent IDs.

### Expose agents via API

Add a `GET /api/agents` endpoint that returns agent metadata (id, name, emoji) — but
NOT the system prompts, since those are backend-only:

```python
# backend/models/agents.py
from pydantic import BaseModel

class AgentInfo(BaseModel):
    id: str
    name: str
    emoji: str

# backend/routers/agents.py
from fastapi import APIRouter
from backend.agents import AGENTS
from backend.models.agents import AgentInfo

router = APIRouter()

@router.get("/agents", response_model=list[AgentInfo])
async def list_agents():
    return [AgentInfo(id=a.id, name=a.name, emoji=a.emoji) for a in AGENTS]
```

Register this router in `main.py` with the appropriate prefix.

## Step 3: Wire agent selection into the chat endpoint

> **Skip this step** if the chat route already accepts `agent_id` and passes the
> agent's system prompt to the LLM service.

Modify the chat request model to accept an `agent_id` field:

```python
class ChatRequest(BaseModel):
    message: str
    model: str = "gemini-2.0-flash"
    agent_id: str = "general"
    history: list[Message] = []
```

In the chat route handler, look up the agent and pass its `system_prompt` to the LLM
service:

```python
agent = get_agent(request.agent_id)
# Pass agent.system_prompt as the system instruction to Gemini/OpenAI
```

For **Gemini**, this goes in the `system_instruction` parameter of the chat session.
For **OpenAI**, prepend it as a `{"role": "system", "content": agent.system_prompt}`
message.

## Step 4: Build the sidebar UI

> **Skip this step** if the frontend already has an agent-switching sidebar. If a
> sidebar exists but lacks agent tabs, extend it rather than creating a new component.

Create a `Sidebar` component (or extend the existing one) with two sections:

### Agent selector
Display agents as a grid of buttons. Each shows the emoji and name. The active agent
gets a visual highlight (e.g., a colored border or background). When clicked, switch to
that agent and load its most recent conversation.

```jsx
// Agent tabs
<div className="agent-grid">
  {agents.map(agent => (
    <button
      key={agent.id}
      className={`agent-tab ${activeAgentId === agent.id ? 'active' : ''}`}
      onClick={() => onSelectAgent(agent.id)}
    >
      <span className="agent-emoji">{agent.emoji}</span>
      <span className="agent-name">{agent.name}</span>
    </button>
  ))}
</div>
```

### Conversation list
Below the agent tabs, show conversations filtered to the currently selected agent.
Each conversation displays its title (auto-generated from the first message) and a
delete button.

## Step 5: Manage per-agent conversation history

This is the key architectural decision: each agent maintains its own separate
conversations. In `App.jsx` (or the main state component):

### State structure
```jsx
const [agents, setAgents] = useState([]);
const [conversations, setConversations] = useState([]);  // ALL conversations
const [activeId, setActiveId] = useState(null);
const [activeAgentId, setActiveAgentId] = useState("general");
```

### Conversation object
Each conversation is tagged with its agent:
```js
{
  id: Date.now().toString(),
  title: "New conversation",
  model: selectedModel,
  agentId: activeAgentId,   // Links conversation to its agent
  messages: [],
  createdAt: Date.now(),
  updatedAt: Date.now()
}
```

### Switching agents
When the user clicks a different agent tab:
1. Set `activeAgentId` to the new agent
2. Find the most recent conversation for that agent
3. If none exists, auto-create a new empty conversation
4. Set it as the active conversation

### Persistence
Store all conversations in `localStorage` under a single key. On load, restore them
and activate the first conversation for the default agent.

```jsx
useEffect(() => {
  const saved = localStorage.getItem("chat_conversations");
  if (saved) setConversations(JSON.parse(saved));
}, []);

useEffect(() => {
  localStorage.setItem("chat_conversations", JSON.stringify(conversations));
}, [conversations]);
```

## Step 6: Send agent_id with chat requests

In the `ChatInterface` component, include the active agent ID when posting to the API:

```jsx
const response = await fetch("/api/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    message: input,
    model: selectedModel,
    agent_id: activeAgentId,
    history: messages
  })
});
```

The response streaming logic stays the same — the only change is adding `agent_id` to
the request payload.

## Step 7: Style the sidebar

A few CSS patterns that work well for agent tabs:

```css
.agent-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  padding: 12px;
}

.agent-tab {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 10px 6px;
  border-radius: 8px;
  border: 2px solid transparent;
  background: #2a2a2a;
  cursor: pointer;
  transition: all 0.15s;
}

.agent-tab.active {
  border-color: #3b82f6;
  background: #1e3a5f;
}

.agent-tab:hover:not(.active) {
  background: #333;
}
```

Use a 2-column grid so the sidebar doesn't get too tall. Adjust the gap and padding to
match the app's existing design language.

## Adding a new agent

To add a new agent, just add an entry to the `AGENTS` list in `backend/agents.py`:

```python
Agent(
    id="fitness",
    name="Fitness Coach",
    emoji="💪",
    system_prompt="You are an encouraging fitness coach. ..."
),
```

No other changes needed — the API endpoint picks it up automatically, the frontend
fetches the updated list on load, and conversations are filtered by agent ID.

## Checklist

- [ ] `agents.py` with Agent dataclass and AGENTS list
- [ ] `GET /api/agents` endpoint returning agent metadata
- [ ] Chat request model accepts `agent_id`
- [ ] Chat route passes agent's system_prompt to LLM
- [ ] Sidebar displays agent tabs with active highlighting
- [ ] Conversations tagged with `agentId` and filtered per agent
- [ ] Agent switching loads/creates conversation for selected agent
- [ ] localStorage persistence for all conversations
- [ ] `agent_id` included in frontend chat API calls
