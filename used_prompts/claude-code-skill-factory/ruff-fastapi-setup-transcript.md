# Claude Code Session Transcript

**Session ID:** `de89e1cd-5ff1-4fc5-b0b7-b885e8ae6542`
**Date:** 2026-03-09

---

## 👤 User

# /build - Start Building Skills, Prompts, Agents, or Hooks

**Quick access to the factory-guide orchestrator for building custom Skills, Prompts, Agents, or Hooks.**

---

## Usage

```
/build
/build skill
/build prompt
/build agent
/build hook
```

---

## What This Command Does

**Without arguments** (`/build`):
- Invokes the **factory-guide** orchestrator
- Asks what you want to build (Skill, Prompt, Agent, or Hook)
- Delegates to appropriate specialist
- Guides you through complete process

**With argument** (`/build skill|prompt|agent|hook`):
- Directly delegates to the specialist:
  - `/build skill` → **skills-guide** agent
  - `/build prompt` → **prompts-guide** agent
  - `/build agent` → **agents-guide** agent
  - `/build hook` → **hooks-guide** agent

---

## Examples

### Build Anything (Guided)


```
/build
```

**Output**:
```
Welcome to the Claude Code Skills Factory! 🏭

What would you like to create today?
1. Claude Skill (multi-file capability)
2. Mega-Prompt (for any LLM)
3. Claude Agent (workflow specialist)
4. Claude Hook (workflow automation)

Enter 1, 2, 3, or 4: ___
```

---

### Build a Skill (Direct)

```
/build skill
```

**Output**:
```
Let's build your custom Claude Skill! I'll ask you 4-5 straightforward questions.

Question 1: What's your business type or domain?
Examples: FinTech, Healthcare, E-commerce, SaaS

Your answer: ___
```

→ Continues with skills-guide agent's question flow
→ Generates complete skill folder + ZIP

---

### Build a Prompt (Direct)

```
/build prompt
```

**Output**:
```
I'll help you generate a mega-prompt using the prompt-factory skill.

Quick-Start Preset (30 seconds) or Custom Prompt (2 minutes)?

Choice: ___
```

→ Continues with prompts-guide agent
→ Generates production-ready prompt

---

### Build an Agent (Direct)

```
/build agent
```

**Output**:
```
Let's build your custom Claude Code Agent!

Question 1: What should this agent do?

Examples:
- Review code for security vulnerabilities
- Build React components
- Run tests and analyze failures

Your agent's purpose: ___
```

→ Continues with agents-guide agent
→ Generates agent .md file

---

### Build a Hook (Direct)

```
/build hook
```

**Output**:
```
Let's build your custom Claude Code Hook!

Question 1: What should this hook do?

Examples:
- Auto-format code after editing
- Run tests when agent completes
- Send notifications
- Auto-stage files with git

Your hook's purpose: ___
```

→ Continues with hooks-guide agent's question flow
→ Generates hook.json + README.md with validation

---

## What Happens Next

### After Running /build

**The orchestrator or specialist will**:
1. Ask you straightforward questions (3-11 total depending on path)
2. Generate complete output (skill/prompt/agent/hook)
3. Validate format and quality
4. Create all necessary files
5. Provide installation instructions
6. Give testing guidance

**You'll get**:
- Complete, working output
- Validated format (YAML, naming, structure)
- Installation help
- Usage examples

---

## Related Commands

**After building**:
- `/validate-output skill|hook` - Check format and quality
- `/install-skill path/to/skill` - Install generated skill
- `/install-hook path/to/hook` - Install generated hook
- `/test-factory skill-name` - Test it works
- `/factory-status` - See what you've built

---

## Common Workflows

### Build → Validate → Install → Test

```
# 1. Build
/build skill

[Answer questions, skill generated]

# 2. Validate
/validate-output skill

# 3. Install
/install-skill generated-skills/my-skill

# 4. Test
/test-factory my-skill

# 5. Check status
/factory-status
```

---

## Tips

**For faster workflow**:
- Use `/build skill|prompt|agent|hook` to skip the "what to build" question
- Be specific in your initial request
- Answer questions with examples when helpful

**If unsure**:
- Just use `/build` and let factory-guide guide you
- The agents will ask clarifying questions
- You can always regenerate or customize

---

**The simplest way to start building custom Skills, Prompts, Agents, and Hooks!** 🚀

---

