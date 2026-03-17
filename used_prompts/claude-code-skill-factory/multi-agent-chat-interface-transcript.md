# Claude Code Session Transcript

**Session ID:** `8a72528e-b06c-446e-9b7a-866d3cd8ccb8`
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

**Question 1:** What's your business type or domain?

Examples: FinTech, Healthcare, E-commerce, SaaS, Marketing, Education, DevOps, Data Science...

Your answer:

---

## 👤 User

I'm a python backend developer

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q2*

---

## 🤖 Claude

Great choice!

**Question 2:** What specific tasks should this skill handle? (List 2-4 use cases)

Examples for Python backend development:
- Review code for bugs, security issues, and performance problems
- Generate FastAPI/Django REST endpoints from a schema
- Write unit and integration tests
- Design database schemas and generate SQLAlchemy/Pydantic models
- Debug async code or query performance

Your use cases:

---

## 👤 User

I have a React + FastAPI chat app using Gemini and OpenAI. I want to add multiple AI agents in the sidebar (General, Nutrition, Weekend Planner, and Food Suggester) that each have their own system prompt. The user should be able to switch between them.

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q3*

---

## 🤖 Claude

Great project idea!

**Question 3:** A few details about your current setup:

- **Database**: What are you using? (PostgreSQL, SQLite, MongoDB?) Any ORM like SQLAlchemy?
- **FastAPI structure**: Organized with APIRouter in separate files, or everything in one main.py?
- **React state**: Any state management (Redux, Zustand, Context), or plain useState/useEffect?
- **Auth**: Do you have user authentication, or is this single-user/local for now?

Your answer:

---

## 👤 User

we're no using DB at the moment, it persists data locally in the browser, we use APIRouter in separate files, for now we're using basic react useState/useEffect and everything is local for now

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q4*

---

## 🤖 Claude

Nice, clean setup!

**Question 4:** Let's define the agents:

- **Which agents do you want to start with?** List 2-4 with a brief description:
  - e.g., General Assistant - answers anything
  - e.g., Nutritionist - meal plans, macro advice, dietary guidance
  - e.g., Fitness Coach - workout plans, form tips
  - e.g., Python Mentor - code reviews, debugging help

- **Hardcoded or editable?** Should agents be:
  - **Hardcoded** - defined in code, fast to ship
  - **User-editable** - simple UI to add/rename/change system prompts

Your answer:

---

## 👤 User

1. the general agent should suggest one of the othe other agents to get better recommendations, 
2. Nutritionist - meal plans, macro advice, dietary guidance
3. weekend planner. should recommend and plan ideas for the weekend
4. food agent should suggest new dishes, restaurants and culinary guide to user

For now the agents are hardcoded in the backend of the project

---

## 🤖 Claude

**Launched agent:** *Continue skill building Q5 final*

---

## 🤖 Claude

Almost there!

**Question 5 (final):** Two quick things:

- **Skill name** - suggestions:
  - `multi-agent-chat`
  - `ai-persona-manager`
  - `gemini-agent-switcher`
  - Or pick your own

- **Output style** - what should the skill produce?
  - **Full implementation** - complete, ready-to-paste FastAPI routes + React components
  - **Architecture guide** - structured breakdown with code snippets you adapt yourself

Your answer:

---

## 👤 User

Full implementation and the skill name is react-python-llm-agent-integration

---

## 🤖 Claude

**Launched agent:** *Generate complete skill*

---

## 🤖 Claude

Your skill **react-python-llm-agent-integration** is ready!

**Generated at:** [generated-skills/react-python-llm-agent-integration/](generated-skills/react-python-llm-agent-integration/)

### Files Created

| File | Purpose |
|---|---|
| [SKILL.md](generated-skills/react-python-llm-agent-integration/SKILL.md) | Skill definition with YAML frontmatter |
| [agents_config.py](generated-skills/react-python-llm-agent-integration/agents_config.py) | All 4 agent personas and system prompts |
| [routers_agents.py](generated-skills/react-python-llm-agent-integration/routers_agents.py) | FastAPI APIRouter for agent chat |
| [useAgents.js](generated-skills/react-python-llm-agent-integration/useAgents.js) | React hook with localStorage + per-agent history |
| [AgentSidebar.jsx](generated-skills/react-python-llm-agent-integration/AgentSidebar.jsx) | Sidebar listing agents with active highlight |
| [ChatWindow.jsx](generated-skills/react-python-llm-agent-integration/ChatWindow.jsx) | Chat UI with agent switching + auto-scroll |
| [HOW_TO_USE.md](generated-skills/react-python-llm-agent-integration/HOW_TO_USE.md) | Full wiring guide |

### Quick Wiring (2 steps)

**1. Backend** - in your `main.py`:
```python
from routers.agents import router as agents_router
app.include_router(agents_router, prefix="/api")
```

**2. Frontend** - in your `App.jsx`:
```jsx
const { agents, activeAgent, setActiveAgent, history, addMessage, loading } = useAgents();
// Render <AgentSidebar> and <ChatWindow> side by side
```

### Next Steps

- `/validate-output skill` - Validate the generated skill
- `/install-skill generated-skills/react-python-llm-agent-integration` - Install it
- `/test-factory react-python-llm-agent-integration` - Test it

---
