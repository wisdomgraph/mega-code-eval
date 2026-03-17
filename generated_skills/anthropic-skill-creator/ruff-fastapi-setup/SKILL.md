---
name: ruff-fastapi-setup
description: Add Ruff linting and formatting to a Python project that uses uv and pyproject.toml, then auto-fix all issues. Use this skill whenever the user asks to set up Ruff, add linting to a Python/FastAPI project, fix lint errors, format Python code with Ruff, or mentions "ruff" in the context of a Python project. Also trigger when the user wants to clean up or lint a FastAPI/Flask/Django codebase, even if they don't mention Ruff by name — Ruff is the modern default.
---

# Ruff Linting for Python/FastAPI Projects

## 1. Check existing setup

Read `pyproject.toml` for existing `[tool.ruff]` sections (respect them, only fill gaps), ruff in dev dependencies (skip install if present), and `requires-python` (use for `target-version`). Also check for `ruff.toml` / `.ruff.toml`.

## 2. Install via uv

```bash
uv add --group dev ruff
```

## 3. Configure in pyproject.toml

Only add config that doesn't already exist. Use this as the baseline:

```toml
[tool.ruff]
line-length = 100
target-version = "py313"  # match requires-python

[tool.ruff.lint]
select = ["E", "W", "F", "I", "UP", "B", "RUF"]
ignore = ["B008"]  # FastAPI Depends()/Query()/Body() use function calls in defaults

[tool.ruff.lint.isort]
known-first-party = ["backend"]  # adjust to actual package name

[tool.ruff.lint.per-file-ignores]
"__init__.py" = ["F401"]  # re-exports
```

Adapt `target-version`, `known-first-party`, and per-file-ignores to the project. The B008 ignore is essential for FastAPI.

## 4. Fix and format

```bash
uv run ruff check . --fix
uv run ruff format .
uv run ruff check .  # verify clean
```

Report what was fixed. If unfixable issues remain, explain them and how to fix manually.
