---
name: build-gemini-chat-app
description: |
  Develops a full-stack LLM chat interface using FastAPI and React. It focuses on integrating the Google Gemini SDK while maintaining clean architectural separation between models and services.
---

# FastAPI and React Gemini LLM Interface Development

This skill provides a structured approach to building a modern chat application. It leverages FastAPI for a high-performance backend, React for a responsive frontend, and the `google-genai` SDK for state-of-the-art language model integration. The workflow emphasizes dependency management with `uv` and robust package configuration to avoid common build pitfalls.

## When to Use
- When initiating a new project that requires a Python-based backend and a React-based frontend for LLM interactions.
- When migrating an existing LLM integration from older SDKs (like `google-generativeai`) to the modern `google-genai` package.
- When building multi-package projects where backend and frontend logic reside in the same repository.

**Keywords:** FastAPI, React, Gemini, LLM, uv, google-genai, Python, JavaScript
**Domains:** backend, frontend, architecture, ai-integration

## Preconditions
- `uv` must be installed for Python environment and dependency management.
- A valid Gemini API key must be available in the environment configuration.
- The project should follow a router-based architecture (e.g., `./backend/routers/chat.py`).

## Workflow
1. **Environment Discovery:** Inspect the root directory for existing `.env` and `pyproject.toml` files to understand the current configuration context.
2. **Task Initialization:** Use `TodoWrite` to create a roadmap for backend services, frontend components, and integration checkpoints.
3. **Directory Scaffolding:** Create the necessary folder structure using `mkdir -p` for `./backend/routers`, `./backend/models`, `./backend/services`, and `./frontend/src/components`.
4. **Backend Implementation:** Develop the FastAPI application, isolating LLM logic into dedicated service files (e.g., `gemini.py`).
5. **SDK Migration/Integration:** Ensure the `google.genai` package is used for all Gemini interactions.
6. **Build Configuration:** Explicitly define package discovery in `pyproject.toml` to prevent flat-layout conflicts.
7. **Dependency Installation:** Run `uv pip install -e .` to synchronize the local environment with the defined dependencies.
8. **Frontend Development:** Build the React UI with centralized state management in `App.jsx` and specialized chat components.

## Rules

### Always
- **Use the `google.genai` package** — *Why*: It is the currently supported SDK providing access to the latest features — *Effect*: Ensures long-term compatibility and access to new Gemini capabilities.
- **Explicitly set packages in `pyproject.toml`** — *Why*: Setuptools fails when it finds multiple potential root packages (like `backend` and `frontend`) in a flat layout — *Effect*: Guarantees successful package installation and build stability.
- **Run `uv pip install -e .` after dependency changes** — *Why*: To pick up newly added packages or local modules in the development environment — *Effect*: Prevents `ImportError` during application runtime.
- **Read file content immediately after an `Edit` failure** — *Why*: Tools often fail if the search block doesn't match the file exactly due to hidden characters or line endings — *Effect*: Allows for immediate correction of the search context.

### Never
- **Rely on automatic discovery in flat-layouts with multiple packages** — *Why*: Ambiguity leads to build backend failures — *Effect*: Prevents "Multiple top-level packages discovered" errors.
- **Mix LLM provider logic with API routing logic** — *Why*: Harder to maintain and test — *Effect*: Improved maintainability through separation of concerns.

### Prefer
- **Use `mkdir -p <path>`** — *Why*: It is idempotent and ensures parent directories are created without throwing errors if they already exist — *Effect*: Clean and safe directory setup.
- **Organize logic into `models/` and `services/`** — *Why*: Provides a clear structure for scaling the application — *Effect*: Easier to add new LLM providers (like OpenAI) in the future.

## Code Examples

### Correct Approach
**pyproject.toml (Explicit Discovery)**
```toml
[build-system]
requires = ["setuptools >= 61.0"]
build-backend = "setuptools.build_meta"

[tool.setuptools]
packages = ["backend"]
```
*Explicitly defining the package prevents the build system from getting confused by the `frontend` folder.*

### Incorrect Approach (Avoid)
**pyproject.toml (Implicit/Default)**
```toml
[project]
name = "my-llm-app"
version = "0.1.0"
# No [tool.setuptools] section
```
*In a project with both `backend/` and `frontend/` folders at the root, this will cause a build failure because setuptools cannot decide which folder is the primary Python package.*

## Common Mistakes
- **Using `google.generativeai`**: This is the older SDK. Always use `google.genai` for new projects to avoid deprecation issues.
- **Missing `__init__.py`**: Forgetting to initialize `backend/models` or `backend/services` as Python packages, leading to import failures even if the path is correct.

## Success Indicators
- All tasks in the `TodoWrite` list are marked as complete.
- The backend router successfully communicates with Gemini using the `google.genai` SDK.
- The frontend UI renders the chat interface and model selector without console errors.
- `uv pip install -e .` completes without "Multiple top-level packages" warnings.
