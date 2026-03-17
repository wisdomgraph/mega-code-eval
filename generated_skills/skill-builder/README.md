# skill-builder

**Type:** Interactive — conversational

**Repository:** [metaskills/skill-builder](https://github.com/metaskills/skill-builder)

Skill Builder creates skills through a conversational workflow. For some tasks, it breaks the skill into sub-topic markdown files alongside the main SKILL.md.

## Evaluation Results

| Model | Score | Tokens |
|-------|-------|--------|
| Sonnet | 50% | 394,208 |
| Haiku | 50% | 1,629,299 |
| **Combined** | **50%** | **2,023,507** |

## Structure

All 4 skill directories share:

- `SKILL.md` — The generated skill instruction file
- `tests.json` — Standardized test cases (identical across all systems)

2 of 4 skills include additional topic files:

| Skill | Extra Files |
|-------|-------------|
| build-gemini-chat-app | `fastapi-gemini-backend.md`, `react-chat-frontend.md` |
| multi-agent-chat-interface | `backend-agents.md`, `frontend-sidebar.md` |
