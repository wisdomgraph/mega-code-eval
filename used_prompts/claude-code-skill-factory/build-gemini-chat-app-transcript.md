# Claude Code Session Transcript

**Session ID:** `302f0714-6095-4bd0-b014-c654122da737`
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

Welcome to the Claude Code Skills Factory!

What would you like to create today?

1. **Skill** - Multi-file capability (SKILL.md + Python files)
2. **Prompt** - Mega-prompt for any LLM (69 presets available)
3. **Agent** - Workflow specialist (single .md file)
4. **Hook** - Event-driven automation (hook.json + script)

Which would you like to build? Enter **1**, **2**, **3**, or **4** (or just type what you want to create).

---

## 👤 User

1

---

## 🤖 Claude

**Launched agent:** *Build custom Claude Skill*

---

## 🤖 Claude

Let's build your custom Claude Skill! I'll ask you 4-5 straightforward questions.

**Question 1**: What's your business type or domain?

Examples:
- FinTech / Banking
- Healthcare / Life Sciences
- E-commerce / Retail
- SaaS / Software
- Marketing / Content
- Education / EdTech

Your answer:

---

## 👤 User

python backend developer

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q2*

---

## 🤖 Claude

**Question 2**: What specific tasks should this skill handle? (List 2-4 use cases)

Examples:
- Review code for bugs and suggest fixes
- Generate FastAPI or Django boilerplate
- Optimize database queries
- Write unit tests for existing functions
- Design REST API endpoints and data models

Your use cases:

---

## 👤 User

Build me a chat app with a FastAPI backend and a React frontend that uses the Gemini and OpenAI API. I have a Gemini API key and uv installed.

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q3*

---

## 🤖 Claude

**Question 3**: Does this skill need Python code for calculations/processing, or just prompts/instructions?

Options:
- **Python code** - Calculations, data processing, file generation, API calls
- **Prompts only** - Template-based, instructional, uses Claude's reasoning

Your choice (Python or Prompts):

---

## 👤 User

it should mention the good practice to organize the project and some code to efectively generate the chat app

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q4*

---

## 🤖 Claude

**Question 4**: How many separate skills should I generate?

Recommendation:
- **1 skill** - If all use cases are related (e.g., all for the same chat app stack)
- **2-3 skills** - If use cases are distinct (e.g., backend setup + frontend setup + deployment)

Your answer (1-5):

---

## 👤 User

one skill

---

## 🤖 Claude

**Launched agent:** *Generate the complete skill*

---

## 🤖 Claude

Your skill has been generated successfully! Here's what was created:

### Generated Files (7 files)

```
generated-skills/gemini-chat-app-builder/
├── SKILL.md                  — Skill definition with YAML frontmatter
├── scaffold_project.py       — Generates the full monorepo on disk
├── generate_backend.py       — FastAPI backend files
├── generate_frontend.py      — React frontend files
├── sample_input.json         — Example input config
├── expected_output.json      — API shape and project structure
└── HOW_TO_USE.md             — Invocation examples
```

Plus: `generated-skills/gemini-chat-app-builder.zip` (20K)

---

### Install It

```bash
# Project-level
cp -r generated-skills/gemini-chat-app-builder .claude/skills/

# Or user-level (all projects)
cp -r generated-skills/gemini-chat-app-builder ~/.claude/skills/
```

### Test It

Ask Claude:
> Scaffold a chat app called "my-chat-app" with FastAPI, React, and Gemini API using uv.

Or run directly:
```bash
python generated-skills/gemini-chat-app-builder/scaffold_project.py --name my-chat-app --output-dir ~/projects
```

---

### Next Steps

- `/validate-output skill` — Check format and quality
- `/install-skill generated-skills/gemini-chat-app-builder` — Install it
- `/test-factory gemini-chat-app-builder` — Test it works

---
