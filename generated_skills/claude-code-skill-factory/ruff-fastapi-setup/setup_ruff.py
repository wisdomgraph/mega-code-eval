"""
setup_ruff.py — Ruff FastAPI Linter skill.

Installs Ruff via uv, writes FastAPI-appropriate configuration into
pyproject.toml, runs auto-fix and format passes, and prints a summary
of all changes made.

Usage (Claude will call this automatically):
    python setup_ruff.py [--project-root PATH] [--dry-run]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:
    try:
        import tomli as tomllib  # type: ignore[no-redef]
    except ModuleNotFoundError:
        tomllib = None  # type: ignore[assignment]

try:
    import tomli_w  # optional – only needed for writing
except ModuleNotFoundError:
    tomli_w = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Ruff config block that will be merged into pyproject.toml
# ---------------------------------------------------------------------------

RUFF_CONFIG: dict = {
    "tool": {
        "ruff": {
            "line-length": 88,
            "exclude": [
                ".git",
                ".venv",
                "__pycache__",
                "alembic",
            ],
            "lint": {
                "select": [
                    "E",      # pycodestyle errors
                    "W",      # pycodestyle warnings
                    "F",      # pyflakes
                    "I",      # isort
                    "B",      # flake8-bugbear
                    "UP",     # pyupgrade
                    "ASYNC",  # flake8-async
                    "RUF",    # Ruff-native rules
                ],
                "ignore": [
                    "D100",
                    "D101",
                    "D102",
                    "D103",
                    "D104",
                ],
                "isort": {
                    "known-first-party": ["app"],
                },
            },
            "format": {
                "quote-style": "double",
                "indent-style": "space",
            },
        }
    }
}

RUFF_TOML_SNIPPET = """\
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
    "E",      # pycodestyle errors
    "W",      # pycodestyle warnings
    "F",      # pyflakes
    "I",      # isort
    "B",      # flake8-bugbear
    "UP",     # pyupgrade
    "ASYNC",  # flake8-async (blocking calls in async functions)
    "RUF",    # Ruff-native rules
]
ignore = [
    "D100",  # Missing docstring in public module
    "D101",  # Missing docstring in public class
    "D102",  # Missing docstring in public method
    "D103",  # Missing docstring in public function
    "D104",  # Missing docstring in public package
]

[tool.ruff.lint.isort]
known-first-party = ["app"]  # adjust to match your top-level package name

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def run(cmd: list[str], cwd: Path, capture: bool = False) -> subprocess.CompletedProcess:
    """Run a shell command, streaming output unless capture=True."""
    return subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=capture,
        text=True,
    )


def has_ruff_section(pyproject_path: Path) -> bool:
    """Return True if pyproject.toml already contains a [tool.ruff] table."""
    text = pyproject_path.read_text(encoding="utf-8")
    return "[tool.ruff]" in text


def append_ruff_config(pyproject_path: Path) -> None:
    """Append the Ruff TOML block to an existing pyproject.toml."""
    original = pyproject_path.read_text(encoding="utf-8")
    separator = "\n" if original.endswith("\n") else "\n\n"
    pyproject_path.write_text(original + separator + RUFF_TOML_SNIPPET, encoding="utf-8")


def install_ruff(project_root: Path, dry_run: bool) -> bool:
    """Add ruff as a dev dependency via uv. Returns True on success."""
    print("\n[1/4] Installing ruff via uv...")
    if dry_run:
        print("  (dry-run) Would run: uv add --dev 'ruff>=0.4.0'")
        return True
    result = run(["uv", "add", "--dev", "ruff>=0.4.0"], cwd=project_root)
    if result.returncode != 0:
        print("  ERROR: uv add failed. Is uv installed and is this a uv project?")
        return False
    print("  ruff added successfully.")
    return True


def configure_pyproject(project_root: Path, dry_run: bool) -> bool:
    """Write [tool.ruff] config into pyproject.toml. Returns True on success."""
    pyproject_path = project_root / "pyproject.toml"
    print("\n[2/4] Configuring pyproject.toml...")

    if not pyproject_path.exists():
        print("  ERROR: pyproject.toml not found. Run `uv init` first.")
        return False

    if has_ruff_section(pyproject_path):
        print(
            "  WARNING: [tool.ruff] already exists in pyproject.toml.\n"
            "  Skipping config write to avoid conflicts.\n"
            "  Please merge the following block manually:\n"
        )
        print(RUFF_TOML_SNIPPET)
        return True  # non-fatal, user can proceed

    if dry_run:
        print("  (dry-run) Would append Ruff config block to pyproject.toml")
        return True

    append_ruff_config(pyproject_path)
    print("  Ruff config appended to pyproject.toml.")
    return True


