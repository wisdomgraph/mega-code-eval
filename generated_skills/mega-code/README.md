# MEGA Code

**Type:** Fully autonomous — skills extracted from a real coding session

**Repository:** [wisdomgraph/mega-code](https://github.com/wisdomgraph/mega-code)

MEGA Code observes a developer's actual coding session and autonomously extracts reusable skill instructions. No manual prompting or interactive steps required.

## Evaluation Results

| Model | Score | Tokens |
|-------|-------|--------|
| Sonnet | 80% | 91,907 |
| Haiku | 75% | 77,215 |
| **Combined** | **78%** | **169,122** |

## Structure

Each of the 4 skill directories contains:

- `SKILL.md` — The generated skill instruction file
- `tests.json` — Standardized test cases (identical across all systems)
