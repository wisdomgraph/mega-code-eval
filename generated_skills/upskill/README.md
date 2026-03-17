# HF Upskill

**Type:** Semi-automatic — skills generated from prompt files

**Repository:** [huggingface/upskill](https://github.com/huggingface/upskill)

HF Upskill generates skills from task prompts. It also serves as the evaluation harness used across this entire benchmark — all systems were evaluated using `upskill eval`.

## Evaluation Results

| Model | Score | Tokens |
|-------|-------|--------|
| Sonnet | 70% | 65,958 |
| Haiku | 70% | 697,124 |
| **Combined** | **70%** | **763,082** |

## Structure

Each of the 4 skill directories contains:

- `SKILL.md` — The generated skill instruction file
- `skill_meta.json` — Skill metadata with embedded test cases (Upskill's native format, combines skill definition and tests in one file)

Note: Other systems use a separate `tests.json` extracted from these `skill_meta.json` files.
