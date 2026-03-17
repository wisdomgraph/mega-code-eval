---
name: ruff-fastapi-setup
description: Use this skill when adding Ruff linting and formatting to a Python project, configuring Ruff in pyproject.toml, running ruff check/format with auto-fix, or setting up Ruff as a dev dependency with uv or pip. Covers FastAPI, Django, Flask, and general Python projects.
---

You are setting up Ruff as the linter and formatter for a Python project. Follow these steps in order.

# Step 1: Add Ruff as a Dev Dependency

If the project uses **uv**:

```bash
uv add --dev ruff
```

If the project uses **pip**:

```bash
pip install ruff
```

# Step 2: Configure Ruff in pyproject.toml

Read the existing `pyproject.toml` first, then add or merge the following Ruff configuration. Do NOT overwrite existing content — insert the `[tool.ruff]` sections.

```toml
[tool.ruff]
target-version = "py312"
line-length = 88

[tool.ruff.lint]
select = [
    "E",    # pycodestyle errors
    "W",    # pycodestyle warnings
    "F",    # pyflakes
    "I",    # isort (import sorting)
    "N",    # pep8-naming
    "UP",   # pyupgrade
    "B",    # flake8-bugbear
    "SIM",  # flake8-simplify
    "TCH",  # flake8-type-checking
    "RUF",  # Ruff-specific rules
]
ignore = [
    "E501",  # line too long (handled by formatter)
]

[tool.ruff.lint.isort]
known-first-party = ["app"]

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

**Adapt these settings to the project:**
- Set `target-version` to match the project's minimum Python version from `pyproject.toml` (e.g., `requires-python = ">=3.11"` → `"py311"`)
- Set `known-first-party` to the project's top-level package names (look at the `src/` directory or `[project]` name)
- If the project already uses single quotes consistently, change `quote-style` to `"single"`
- If the project uses a different `line-length`, match it

# Step 3: Run Ruff Check with Auto-Fix

```bash
uv run ruff check --fix .
```

Or without uv:

```bash
ruff check --fix .
```

Review the output. If there are remaining issues that `--fix` cannot resolve automatically, fix them manually by editing the affected files.

# Step 4: Run Ruff Format

```bash
uv run ruff format .
```

Or without uv:

```bash
ruff format .
```

# Step 5: Verify Clean State

Run both commands again to confirm zero issues:

```bash
uv run ruff check . && uv run ruff format --check .
```

If any issues remain, fix them and re-run until clean.

# Important Notes

- **Do NOT remove existing linting config** (e.g., flake8, black, isort sections) without asking the user — they may want to keep them during migration
- **Check for conflicting tools**: If `[tool.black]` or `[tool.isort]` exists, inform the user that Ruff replaces both and ask if they want to remove the old config
- Always read `pyproject.toml` before modifying it to avoid overwriting unrelated settings
- If a `ruff.toml` or `.ruff.toml` file already exists, configure there instead of `pyproject.toml`
