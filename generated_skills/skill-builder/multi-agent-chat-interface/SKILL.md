---
name: multi-agent-chat-interface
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
