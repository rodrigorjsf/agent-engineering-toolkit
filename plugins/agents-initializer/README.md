# agents-initializer

AGENTS.md and CLAUDE.md initializer and optimizer for Claude Code. It detects what your repository proves, asks about what the code does not show, and writes only that.

## Cost and Model Guidance

This plugin analyzes your codebase before generating or improving configuration files.
Execution cost scales with project size and scope — a large or complex project can be expensive to run.

**Recommended model:** Claude Opus delivers the best analysis quality for this workload.
**Viable alternative:** Claude Sonnet with High effort produces decent results at lower cost.

**Usage pattern:** run each skill once per project, or when the codebase has changed significantly.
Not on every session.

The long-term benefit is that every future agent session becomes cheaper and more accurate after
the generated files are in place. Treat the first execution as a one-time investment — not routine work.

## Why This Plugin Exists

Two studies of `AGENTS.md` files measure different things, and the plugin follows both:

| Study | What it measured | Finding |
|-------|------------------|---------|
| ETH Zurich / LogicStar, ["Evaluating AGENTS.md"](https://arxiv.org/abs/2602.11988) | Task success and cost | LLM-generated context files did not improve success (-0.5% on SWE-bench Lite, -2% on CTXbench, neither significant) and raised cost by 20-23%. Repository overviews did not reduce the steps an agent needs to find the relevant files. Instructions about non-standard tooling and conventions were followed. |
| Lulla et al., [JAWs 2026](https://arxiv.org/html/2601.20404) | Efficiency | A root `AGENTS.md` cut median wall-clock time by 28.64% and mean output tokens by 20.08% on small merged PRs. Correctness was not measured. |

Read together: a short, developer-written file of non-inferable rules can make an agent faster without making it more correct, and a long or generated file only makes it more expensive. So the initializers write what the repository proves and what you tell them, and nothing they could have read from the code.

Anthropic's [memory documentation](https://code.claude.com/docs/en/memory) sets the length target: under 200 lines per `CLAUDE.md` file. The number is a recommendation, not a limit.

## Architecture

### Subagent-Driven Analysis

Analysis runs in isolated read-only subagents:

| Subagent | Role | Used By |
|----------|------|---------|
| `codebase-analyzer` | Reports the commands and prerequisites the repository proves, each with the file that proves it, and what the code leaves open | All skills |
| `scope-detector` | Finds the directories whose tooling or constraints differ from the root | `init-agents`, `init-claude` |
| `file-evaluator` | Judges instruction files against platform facts and the repository, and returns one recommended change per finding | `improve-agents`, `improve-claude` |

Each agent file follows the Claude Code subagent specification; only `name` and `description` are required:

```yaml
---
name: codebase-analyzer
description: Reports the commands and prerequisites a repository proves, the file that proves each, and what the code leaves open. Use when initializing or improving AGENTS.md or CLAUDE.md files.
tools: Read, Grep, Glob, Bash
model: sonnet
---
```

- **Tool restriction**: agents read and search; the orchestrating skill makes every modification.
- **`model: sonnet`**: adequate reasoning for analysis at lower cost than Opus.
- **Isolated context**: each agent receives its system prompt and the task, no conversation history.

## Skills

### `init-agents`

Create `AGENTS.md` files for a project that has none.

1. **Detect.** `codebase-analyzer` and `scope-detector` run in parallel. You see each detected item with the file that proves it.
2. **Ask.** Up to five questions about what the code does not show: constraints, gotchas, conventions, setup outside the repository. Each question can be skipped.
3. **Write.** The files hold only what was detected or what you said. You confirm before anything is written.

Skipping every question gives a file with the detected items only, or no file when nothing was detected.

**Preflight check:** if `AGENTS.md` already exists, the skill redirects to `improve-agents`.

### `init-claude`

Initialize a CLAUDE.md hierarchy with `.claude/rules/` for your project.

- Generates `.claude/rules/*.md` path-scoped rules for file-pattern-specific conventions
- Uses subdirectory CLAUDE.md files so scope-specific content loads on demand

**Preflight check:** If `CLAUDE.md` already exists, redirects to `improve-claude`.

### `improve-agents`

Evaluate existing `AGENTS.md` files and apply the changes you approve.

1. `codebase-analyzer` collects the repository's facts.
2. `file-evaluator` compares the files with those facts and with what the platform does.
3. You see one card per finding: location, problem, one recommended change, the reason, and a before/after excerpt. Findings that only depart from this plugin's preferred structure are marked as observations.
4. You approve or reject each card. Only approved changes are applied, and content that passes evaluation stays untouched.

**What it flags:** paths, commands and versions that do not exist; contradictions; content the agent can infer; vague or tutorial text; rules a linter or hook already enforces; high-churn data.

### `improve-claude`

Evaluate and improve existing CLAUDE.md files and `.claude/rules/`.

- Evaluates `.claude/rules/` files for missing path-scoping
- Converts pattern-specific rules from CLAUDE.md to path-scoped `.claude/rules/`
- Reports always-loaded vs on-demand token distribution

## Installation

### Claude Code (Native Plugin System)

```bash
# Step 1: Add the marketplace (one-time setup)
/plugin marketplace add rodrigorjsf/agent-engineering-toolkit

# Step 2: Install the plugin
/plugin install agents-initializer@agent-engineering-toolkit
```

Or via the Claude Code CLI:

```bash
claude plugin install agents-initializer@agent-engineering-toolkit
```

**Scopes:**

```bash
# Default (user scope) — available in all your projects
claude plugin install agents-initializer@agent-engineering-toolkit

# Project scope — shared with your team via .claude/settings.json
claude plugin install agents-initializer@agent-engineering-toolkit --scope project

# Local scope — only for you in this project (gitignored)
claude plugin install agents-initializer@agent-engineering-toolkit --scope local
```

## Usage

```bash
# Initialize configuration from scratch
/agents-initializer:init-agents      # Generate AGENTS.md hierarchy
/agents-initializer:init-claude      # Generate CLAUDE.md + .claude/rules/ hierarchy

# Improve existing configuration
/agents-initializer:improve-agents   # Evaluate and optimize existing AGENTS.md files
/agents-initializer:improve-claude   # Evaluate and optimize existing CLAUDE.md + rules
```

If installed without a namespace (user scope default):

```bash
/init-agents
/init-claude
/improve-agents
/improve-claude
```

## Principles

| Principle | Why | What the plugin does |
|-----------|-----|----------------------|
| Write what the agent cannot infer | Repository overviews do not help agents find files | Detected commands and your answers only |
| Short, specific, verifiable lines | Longer files consume more context and reduce adherence | Every instruction is one checkable line |
| Load on demand | Always-loaded context is a recurring cost | Scoped files and docs files |
| Prose is advisory | The model may follow either of two contradicting instructions | Contradictions are findings; enforcement goes to linters and hooks |

## Repository Structure

```
plugins/agents-initializer/
├── .claude-plugin/
│   └── plugin.json
├── CLAUDE.md
├── skills/
│   ├── init-agents/SKILL.md
│   ├── init-claude/              # SKILL.md, references/, assets/templates/
│   ├── improve-agents/SKILL.md
│   └── improve-claude/           # SKILL.md, references/, assets/templates/
└── agents/
    ├── codebase-analyzer.md
    ├── scope-detector.md
    └── file-evaluator.md
```

## License

MIT