def run_fix(project_root: Path, dry_run: bool) -> list[str]:
    """Run ruff check --fix and return list of files that were modified."""
    print("\n[3/4] Running ruff check --fix...")
    if dry_run:
        result = run(
            ["uv", "run", "ruff", "check", "--diff", "."],
            cwd=project_root,
            capture=True,
        )
        if result.stdout.strip():
            print(result.stdout)
        else:
            print("  (dry-run) No fixable issues found.")
        return []

    result = run(
        ["uv", "run", "ruff", "check", "--fix", "--output-format", "json", "."],
        cwd=project_root,
        capture=True,
    )

    # Also print human-friendly output
    human = run(
        ["uv", "run", "ruff", "check", "."],
        cwd=project_root,
        capture=True,
    )
    if human.stdout.strip():
        print(human.stdout)
    else:
        print("  No remaining lint violations.")

    # Extract unique filenames from JSON output
    import json

    fixed_files: list[str] = []
    try:
        diagnostics = json.loads(result.stdout or "[]")
        fixed_files = sorted({d["filename"] for d in diagnostics if d.get("fix")})
    except (json.JSONDecodeError, KeyError):
        pass

    return fixed_files


def run_format(project_root: Path, dry_run: bool) -> list[str]:
    """Run ruff format and return list of reformatted files."""
    print("\n[4/4] Running ruff format...")

    check_args = ["uv", "run", "ruff", "format", "--check", "."]
    fix_args = ["uv", "run", "ruff", "format", "."]

    if dry_run:
        result = run(check_args, cwd=project_root, capture=True)
        if result.returncode != 0:
            print(result.stdout or result.stderr)
        else:
            print("  (dry-run) All files already formatted.")
        return []

    # Capture list of files that will change before formatting
    check_result = run(check_args, cwd=project_root, capture=True)
    reformatted: list[str] = []
    if check_result.returncode != 0:
        for line in (check_result.stderr or check_result.stdout).splitlines():
            if line.startswith("Would reformat"):
                reformatted.append(line.replace("Would reformat ", "").strip())

    run(fix_args, cwd=project_root)
    if reformatted:
        for f in reformatted:
            print(f"  Reformatted: {f}")
    else:
        print("  All files already properly formatted.")

    return reformatted


def print_summary(fixed_files: list[str], reformatted_files: list[str], project_root: Path) -> None:
    """Print a Markdown-style summary of all changes made."""
    print("\n" + "=" * 60)
    print("SUMMARY — Ruff FastAPI Linter")
    print("=" * 60)

    print(f"\nProject root : {project_root}")

    if fixed_files:
        print(f"\nAuto-fixed ({len(fixed_files)} file(s)):")
        for f in fixed_files:
            print(f"  - {f}")
    else:
        print("\nAuto-fix    : no changes (zero fixable violations)")

    if reformatted_files:
        print(f"\nReformatted ({len(reformatted_files)} file(s)):")
        for f in reformatted_files:
            print(f"  - {f}")
    else:
        print("Format      : no changes (all files already compliant)")

    print("\nNext steps:")
    print("  1. Review the changes with: git diff")
    print("  2. Fix any remaining violations reported above manually")
    print("  3. Commit: git add pyproject.toml && git commit -m 'chore: add ruff linting'")
    print("  4. Add to CI: uv run ruff check . && uv run ruff format --check .")
    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Set up Ruff linting for a FastAPI/uv project."
    )
    parser.add_argument(
        "--project-root",
        default=".",
        help="Path to the project root (default: current directory)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would change without modifying any files",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    dry_run: bool = args.dry_run

    if not project_root.is_dir():
        print(f"ERROR: {project_root} is not a directory.")
        return 1

    print(f"Ruff FastAPI Linter — {'DRY RUN' if dry_run else 'LIVE'}")
    print(f"Project root: {project_root}\n")

    if not install_ruff(project_root, dry_run):
        return 1

    if not configure_pyproject(project_root, dry_run):
        return 1

    fixed_files = run_fix(project_root, dry_run)
    reformatted_files = run_format(project_root, dry_run)

    print_summary(fixed_files, reformatted_files, project_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
