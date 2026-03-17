"""
generate_backend.py

Prints or writes the FastAPI backend files for the Gemini Chat App.
Useful when you want to regenerate a single layer without re-running
the full scaffold.

Usage:
    python generate_backend.py                  # print to stdout
    python generate_backend.py --write ./backend  # write files to ./backend/
"""

import argparse
from pathlib import Path


# ---------------------------------------------------------------------------
# Backend file contents (mirrors scaffold_project.py templates)
# ---------------------------------------------------------------------------

FILES: dict[str, str] = {
    "config.py": '''\
"""
config.py

Loads environment variables and initialises the Gemini client.
Import `settings` and `gemini_model` from this module everywhere else.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL: str = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
ALLOWED_ORIGINS: list[str] = os.environ.get(
    "ALLOWED_ORIGINS", "http://localhost:5173"
).split(",")

if not GEMINI_API_KEY:
    raise EnvironmentError(
        "GEMINI_API_KEY is not set. "
        "Create a .env file based on .env.example and add your key."
    )

genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel(model_name=GEMINI_MODEL)
''',

    "chat.py": '''\
"""
chat.py

Business logic for the chat feature.
Handles conversation history and streams Gemini responses as SSE events.
"""

from typing import AsyncGenerator
from sse_starlette.sse import ServerSentEvent
from config import gemini_model


async def stream_gemini_response(
    history: list[dict],
    user_message: str,
) -> AsyncGenerator[ServerSentEvent, None]:
    """
    Append the new user message to history, call Gemini with streaming,
    and yield each token as an SSE event.

    Args:
        history: List of previous turns in Gemini `contents` format.
                 Each item is {"role": "user"|"model", "parts": ["text"]}
        user_message: The latest message from the user.

    Yields:
        ServerSentEvent with delta text or a [DONE] sentinel.
    """
    contents = history + [{"role": "user", "parts": [user_message]}]

    try:
        response = await gemini_model.generate_content_async(
            contents,
            stream=True,
        )
        async for chunk in response:
            if chunk.text:
                yield ServerSentEvent(data=chunk.text)

        yield ServerSentEvent(data="[DONE]")

    except Exception as exc:  # noqa: BLE001
        yield ServerSentEvent(data=f"[ERROR] {exc}")
''',

    "main.py": '''\
"""
main.py

FastAPI application entry point.
Exposes a single POST /chat/stream endpoint that streams Gemini replies via SSE.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from config import ALLOWED_ORIGINS
from chat import stream_gemini_response

app = FastAPI(title="Gemini Chat API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatTurn(BaseModel):
    role: str
    parts: list[str]


class ChatRequest(BaseModel):
    history: list[ChatTurn] = []
    message: str


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/chat/stream")
async def chat_stream(body: ChatRequest) -> EventSourceResponse:
    """Stream a Gemini reply for the given message and conversation history."""
    history = [turn.model_dump() for turn in body.history]
    return EventSourceResponse(stream_gemini_response(history, body.message))
''',

    ".env.example": '''\
# Copy this file to .env and fill in your values.
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
ALLOWED_ORIGINS=http://localhost:5173
''',

    "pyproject.toml": '''\
[project]
name = "gemini-chat-backend"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.111.0",
    "uvicorn[standard]>=0.29.0",
    "google-generativeai>=0.7.0",
    "python-dotenv>=1.0.0",
    "sse-starlette>=2.1.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
''',
}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def print_all() -> None:
    for filename, content in FILES.items():
        separator = "=" * 60
        print(f"\n{separator}")
        print(f"FILE: {filename}")
        print(separator)
        print(content)


def write_all(target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for filename, content in FILES.items():
        path = target_dir / filename
        path.write_text(content, encoding="utf-8")
        print(f"  written  {path}")
    print(f"\nBackend files written to {target_dir}")
    print("\nNext steps:")
    print(f"  cd {target_dir}")
    print("  uv venv && uv sync")
    print("  cp .env.example .env  # then add your GEMINI_API_KEY")
    print("  uv run uvicorn main:app --reload --port 8000")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate FastAPI backend files.")
    parser.add_argument(
        "--write",
        metavar="DIR",
        help="Write files to this directory instead of printing to stdout",
    )
    args = parser.parse_args()

    if args.write:
        write_all(Path(args.write))
    else:
        print_all()


if __name__ == "__main__":
    main()
