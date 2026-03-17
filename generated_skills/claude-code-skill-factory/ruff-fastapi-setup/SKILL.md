---
name: ruff-fastapi-setup
description: Installs and configures Ruff linting for FastAPI projects using uv and pyproject.toml, applies FastAPI-specific rules, auto-fixes issues, formats code, and reports a summary of changes
---

# Ruff FastAPI Linter

This skill sets up Ruff as the primary linter and formatter for a FastAPI project managed with `uv`. It configures FastAPI-appropriate rule sets in `pyproject.toml`, runs `ruff check --fix` to resolve all auto-fixable issues, runs `ruff format` to enforce consistent code style, and produces a clear summary of what changed.

## Capabilities

- **Install Ruff via uv**: Adds `ruff` as a dev dependency using `uv add --dev ruff`
- **Configure pyproject.toml**: Writes a `[tool.ruff]` section with FastAPI-relevant rules (import sorting, Pydantic patterns, async lint rules)
- **Auto-fix lint issues**: Runs `ruff check --fix` across the project and captures the diff
- **Format code**: Runs `ruff format` to enforce line length 88 and Black-compatible style
- **Report changes**: Summarises files touched, rules triggered, and any remaining issues that need manual attention

## Input Requirements

The skill needs:
- The path to the project root (defaults to the current working directory)
- A `pyproject.toml` file already present (created by `uv init` or manually)
- Python source files to lint (any `.py` files under the project root)

Optional:
- A list of directories to exclude (e.g. `migrations/`, `alembic/`)
- Specific rule codes to enable or ignore beyond the defaults

## Output Formats

- Updated `pyproject.toml` with a `[tool.ruff]` and `[tool.ruff.lint]` section
- Terminal output from `ruff check` and `ruff format` (passed through directly)
- A Markdown summary report listing:
  - Files modified by auto-fix
  - Files modified by formatter
  - Remaining violations requiring manual fixes
  - Rules that fired most frequently

## How to Use

```
Hey Claude—I just added the "ruff-fastapi-linter" skill. Can you set up Ruff linting for my FastAPI project at ./my-api/?
```

```
Hey Claude—I just added the "ruff-fastapi-linter" skill. Can you run a full lint and format pass on the current directory and show me what changed?
```

```
Hey Claude—I just added the "ruff-fastapi-linter" skill. Can you add Ruff to my pyproject.toml and auto-fix everything?
```

## Scripts

- `setup_ruff.py`: Adds `ruff` via `uv`, writes the `[tool.ruff]` config block to `pyproject.toml`, runs `ruff check --fix` and `ruff format`, and prints the summary report

## FastAPI-Specific Ruff Rules

The skill enables the following rule sets, chosen for FastAPI projects:

| Rule Set | Code Prefix | Why It Matters for FastAPI |
|----------|-------------|---------------------------|
| pyflakes | `F` | Catch unused imports and undefined names |
| pycodestyle | `E`, `W` | PEP 8 style baseline |
| isort | `I` | Keep imports sorted (critical with many FastAPI/Pydantic imports) |
| pydocstyle | `D` | Docstring conventions for route handlers |
| pyupgrade | `UP` | Modernise syntax (e.g. `Optional[X]` → `X \| None`) |
| flake8-bugbear | `B` | Catch async pitfalls and common bugs |
| flake8-async | `ASYNC` | Flag blocking calls inside async route handlers |
| flake8-pydantic | `PD` | Pydantic model best practices |
| Ruff-native | `RUF` | Ruff-specific rules for overall quality |

Rules that are noisy in typical FastAPI projects (e.g. `D100`–`D104` for missing module/class/function docstrings) are placed in `ignore` by default and can be removed as the project matures.

## Default Configuration Written to pyproject.toml

```toml
[tool.ruff]
line-length = 88
exclude = [
    ".git",
    ".venv",
    "__pycache__",
    "alembic",
]

[tool.ruff.lint]
select = [
    "E",   # pycodestyle errors
    "W",   # pycodestyle warnings
    "F",   # pyflakes
    "I",   # isort
    "B",   # flake8-bugbear
    "UP",  # pyupgrade
    "ASYNC", # flake8-async (blocking calls in async functions)
    "RUF", # Ruff-native rules
]
ignore = [
    "D100", # Missing docstring in public module
    "D101", # Missing docstring in public class
    "D102", # Missing docstring in public method
    "D103", # Missing docstring in public function
    "D104", # Missing docstring in public package
]

[tool.ruff.lint.isort]
known-first-party = ["app"]  # adjust to your package name

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

## Best Practices

1. **Run on a clean git working tree** so the diff from auto-fix is easy to review
2. **Commit the pyproject.toml change first** before running `--fix` so you have two separate reviewable commits
3. **Address remaining violations incrementally** — do not disable a rule just to silence it; understand it first
4. **Pin the Ruff version** in `pyproject.toml` (`ruff>=0.4.0`) to keep CI deterministic
5. **Integrate into pre-commit** or CI after the initial setup so violations do not re-accumulate

## Limitations

- Does not modify existing `[tool.ruff]` blocks if one is already present — it will report the conflict and suggest a manual merge
- Does not configure `pre-commit` hooks (that is a separate concern)
- `flake8-pydantic` rules (`PD`) require `ruff>=0.4.0`; older versions will silently skip them
- Some `ASYNC` rules produce false positives in tests — consider adding `per-file-ignores` for `tests/**`
- The skill does not execute the FastAPI app or run tests; it only lints and formats source files
