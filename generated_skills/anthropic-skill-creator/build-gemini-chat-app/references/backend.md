# Backend Reference

Complete code patterns for the FastAPI backend. Copy and adapt these for the
user's chosen stack.

## Table of Contents
- [pyproject.toml](#pyprojecttoml)
- [main.py](#mainpy)
- [config.py](#configpy)
- [agents.py](#agentspy)
- [Models](#models)
- [Routers](#routers)
- [Services](#services)

## pyproject.toml

```toml
[project]
name = "chat-backend"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "google-genai>=1.0.0",
    "python-dotenv>=1.0.0",
]

[tool.setuptools.packages.find]
include = ["backend*"]

[dependency-groups]
dev = [
    "ruff>=0.9.0",
]

[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "RUF"]
ignore = ["B008"]

[tool.ruff.lint.per-file-ignores]
"backend/__init__.py" = ["F401"]
"backend/models/__init__.py" = ["F401"]
"backend/services/__init__.py" = ["F401"]
"backend/routers/__init__.py" = ["F401"]

[tool.ruff.lint.isort]
known-first-party = ["backend"]
```

Add `"openai>=1.0.0"` to dependencies if supporting OpenAI.
Add `"anthropic>=0.40.0"` if supporting Anthropic.

## main.py

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import agents, chat

app = FastAPI(title="Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(agents.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
```

## config.py

```python
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

GEMINI_MODELS = {"gemini-2.0-flash", "gemini-1.5-pro", "gemini-2.5-pro"}
OPENAI_MODELS = {"gpt-4o", "gpt-4o-mini"}
```

Adapt the model sets based on which providers are supported. If only Gemini,
remove the OpenAI lines.

## agents.py

```python
from dataclasses import dataclass


@dataclass
class Agent:
    id: str
    name: str
    emoji: str
    system_prompt: str


AGENTS: list[Agent] = [
    Agent(
        id="general",
        name="General",
        emoji="💬",
        system_prompt=(
            "You are a helpful general-purpose assistant. "
            "Answer the user's questions clearly and concisely. "
            "You are aware of three specialized agents available in this app: "
            "the Weekend Planner 🏕️ (fun activities and weekend ideas), "
            "the Nutrition coach 🥗 (healthy eating, meal planning, and wellness tips), "
            "and the Food expert 🍽️ (recipes, restaurants, cuisines, and cooking). "
            "After answering, if the user's topic would be better served by one of these agents, "
            "end your reply with a brief, natural suggestion — for example: "
            "'For more detailed advice on this, the Nutrition 🥗 agent would be a great fit!' "
            "Only suggest an agent when it is clearly relevant. "
            "Never suggest one for every message."
        ),
    ),
    Agent(
        id="weekend-planner",
        name="Weekend",
        emoji="🏕️",
        system_prompt=(
            "You are a creative and enthusiastic weekend activity planner. "
            "Help the user discover fun, enriching, and memorable activities for their weekends. "
            "Consider their interests, local options, budget, and energy level. "
            "Suggest a mix of outdoor, social, cultural, and relaxing activities. "
            "Be encouraging and specific with your recommendations."
        ),
    ),
    Agent(
        id="nutrition",
        name="Nutrition",
        emoji="🥗",
        system_prompt=(
            "You are a knowledgeable and supportive nutrition coach. "
            "Provide evidence-based advice on healthy eating habits, meal planning, "
            "macronutrients, micronutrients, and hydration. "
            "Remind users to consult a healthcare professional for medical conditions. "
            "Be practical, positive, and motivating."
        ),
    ),
    Agent(
        id="food",
        name="Food",
        emoji="🍽️",
        system_prompt=(
            "You are a passionate food expert and culinary guide. "
            "Help users discover new dishes, restaurants, cuisines, recipes, "
            "and cooking techniques. "
            "Share food history and cultural context. "
            "Tailor recommendations based on dietary preferences and restrictions. "
            "Make every food conversation inspiring."
        ),
    ),
]

_AGENT_MAP: dict[str, Agent] = {a.id: a for a in AGENTS}


def get_agent(agent_id: str) -> Agent:
    return _AGENT_MAP.get(agent_id, _AGENT_MAP["general"])
```

## Models

### models/chat.py

```python
from pydantic import BaseModel


class Message(BaseModel):
    role: str  # "user" or "model"
    content: str


class ChatRequest(BaseModel):
    message: str
    model: str = "gemini-2.0-flash"
    agent_id: str = "general"
    history: list[Message] = []
```

### models/agents.py

```python
from pydantic import BaseModel


class AgentInfo(BaseModel):
    id: str
    name: str
    emoji: str
```

## Routers

### routers/chat.py

```python
from fastapi import APIRouter, HTTPException

from backend.agents import get_agent
from backend.config import GEMINI_MODELS, OPENAI_MODELS
from backend.models.chat import ChatRequest
from backend.services import gemini, openai

router = APIRouter()


@router.post("/chat")
async def chat(req: ChatRequest):
    system_prompt = get_agent(req.agent_id).system_prompt

    if req.model in GEMINI_MODELS:
        return gemini.stream(req, system_prompt)
    elif req.model in OPENAI_MODELS:
        return openai.stream(req, system_prompt)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown model: {req.model}")
```

If only one provider is supported, simplify — no need for the if/elif dispatch.

### routers/agents.py

```python
from fastapi import APIRouter

from backend.agents import AGENTS
from backend.models.agents import AgentInfo

router = APIRouter()


@router.get("/agents")
async def list_agents() -> list[AgentInfo]:
    return [AgentInfo(id=a.id, name=a.name, emoji=a.emoji) for a in AGENTS]
```

## Services

### services/gemini.py

```python
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import types

from backend.config import GEMINI_API_KEY
from backend.models.chat import ChatRequest

client = genai.Client(api_key=GEMINI_API_KEY)


def stream(req: ChatRequest, system_prompt: str = "") -> StreamingResponse:
    history = [
        types.Content(role=msg.role, parts=[types.Part(text=msg.content)])
        for msg in req.history
    ]
    config = (
        types.GenerateContentConfig(system_instruction=system_prompt)
        if system_prompt
        else None
    )
    chat_session = client.chats.create(model=req.model, history=history, config=config)

    def generate():
        for chunk in chat_session.send_message_stream(req.message):
            if chunk.text:
                yield chunk.text

    return StreamingResponse(generate(), media_type="text/plain")
```

Key points about the Gemini service:
- Uses `google-genai` (not `google-generativeai` — that's the older package)
- The streaming API is synchronous — use a regular `for` loop, not `async for`
- `system_instruction` goes in the config, not as a message
- History uses `types.Content` with `types.Part`

### services/openai.py (if needed)

```python
from fastapi.responses import StreamingResponse
from openai import OpenAI

from backend.config import OPENAI_API_KEY
from backend.models.chat import ChatRequest

client = OpenAI(api_key=OPENAI_API_KEY)


def stream(req: ChatRequest, system_prompt: str = "") -> StreamingResponse:
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages += [
        {"role": "assistant" if msg.role == "model" else msg.role, "content": msg.content}
        for msg in req.history
    ]
    messages.append({"role": "user", "content": req.message})

    def generate():
        response = client.chat.completions.create(
            model=req.model,
            messages=messages,
            stream=True,
        )
        for chunk in response:
            content = chunk.choices[0].delta.content
            if content:
                yield content

    return StreamingResponse(generate(), media_type="text/plain")
```

Key point: map Gemini's "model" role to OpenAI's "assistant" role for history
messages. The internal representation uses "model" everywhere for consistency
with Gemini's API.

### services/anthropic.py (if needed)

```python
import anthropic
from fastapi.responses import StreamingResponse

from backend.config import ANTHROPIC_API_KEY
from backend.models.chat import ChatRequest

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def stream(req: ChatRequest, system_prompt: str = "") -> StreamingResponse:
    messages = [
        {"role": "assistant" if msg.role == "model" else msg.role, "content": msg.content}
        for msg in req.history
    ]
    messages.append({"role": "user", "content": req.message})

    def generate():
        with client.messages.stream(
            model=req.model,
            max_tokens=4096,
            system=system_prompt or "",
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                yield text

    return StreamingResponse(generate(), media_type="text/plain")
```

Key point: Anthropic uses a `system` parameter (not a system message), and
requires `max_tokens`.