## 🤖 Claude

**Launched agent:** *Factory guide orchestrator*

---

## 🤖 Claude

Welcome to the Claude Code Skills Factory!

**What would you like to create today?**

1. **Claude Skill** - Multi-file capability (SKILL.md + Python + samples)
   *Examples: Financial analyzer, AWS architect, content researcher*

2. **Mega-Prompt** - Production-ready prompt for any LLM
   *Examples: Product Manager, Full-Stack Engineer, Legal Counsel*

3. **Claude Agent** - Specialized subagent for Claude Code workflows
   *Examples: Code reviewer, frontend developer, test runner*

4. **Claude Hook** - Workflow automation for Claude Code
   *Examples: Auto-format code, run tests, send notifications*

Enter **1**, **2**, **3**, or **4** (or describe what you want to build):

---

## 👤 User

1

---

## 🤖 Claude

**Launched agent:** *Build custom Claude Skill*

---

## 🤖 Claude

Let's build your custom Claude Skill!

I'll ask you 4-5 straightforward questions to generate a complete, production-ready skill.

**Question 1**: What's your business type or domain?

*Examples: FinTech, Healthcare, E-commerce, SaaS, Marketing, Education, DevOps, Data Science...*

Your answer:

---

## 👤 User

I'm a python backend developer

---

## 🤖 Claude

**Question 2**: What specific skill do you want to build?

*What should this skill help you do? Be as specific as you can.*

Examples:
- Design and scaffold FastAPI/Django REST APIs
- Generate SQLAlchemy models and migrations
- Build async task queues with Celery
- Create test suites with pytest
- Optimize database queries and performance

Your answer:

---

## 👤 User

Add Ruff linting to my FastAPI project. I'm using uv and have a pyproject.toml. Fix any issues it finds automatically.

---

## 🤖 Claude

**Question 3**: What key features should this skill include?

*Based on what you described, here's what I'm thinking — confirm or adjust:*

1. Install/configure Ruff via `uv` in `pyproject.toml`
2. Set up FastAPI-specific Ruff rules (import sorting, pydantic, async lint rules)
3. Auto-fix all fixable issues (`ruff check --fix`)
4. Format code (`ruff format`)
5. Report summary of changes made

*Anything to add, remove, or change? Or does this look good?*

Your answer:

---

## 👤 User

all of them

---

## 🤖 Claude

**Question 4**: Any specific preferences or constraints?

*For example:*
- Specific Ruff rules to enable/disable?
- Line length preference (default 88 or 120)?
- Target Python version (3.10, 3.11, 3.12, 3.13)?
- Any existing linting config to preserve?

*Or just say "defaults are fine" to keep it simple.*

Your answer:

---

## 👤 User

defaults are fine

---

## 🤖 Claude

Got it! Let me generate your skill now.

---

## 🤖 Claude

**Launched agent:** *Generate Ruff linting skill*

---

## 🤖 Claude

Your **ruff-fastapi-linter** skill is ready!

### Files Created

| File | Purpose |
|------|---------|
| [SKILL.md](generated-skills/ruff-fastapi-linter/SKILL.md) | Main skill definition with FastAPI-specific Ruff rules |
| [setup_ruff.py](generated-skills/ruff-fastapi-linter/setup_ruff.py) | Auto-setup script: install, configure, fix, format, report |
| [config.example.toml](generated-skills/ruff-fastapi-linter/config.example.toml) | Standalone Ruff config for manual use |
| [HOW_TO_USE.md](generated-skills/ruff-fastapi-linter/HOW_TO_USE.md) | Invocation examples and CI integration |

**ZIP**: [ruff-fastapi-linter.zip](generated-skills/ruff-fastapi-linter.zip) (8.8 KB)

### Install

```bash
# User-level (all projects)
cp -r generated-skills/ruff-fastapi-linter ~/.claude/skills/

# Project-level (current project only)
cp -r generated-skills/ruff-fastapi-linter .claude/skills/
```

### Use It

Just tell Claude:
> *"Set up Ruff for my FastAPI project and fix all issues"*

The skill will install Ruff via `uv`, configure FastAPI-specific rules (pydantic, async, import sorting), auto-fix issues, format code, and give you a summary of changes.

---

**Next steps**: `/validate-output skill` to verify quality, or `/install-skill generated-skills/ruff-fastapi-linter` to install it directly.

---
