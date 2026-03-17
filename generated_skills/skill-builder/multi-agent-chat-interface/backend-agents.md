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
