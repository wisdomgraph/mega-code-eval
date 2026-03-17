---
name: ruff-fastapi-setup
description: |
  Integrate Ruff for high-performance Python linting and import sorting. Use this skill to enforce code cleanliness and maintainable architecture in FastAPI or general Python projects using uv.
---

# Python Ruff Linting and Import Ordering Integration

This skill provides a standardized workflow for implementing Ruff into a Python project. It focuses on automating code quality checks, ensuring consistent import ordering, and maintaining a clean separation between data models and logic.

## When to Use
- **New Project Setup**: When initializing a Python project and establishing linting standards.
- **Code Quality Audits**: When existing codebases require automated cleanup or standardized import sorting.
- **CI/CD Preparation**: Before finalizing tasks to ensure code adheres to project style guidelines.

**Keywords:** ruff, linting, python, uv, imports, pydantic  **Domains:** python, linting, devops, backend

## Preconditions
- Python environment supporting `uv` for package management.
- Project contains a `pyproject.toml` file.
- Source code is located in a target directory (e.g., `./backend`).
- A virtual environment exists with Ruff accessible at `.venv/bin/ruff`.

## Workflow
1. **Analyze Configuration**: Read `./pyproject.toml` to identify existing dependencies and ensure compatibility.
2. **Install Ruff**: Use `uv add --dev ruff` to add Ruff as a development dependency.
3. **Initial Scan**: Execute `.venv/bin/ruff check <path>` to identify existing violations.
4. **Automated Fix**: Apply `ruff check <path> --fix` to resolve auto-fixable issues like unused imports or incorrect sorting.
5. **Architectural Alignment**: Move Pydantic models/schemas to a dedicated `./backend/models/` directory to separate data definitions from routing logic.
6. **Script Integration**: Add helper scripts to `pyproject.toml` for simplified future execution.
7. **Final Verification**: Run a final check to ensure a zero-violation state before completion.

## Rules
### Always
- **Use Ruff for Python linting** — *Why*: Enforces project-wide standards with significantly higher performance than legacy tools — *Effect*: Maintains a clean and consistent codebase.
- **Run `.venv/bin/ruff check <path>`** — *Why*: Identifies syntax and style violations before they reach production — *Effect*: Prevents regressions and syntax errors.
- **Move Pydantic models to a dedicated `models/` folder** — *Why*: Separates routing logic from data definitions — *Effect*: Results in a cleaner architecture and better maintainability.
- **Ensure linting is clean before task completion** — *Why*: Maintains high code quality standards — *Effect*: Code consistently adheres to project style guidelines.

### Prefer
- **Use `uv add --dev ruff`** — *Why*: Manages development tools separately from production dependencies — *Effect*: Keeps production environments lean.
- **Use `ruff check <path> --fix`** — *Why*: Automatically resolves fixable issues like import ordering — *Effect*: Reduces manual effort for code cleanup.

## Code Examples
### Correct Approach
```bash
# Install ruff
uv add --dev ruff

# Run check and fix
.venv/bin/ruff check ./backend --fix

# Expected Output if clean:
# All checks passed!
```
*This approach uses the project's virtual environment and automated fixing to ensure compliance efficiently.*

### Incorrect Approach (Avoid)
```python
# ./backend/routers/agents.py
from pydantic import BaseModel
import os
import sys
# Logic and Models mixed in one file
class AgentInfo(BaseModel):
    name: str
```
*Avoid mixing Pydantic models directly in router files and ignoring import order. This leads to circular dependencies and messy architecture.*

## Common Mistakes
- **Missing pyproject.toml**: Ruff may fail or use incorrect defaults if the configuration file is missing or malformed.
- **Manual Fixes Only**: Attempting to manually sort imports instead of using `--fix`, which is error-prone and time-consuming.
- **Ignoring .venv Path**: Running a global `ruff` instead of the project-specific `.venv/bin/ruff`, leading to version mismatches.

## Success Indicators
- Ruff is listed in `pyproject.toml` under development dependencies.
- Command `.venv/bin/ruff check ./backend` returns success with no issues.
- Pydantic models are successfully relocated to `./backend/models/`.
- Import statements are alphabetically sorted and grouped correctly.
