# How to Use This Skill

Hey Claude — I just added the "gemini-chat-app-builder" skill. Can you scaffold a full-stack chat app with FastAPI, React, and the Gemini API using uv?

## Example Invocations

**Example 1 — Full scaffold:**
Hey Claude — I just added the "gemini-chat-app-builder" skill. Create a complete project called "my-chat-app" with a FastAPI backend using uv and a React frontend. I have my GEMINI_API_KEY ready.

**Example 2 — Backend only:**
Hey Claude — I just added the "gemini-chat-app-builder" skill. Generate just the FastAPI backend files with Gemini streaming. I already have a React frontend.

**Example 3 — Frontend hook only:**
Hey Claude — I just added the "gemini-chat-app-builder" skill. Give me the React custom hook and ChatWindow component for consuming the SSE streaming endpoint.

**Example 4 — Architecture explanation:**
Hey Claude — I just added the "gemini-chat-app-builder" skill. Explain the project structure and why SSE is used instead of WebSockets for this chat app.

**Example 5 — Run the scaffold script:**
Hey Claude — I just added the "gemini-chat-app-builder" skill. Run scaffold_project.py to generate the project files in my current directory.

## What to Provide

- Project name (optional, default: `gemini-chat-app`)
- Gemini model preference (optional, default: `gemini-1.5-flash`)
- Any styling preference — plain CSS (default) or Tailwind
- Specific features you want (e.g., file upload, system prompt, dark mode)

## What You Will Get

- Complete monorepo directory tree with all files
- `backend/`: FastAPI app with `config.py`, `chat.py`, `main.py`, `pyproject.toml`, `.env.example`
- `frontend/src/`: `App.jsx`, `ChatWindow.jsx`, `useChatStream.js`, CSS, `vite.config.js`
- `.gitignore`, `README.md`, `SETUP.sh` with every command you need
- Step-by-step instructions to run locally with `uv` and `npm`

## Running the Scaffold Script Directly

```bash
# From the skill directory or after installing the skill:
python scaffold_project.py --name my-chat-app --output-dir ~/projects
```

This writes the entire project to `~/projects/my-chat-app/`.
