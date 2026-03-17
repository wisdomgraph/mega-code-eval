"""
FastAPI router for agent-aware chat endpoints.

Save this file as: routers/agents.py

Mount it in main.py with:
    from routers.agents import router as agents_router
    app.include_router(agents_router, prefix="/api")

This gives you:
    GET  /api/agents          -> list all agents (no system prompts)
    POST /api/agents/chat     -> chat with a specific agent via Gemini
"""

import os
from typing import Any

import google.generativeai as genai
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# Import from agents_config.py (must be in the same package / on PYTHONPATH)
from agents_config import get_agent, get_all_agents

router = APIRouter(tags=["agents"])

# Configure the Gemini client once at module load time.
# Set GEMINI_API_KEY in your environment or .env file.
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

# Gemini model to use — swap to "gemini-1.5-pro" for higher-quality responses
GEMINI_MODEL = "gemini-1.5-flash"


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    """A single message in the conversation history."""

    role: str = Field(..., description="Either 'user' or 'model'")
    parts: list[str] = Field(..., description="List of text parts in the message")


class AgentChatRequest(BaseModel):
    """Request body for POST /api/agents/chat."""

    agent_id: str = Field(
        ...,
        description="ID of the agent to chat with (e.g., 'nutritionist')",
    )
    message: str = Field(..., description="The user's latest message")
    history: list[ChatMessage] = Field(
        default_factory=list,
        description=(
            "Conversation history so far (excluding the current message). "
            "Send the full history on every request — the backend is stateless."
        ),
    )


class AgentChatResponse(BaseModel):
    """Response body for POST /api/agents/chat."""

    reply: str = Field(..., description="The agent's response text")
    agent_id: str = Field(..., description="Echo of the agent_id that was used")


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/agents")
def list_agents() -> list[dict[str, Any]]:
    """
    Return all available agents with their id, name, and description.
    System prompts are intentionally excluded.
    """
    return get_all_agents()


@router.post("/agents/chat", response_model=AgentChatResponse)
async def chat_with_agent(request: AgentChatRequest) -> AgentChatResponse:
    """
    Send a message to a specific agent and receive a reply.

    The backend is stateless — the frontend is responsible for storing and
    sending the full conversation history on each request.

    The agent's system prompt is injected server-side so it is never exposed
    to the client.
    """
    # 1. Validate the agent ID
    agent = get_agent(request.agent_id)
    if agent is None:
        raise HTTPException(
            status_code=404,
            detail=f"Agent '{request.agent_id}' not found. "
            f"Call GET /api/agents to see available agents.",
        )

    # 2. Build the Gemini model with the agent's system prompt
    model = genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        system_instruction=agent["system_prompt"],
    )

    # 3. Convert stored history to Gemini's expected format
    gemini_history = [
        {"role": msg.role, "parts": msg.parts}
        for msg in request.history
    ]

    # 4. Start a chat session with the existing history
    chat_session = model.start_chat(history=gemini_history)

    # 5. Send the new user message and await the reply
    try:
        response = chat_session.send_message(request.message)
    except Exception as exc:
        # Surface Gemini API errors as a 502 so the frontend can handle them
        raise HTTPException(
            status_code=502,
            detail=f"Gemini API error: {str(exc)}",
        ) from exc

    return AgentChatResponse(
        reply=response.text,
        agent_id=request.agent_id,
    )
