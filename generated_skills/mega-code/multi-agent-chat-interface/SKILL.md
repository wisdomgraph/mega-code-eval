---
name: multi-agent-chat-interface
description: |
  A workflow for adding specialized agent tabs (e.g., nutrition, general) to a React sidebar and integrating system prompts into Python-based Gemini and OpenAI services.
---

# React and Python LLM Agent Sidebar Integration

This skill covers the end-to-end process of implementing a multi-agent chat interface. It involves configuring agent metadata in the frontend for UI rendering while centralizing the core LLM logic and system prompts in a FastAPI backend to ensure security and consistency across different providers like Gemini and OpenAI.

## When to Use
- When adding specialized agent personas (e.g., "Weekend Planner", "Nutritionist") to an existing chat application.
- When you need to synchronize UI state (sidebar tabs) with backend LLM system prompts.

**Keywords:** LLM, System Prompts, React Sidebar, FastAPI, Gemini, OpenAI  **Domains:** api-design, css, python, react, architecture, llm-integration, fastapi

## Preconditions
- FastAPI backend with existing chat models and services.
- React frontend with `Sidebar.jsx` and `ChatInterface.jsx` components.
- Python environment with `.venv/bin/ruff` installed for linting.
- Existing frontend agent registry in `frontend/src/agents.js`.

## Workflow
1. **Initialize Tracking**: Use `TodoWrite` to create a roadmap for the agent feature implementation.
2. **Define Frontend Config**: Update `frontend/src/agents.js` with UI-specific metadata (icons, labels, IDs).
3. **Analyze UI Components**: Read `Sidebar.jsx` and `App.jsx` to plan state management for the active agent.
4. **Implement UI & State**: Edit React components to handle agent selection and pass the `agentId` to the chat interface.
5. **Update Backend Logic**: Modify Python services to accept a `system_prompt` or `agent_type` and map it to the LLM provider's specific API.
6. **Verify Quality**: Run `.venv/bin/ruff check` on backend files to ensure no syntax errors were introduced.
7. **Style Interface**: Apply CSS in `index.css` for active agent badges and sidebar tab styling.

## Rules
### Always
- **Centralize system prompts in the backend** — *Why*: Ensures security of sensitive prompts and maintains consistent behavior across Gemini and OpenAI. — *Effect*: Prevents exposure of internal logic to the client.
- **Run `.venv/bin/ruff check <path>` after edits** — *Why*: Ensures code adheres to project linting standards and catches syntax errors early. — *Effect*: Maintains a clean codebase and prevents style violations.
- **Maintain a frontend agent registry in `frontend/src/agents.js`** — *Why*: Allows for rapid UI updates and display changes without backend redeployments. — *Effect*: Decouples visual representation from execution logic.
- **Remove unused source files after refactoring** — *Why*: Prevents confusion and the use of stale data. — *Effect*: Reduces technical debt.

## Code Examples
### Correct Approach
```python
# backend/agents.py - The Source of Truth
AGENT_PROMPTS = {
    "nutritionist": "You are a certified nutritionist. Focus on caloric density.",
    "general": "You are a helpful assistant."
}

# backend/services.py
def get_chat_response(agent_id: str, user_input: str):
    prompt = AGENT_PROMPTS.get(agent_id, AGENT_PROMPTS["general"])
    # Pass prompt to Gemini/OpenAI logic
    return openai.ChatCompletion.create(messages=[{"role": "system", "content": prompt}, ...])
```
*This centralizes logic in the backend while allowing the frontend to simply send an ID.*

### Incorrect Approach (Avoid)
```javascript
// frontend/src/ChatInterface.jsx - AVOID THIS
const systemPrompt = "You are a nutritionist..."; // Hardcoded in frontend

const sendMessage = async (text) => {
  await fetch('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message: text, prompt: systemPrompt }) // Security risk
  });
}
```
*Hardcoding prompts in the frontend exposes your prompt engineering logic to the user and makes it difficult to update across multiple platforms.*

## Common Mistakes
- **Hardcoding Prompts in Service Calls**: Developers often put the system string directly in the OpenAI call. This causes drift between Gemini and OpenAI implementations. Always use a central `agents.py` mapping.
- **Ignoring Ruff Failures**: Skipping `.venv/bin/ruff check` often leads to CI/CD failures due to simple trailing whitespace or unused imports in the FastAPI routers.

## Success Indicators
- Gemini and OpenAI services both respect the selected agent's system prompt.
- Active agent is visually identified via a badge in the chat header.
- Sidebar successfully switches between specialized agents.
- Python code passes `.venv/bin/ruff check` without errors.
