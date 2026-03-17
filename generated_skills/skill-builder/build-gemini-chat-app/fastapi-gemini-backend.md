# FastAPI + Gemini Backend Patterns

## Config (src/app/config.py)

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    gemini_api_key: str
    gemini_model: str = "gemini-2.0-flash"

    model_config = {"env_file": ".env"}


settings = Settings()
```

## Gemini Service (src/app/services/gemini.py)

```python
from google import genai
from collections.abc import AsyncIterator

from app.config import settings

client = genai.Client(api_key=settings.gemini_api_key)


async def stream_chat_response(
    messages: list[dict[str, str]],
) -> AsyncIterator[str]:
    """Stream a chat response from Gemini.

    messages: list of {"role": "user"|"model", "content": "..."}
    """
    # Build contents for the Gemini API
    contents = []
    for msg in messages:
        role = msg["role"] if msg["role"] in ("user", "model") else "user"
        contents.append(
            genai.types.Content(
                role=role,
                parts=[genai.types.Part(text=msg["content"])],
            )
        )

    response = client.models.generate_content_stream(
        model=settings.gemini_model,
        contents=contents,
    )

    for chunk in response:
        if chunk.text:
            yield chunk.text
```

## Chat Route (src/app/routes/chat.py)

```python
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.gemini import stream_chat_response

router = APIRouter(prefix="/api")


class Message(BaseModel):
    role: str  # "user" or "model"
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


async def event_stream(messages: list[dict[str, str]]):
    async for chunk in stream_chat_response(messages):
        # SSE format: each event is "data: ...\n\n"
        yield f"data: {chunk}\n\n"
    yield "data: [DONE]\n\n"


@router.post("/chat")
async def chat(request: ChatRequest):
    messages = [m.model_dump() for m in request.messages]
    return StreamingResponse(
        event_stream(messages),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
```

## Main App (src/app/main.py)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router

app = FastAPI(title="Gemini Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/api/health")
async def health():
    return {"status": "ok"}
```

## Init File (src/app/__init__.py)

Empty file — required for Python package resolution.

## Running

```bash
cd backend
uv run uvicorn src.app.main:app --reload --port 8000
```

Test the health endpoint:
```bash
curl http://localhost:8000/api/health
```

Test chat (non-streaming):
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"messages": [{"role": "user", "content": "Hello!"}]}'
```
