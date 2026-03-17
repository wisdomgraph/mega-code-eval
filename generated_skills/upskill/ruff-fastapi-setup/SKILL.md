---
name: ruff-fastapi-setup
description: Add and configure Ruff linting for FastAPI projects using uv and pyproject.toml
---

# Adding Ruff to FastAPI Projects

## Overview

Ruff is an extremely fast Python linter and formatter that replaces flake8, isort, and black. This guide shows how to integrate Ruff into a FastAPI project managed with uv, configure it, and automatically fix common issues.

## Step 1: Install Ruff

Add Ruff as a development dependency:

```bash
uv add --dev ruff
```

Verify installation:

```bash
uv run ruff --version
```

## Step 2: Add Configuration

Add this to your `pyproject.toml`:

```toml
[tool.ruff]
line-length = 88
target-version = "py311"  # Adjust to your Python version

[tool.ruff.lint]
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings  
    "F",   # pyflakes
    "I",   # isort (import sorting)
    "UP",  # pyupgrade
    "B",   # flake8-bugbear
]
ignore = ["E501"]  # Line length handled by formatter

[tool.ruff.lint.isort]
known-first-party = ["app"]  # Replace with your package name

[tool.ruff.lint.per-file-ignores]
"__init__.py" = ["F401"]  # Unused imports OK in __init__

[tool.ruff.format]
quote-style = "double"
```

## Step 3: Run Initial Check

Check what issues exist:

```bash
uv run ruff check .
```

## Step 4: Auto-Fix Issues

Fix all auto-fixable issues:

```bash
uv run ruff check --fix .
```

Format all code:

```bash
uv run ruff format .
```

## Step 5: Handle Remaining Issues

Review any remaining errors that couldn't be auto-fixed:

```bash
uv run ruff check .
```

Common manual fixes:
- Unused imports: Remove them or add to `__init__.py`
- Undefined names: Check for typos or missing imports
- Redefined names: Rename variables to avoid conflicts

## Complete Workflow

```bash
# One-liner to fix and format everything
uv run ruff check --fix . && uv run ruff format .

# Verify no issues remain
uv run ruff check .
```

## VS Code Integration

Add to `.vscode/settings.json`:

```json
{
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.fixAll": true,
      "source.organizeImports": true
    }
  }
}
```

Install the Ruff VS Code extension for automatic formatting.

## Troubleshooting

**Too many errors?** Fix incrementally:
```bash
uv run ruff check --fix src/  # Fix one directory
```

**Need to ignore specific lines?**
```python
# noqa: F401  # Add comment to ignore specific rule
```

**Conflicts with existing tools?** Remove black/isort from dependencies—Ruff replaces them.

## Best Practices

1. Run `ruff check --fix && ruff format` before every commit.
2. Address errors promptly—don't accumulate technical debt.
3. Use CI to enforce linting (fail builds on errors).
4. Customize rules gradually based on your team's needs.