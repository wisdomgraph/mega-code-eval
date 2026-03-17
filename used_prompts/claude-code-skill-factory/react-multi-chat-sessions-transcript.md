# Claude Code Session Transcript

**Session ID:** `d65debe4-f150-4c4a-b64f-f622086e61d7`
**Date:** 2026-03-09

---

## 👤 User

<command-args>skill</command-args>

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


ARGUMENTS: skill

---

## 🤖 Claude

The user wants to build a skill. Let me delegate directly to the skills-guide agent.

---

## 🤖 Claude

**Launched agent:** *Build custom Claude skill*

---

## 🤖 Claude

Let's build your custom Claude Skill! I'll ask you 4-5 straightforward questions to gather what I need.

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

I'm a python backend developer

---

## 🤖 Claude

**Launched agent:** *Continue skill building flow*

---

## 🤖 Claude

**Question 2**: What specific tasks should this skill handle? (List 2-4 use cases)

Examples:
- Review code for performance issues
- Generate FastAPI or Django boilerplate
- Write unit tests for existing functions
- Design database schemas

Your use cases:

---

## 👤 User

I have a React chat app and I want users to be able to have multiple chat sessions and switch between them. The history should persist after a page refresh. No database needed.

---

## 🤖 Claude

**Launched agent:** *Continue skill building flow*

---

## 🤖 Claude

**Question 3**: Does this skill need Python code for calculations/processing, or just prompts/instructions?

Options:
- **Python code** - If you need calculations, data processing, file generation, API calls
- **Prompts only** - If skill is template-based, instructional, or uses Claude's reasoning

Since this is a React frontend skill focused on component architecture and localStorage patterns, prompts/instructions would likely handle it well. But you know best.

Your choice (Python or Prompts):

---

## 👤 User

both

---

## 🤖 Claude

**Launched agent:** *Continue skill building flow*

---

## 🤖 Claude

**Question 4**: How many separate skills should I generate?

Recommendation:
- **1 skill** - If all use cases are related (e.g., all about the same feature area)
- **2-3 skills** - If use cases are distinct (e.g., session management + persistence + UI components)

Since both use cases (multiple chat sessions + localStorage persistence) are closely related parts of the same React chat feature, **1 skill** would likely cover it cleanly. But if you want them separated, that works too.

Your answer (1-5):

---

## 👤 User

one skill

---

## 🤖 Claude

**Launched agent:** *Continue skill building flow*

---

## 🤖 Claude

Your skill is ready! Here's what was generated:

### Generated Files

| File | Purpose |
|------|---------|
| [SKILL.md](generated-skills/react-chat-sessions/SKILL.md) | Skill instructions and prompts |
| [scaffold_chat_sessions.py](generated-skills/react-chat-sessions/scaffold_chat_sessions.py) | Python scaffolder for boilerplate |
| [sample_input.json](generated-skills/react-chat-sessions/sample_input.json) | Example input |
| [expected_output.json](generated-skills/react-chat-sessions/expected_output.json) | Expected output |
| [HOW_TO_USE.md](generated-skills/react-chat-sessions/HOW_TO_USE.md) | Usage guide |
| [react-chat-sessions.zip](generated-skills/react-chat-sessions.zip) | Packaged ZIP |

### What the Python scaffolder generates

```bash
python3 scaffold_chat_sessions.py --output-dir ./my-react-app --state-manager useReducer
```

- `src/utils/chatStorage.js` — localStorage helpers with quota error handling
- `src/reducers/sessionsReducer.js` — pure reducer for create, delete, rename, switch, add-message
- `src/hooks/useChatSessions.js` — custom hook with debounced writes to localStorage

### Install it

```bash
cp -r generated-skills/react-chat-sessions ~/.claude/skills/
```

### Next steps

You can use these commands to validate, install, or test:
- `/validate-output skill` — check format and quality
- `/install-skill generated-skills/react-chat-sessions` — install it
- `/test-factory react-chat-sessions` — test it works

---
