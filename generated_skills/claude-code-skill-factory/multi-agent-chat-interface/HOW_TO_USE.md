# How to Use This Skill

Hey Claude - I just added the "react-python-llm-agent-integration" skill. I have a React + FastAPI chat app using the Gemini API. Generate all the files I need to add four switchable AI agent personas to the sidebar.

## Example Invocations

**Example 1 - Full generation:**
Hey Claude - I just added the "react-python-llm-agent-integration" skill. My FastAPI app has a `routers/` folder and my React app uses useState/useEffect. Generate the complete multi-agent implementation with the four agents: General Assistant, Nutritionist, Weekend Planner, and Food Agent.

**Example 2 - With existing file context:**
Hey Claude - I just added the "react-python-llm-agent-integration" skill. Here is my current `main.py` and `src/App.jsx`. Show me exactly where to add the new agent router and how to wire the AgentSidebar into my existing layout.

**Example 3 - Customization:**
Hey Claude - I just added the "react-python-llm-agent-integration" skill. I want to add a fifth agent: a Fitness Coach. Generate an updated `agents_config.py` that includes all five agents with appropriate system prompts.

**Example 4 - Troubleshooting:**
Hey Claude - I just added the "react-python-llm-agent-integration" skill. My POST /api/agents/chat is returning a 502 error. Here is the error log. Help me debug it.

## What to Provide

- Your current FastAPI `main.py` or a description of how it is structured (optional but helps with integration advice)
- Your current React `App.jsx` or a description of your component structure (optional)
- Whether you want conversations to reset when switching agents or persist per-agent (default: persist per-agent)
- Your preferred API base URL if not `http://localhost:8000/api`

## What You'll Get

- `agents_config.py` - all four agent personas with system prompts, ready to drop into your FastAPI project
- `routers/agents.py` - two endpoints: GET /api/agents and POST /api/agents/chat
- `useAgents.js` - custom React hook with localStorage persistence and per-agent history
- `AgentSidebar.jsx` - sidebar component that lists agents and highlights the active one
- `ChatWindow.jsx` - chat UI integrated with agent switching, auto-scroll, and typing indicator
- Step-by-step instructions for wiring everything into your existing app

## File Placement Guide

```
your-fastapi-project/
├── main.py                   <- add: app.include_router(agents_router, prefix="/api")
├── agents_config.py          <- new file (drop in project root or a models/ folder)
└── routers/
    ├── chat.py               <- your existing chat router (unchanged)
    └── agents.py             <- new file (rename routers_agents.py to agents.py)

your-react-project/
└── src/
    ├── App.jsx               <- wire in AgentSidebar and ChatWindow
    ├── useAgents.js          <- new file
    ├── AgentSidebar.jsx      <- new file
    └── ChatWindow.jsx        <- new file (replaces or wraps your existing chat component)
```

## Environment Variables

Add to your FastAPI `.env` file:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

Add to your React `.env` file (Vite):
```
VITE_API_BASE=http://localhost:8000/api
```

## CORS Note

If your React dev server runs on a different port than FastAPI, make sure your FastAPI app includes CORS middleware:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # your Vite dev server
    allow_methods=["*"],
    allow_headers=["*"],
)
```
