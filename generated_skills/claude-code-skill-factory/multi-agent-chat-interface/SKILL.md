---
name: multi-agent-chat-interface
description: Generates complete FastAPI backend and React frontend code for adding switchable AI agent personas to an existing chat application using the Gemini API
---

# React + Python LLM Agent Integration

This skill produces complete, ready-to-paste implementation code for adding multiple switchable AI agent personas to a React + FastAPI chat application. Each agent has its own hardcoded system prompt and personality. Users can switch between agents from a sidebar without losing their current conversation context.

The generated code targets a specific stack: React with useState/useEffect, FastAPI with APIRouter, Gemini API, and localStorage for persistence. No database or authentication is required.

## Capabilities

- **Agent config module**: A single Python file defining all four agent personas with their system prompts, IDs, display names, and descriptions
- **FastAPI agents router**: A complete `/agents` APIRouter file exposing endpoints to list agents and chat with a selected agent
- **React AgentSidebar component**: A sidebar that lists all available agents and highlights the active one
- **React useAgents hook**: A custom hook encapsulating agent state, localStorage persistence, and the active-agent switching logic
- **React ChatWindow component**: A chat UI that is aware of the currently selected agent and sends the correct agent ID with each message
- **Conversation reset handling**: Logic to optionally clear or preserve chat history when switching agents
- **General Assistant routing hints**: System prompt logic that instructs the General Assistant to recommend switching to a specialist agent when relevant

## Input Requirements

When invoking this skill, provide:
- Confirmation of your current file structure (which files you already have, e.g., `main.py`, `routers/chat.py`, `src/App.jsx`)
- Whether you want conversations to reset when switching agents, or persist per-agent (default: persist per-agent in localStorage)
- Any naming preferences for API routes (default: `/api/agents`)

If no additional context is provided, the skill uses the defaults described in this file.

## Output Formats

The skill produces:
- `agents_config.py` - Python agent definitions
- `routers/agents.py` - FastAPI router with two endpoints
- `AgentSidebar.jsx` - React sidebar component
- `useAgents.js` - React custom hook
- `ChatWindow.jsx` - React chat component integrated with agent selection
- Inline comments explaining every non-obvious decision

## How to Use

"Hey Claude, I just added the react-python-llm-agent-integration skill. I have an existing FastAPI + React Gemini chat app. Generate all the files I need to add switchable agent personas to the sidebar."

"Hey Claude, I just added the react-python-llm-agent-integration skill. My FastAPI app uses routers/ for separate route files and my React app uses useState. Give me the complete implementation for multi-agent support."

## Scripts

- `agents_config.py`: Defines the four hardcoded agent personas with their system prompts
- `routers/agents.py`: FastAPI APIRouter exposing GET /agents and POST /agents/chat

## Best Practices

1. Keep `agents_config.py` as the single source of truth for all agent definitions - never scatter agent data across multiple files
2. Always send the `agent_id` from the frontend with every chat request so the backend can look up the correct system prompt
3. Store the active agent ID in localStorage under a stable key (e.g., `active_agent_id`) so the selection survives page refreshes
4. Store per-agent conversation history under separate keys (e.g., `chat_history_nutritionist`) to avoid mixing context
5. The General Assistant system prompt should explicitly name the other agents so Gemini can reference them by name in its responses
6. When switching agents, scroll the chat window to the bottom and show a small UI indicator (e.g., "Now chatting with Nutritionist") so the user knows the switch happened

## Limitations

- This skill targets the exact stack described: React hooks, FastAPI APIRouter, Gemini API, localStorage. Output will need adaptation for Next.js, Redux, a different LLM provider, or a database-backed setup
- System prompts are hardcoded in Python. Adding a UI to create or edit agents is out of scope for this skill
- No streaming support is included in the generated code. Streaming requires additional changes to both the FastAPI endpoint and the React fetch logic
- localStorage has a ~5 MB limit per origin. Long conversations across four agents can approach this limit over time
