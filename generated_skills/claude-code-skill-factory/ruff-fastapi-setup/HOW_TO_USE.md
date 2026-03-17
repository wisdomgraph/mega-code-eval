# How to Use This Skill

Hey Claude—I just added the "ruff-fastapi-linter" skill. Can you set up Ruff linting for my FastAPI project and fix all the issues?

## Example Invocations

**Example 1 — Full setup from scratch:**
Hey Claude—I just added the "ruff-fastapi-linter" skill. My FastAPI project is in `./api/`. Can you install Ruff via uv, configure it for FastAPI in pyproject.toml, and auto-fix everything?

**Example 2 — Lint and format only (config already exists):**
Hey Claude—I just added the "ruff-fastapi-linter" skill. pyproject.toml already has a `[tool.ruff]` section. Can you just run `ruff check --fix` and `ruff format` and show me a summary of changes?

**Example 3 — Dry run before committing:**
Hey Claude—I just added the "ruff-fastapi-linter" skill. Can you do a dry-run of the full Ruff setup so I can see what would change before anything is modified?

**Example 4 — Add Ruff to CI:**
Hey Claude—I just added the "ruff-fastapi-linter" skill. Ruff is already configured. Can you show me the exact commands I need to add to my GitHub Actions workflow to run the linter in CI?

## What to Provide

- The path to your project root (or just say "current directory")
- Whether a `pyproject.toml` already exists (if not, mention that you used `uv init`)
- Any directories you want excluded (e.g. `alembic/`, `migrations/`)
- Your top-level application package name (defaults to `app`)

## What You'll Get

- `ruff` added to your uv dev dependencies
- A complete `[tool.ruff]` config block in `pyproject.toml` with FastAPI-appropriate rules
- All auto-fixable lint violations resolved
- Code formatted to Black-compatible style (line length 88, double quotes)
- A summary listing every file touched and any remaining violations that need manual attention

## CI Integration Snippet

After setup, add these two lines to your CI pipeline:

```yaml
- name: Lint
  run: uv run ruff check .

- name: Format check
  run: uv run ruff format --check .
```

## Running Manually

```bash
# Check for violations
uv run ruff check .

# Auto-fix fixable violations
uv run ruff check --fix .

# Format all files
uv run ruff format .

# Format check only (no changes, useful in CI)
uv run ruff format --check .
```
