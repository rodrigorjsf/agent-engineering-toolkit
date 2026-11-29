# Documentation Index

The raw source layer for this toolkit: vendor documentation mirrors, saved articles and papers, our own research syntheses, and the project's ADRs and compliance protocol. The curated agent-facing surface is `wiki/knowledge/`; read this tree when the wiki lacks coverage.

> **Last refresh: 2026-11-29.** The corpus was synced with the 2026-10-11 currency audit of `ai-study-library/ai/docs/`. Each mirror's date is in its `Source:` line. The `code.claude.com` pages were re-fetched on 2026-11-29 and the Cursor pages on 2026-11-11. The `platform.claude.com`, agentskills.io and MCP pages are from 2026-10-11. `html-structure/` was not re-checked against its source. Start with [analysis/state-of-practice-2026-11.md](analysis/state-of-practice-2026-11.md) to see what still holds.

## How to tell what you are reading

Each audited file says what it is in a block directly under its title ([ADR-0018](adr/0018-docs-snapshots-carry-currency-blocks.md)):

| Block | Kind of file | What was done |
|---|---|---|
| `> Source: <url> — mirrored <date>` | **Vendor mirror** | The body is the upstream page, verbatim. |
| `> **Revision <date>:**` | **Our synthesis** | Corrected inline as `~~old~~ → new [source]`. |
| `> **Currency check (<date>):** <verdict>` | **Third-party snapshot**, or an **analysis** of one | The body is untouched. The verdict is `Current`, `Partially outdated`, `Superseded`, `Obsolete` or `could not verify`, followed by what changed. |

A snapshot whose verdict reaches `Superseded` or `Obsolete` is deleted; git history keeps it. Read the block of a `Partially outdated` file before relying on it.

## Start here

| If you want to… | Read |
|---|---|
| Know which advice still holds for context files and agent artifacts | [analysis/state-of-practice-2026-11.md](analysis/state-of-practice-2026-11.md), then the October audit [analysis/state-of-practice-2026-10.md](analysis/state-of-practice-2026-10.md) |
| Write or trim a `CLAUDE.md` / `AGENTS.md` | `claude-code/memory/how-claude-remembers-a-project.md`, `general-llm/a-guide-to-agents.md`, `general-llm/Evaluating-AGENTS-paper.md` |
| Author a skill | `shared/skill-authoring-best-practices.md`, `shared/skills-standard/`, then `claude-code/skills/` or `cursor/skills/` |
| Author a subagent, hook or plugin | `claude-code/subagents/`, `claude-code/hooks/`, `claude-code/plugins/`; for Cursor, `cursor/README.md` |
| Know why a project convention exists | `adr/` |

## Directory structure

| Directory | Kind | Contents |
|---|---|---|
| `claude-code/` | Vendor mirror | Memory, skills, subagents, hooks, plugins (create + manifest reference), MCP, agent teams, dynamic workflows, goals, commands, tools, env vars, worktrees, monorepos, prompting |
| `claude/` | Vendor mirror | Anthropic's long-running-harness article |
| `cursor/` | Vendor mirror | Rules, hooks, MCP, plugins, skills, subagents, tools, CLI, SDK, Bugbot, pricing. See [`cursor/README.md`](cursor/README.md) |
| `shared/` | Vendor mirror | Agent Skills open standard (agentskills.io), skill authoring best practices |
| `structured-outputs/` | Vendor mirror | Structured outputs, strict tool use, defining tools, consistency |
| `tool-calling/` | Mirror + snapshots | Programmatic tool calling, tool search |
| `mcp/` | Mirror + snapshots | MCP specification (revision 2026-07-28), SDK and server READMEs, MCP vs A2A |
| `agent-protocols/` | Snapshots | A2A, agent communication protocols |
| `general-llm/` | Our syntheses | AGENTS.md guide, context engineering research, prompt engineering guide, the ETH AGENTS.md paper (v3) |
| `context-engineering/` | Snapshots | Context rot, progressive disclosure, 1M-token windows |
| `harness-engineering/` | Snapshots | Harness engineering articles |
| `agentic-engineering/` | Snapshots | Research-Plan-Implement, agent harness construction, the Claude cookbook |
| `spec-driven-development/` | Snapshots | Spec-driven development and its critique |
| `long-context-research/` | Snapshots | The lost-in-the-middle papers |
| `html-structure/` | Snapshot | HTML as an agent output format |
| `analysis/` | Analysis | The two state-of-practice summaries, plus one deep-extraction file per source document |
| `adr/` | Project | Architecture decision records |
| `compliance/` | Project | Artifact audit manifest, normative source matrix, validator protocol, dated audit reports |
| `agents/` | Project | Agent-skill configuration (issue tracker, triage labels, domain) and language references |
| `plans/` | Project | Dated design documents |

## Claude Code (`claude-code/`)

| File | Description |
|---|---|
| `memory/how-claude-remembers-a-project.md` | `CLAUDE.md` load order, imports, `.claude/rules/`, `CLAUDE.local.md`, native `AGENTS.md`, auto memory |
| `skills/extend-claude-with-skills.md` | Creating skills: `SKILL.md`, frontmatter, invocation, listing budget |
| `skills/research-claude-code-skills-format.md` | Our research comparing skill and plugin formats across tools (partially outdated) |
| `subagents/creating-custom-subagents.md` | Subagent definitions: frontmatter, tools, model, effort, nesting |
| `subagents/claude-orchestrate-of-claude-code-sessions.md` | Agent teams (same upstream page as `agent-teams/agent-teams.md`) |
| `hooks/automate-workflow-with-hooks.md` | Guide to setting up hooks |
| `hooks/claude-hook-reference-doc.md` | Reference: lifecycle events, handler types, JSON schemas |
| `plugins/claude-create-plugin-doc.md` | Creating plugins (mirrors the successor page `plugins/create`) |
| `plugins/plugin-ref.md` | Plugin manifest reference (`plugin.json` fields, paths, `userConfig`) |
| `plugins/plugin-components.md` | Adding skills, agents, hooks, MCP/LSP servers, monitors and themes to a plugin |
| `plugins/plugin-cli-reference.md` | `claude plugin` commands and install scopes |
| `plugins/plugin-marketplace-reference.md` | `marketplace.json` schema |
| `mcp/claude-code-with-mcp.md` | Connecting MCP servers |
| `dynamic-workflows/dynamic-workflows.md` | Orchestrating subagents at scale with workflow scripts |
| `goals.md` | `/goal` completion conditions |
| `commands/claude-code-commands.md` | Built-in commands and bundled skills |
| `tools-ref.md` | Tools Claude Code can use, with permission requirements |
| `env-var-ref.md` | Environment variables |
| `worktrees/parallel-sessions-worktrees.md` | Parallel sessions in git worktrees |
| `monorepos-and-large-repos.md` | Monorepos: nested `CLAUDE.md`, sparse worktrees, per-package skills |
| `claude-prompting-best-practices.md` | Anthropic's consolidated prompting guide for the current models |

## General LLM (`general-llm/`)

| File | Description |
|---|---|
| `a-guide-to-agents.md` | Guide to the AGENTS.md convention |
| `Evaluating-AGENTS-paper.md` / `.pdf` | ETH Zurich study of repository context files, v3 (2026-09-29) |
| `research-context-engineering-comprehensive.md` | **Hub file**: executive summary, recommendations, citations; links to the scoped files below |
| `research-context-rot-and-management.md` | Context rot, attention budget, lost-in-the-middle, compression |
| `research-whitespace-and-formatting.md` | Whitespace tokenization and formatting effects |
| `research-multilingual-performance.md` | English vs other languages: token cost and benchmarks |
| `research-agent-workflows-and-patterns.md` | Multi-agent orchestration, tool use, memory, progressive disclosure |
| `prompt-engineering-guide.md` | Prompt engineering techniques with benchmarks |
| `persuasion-principles.md` | Persuasion principles applied to LLM compliance |
| `subagents/research-subagent-best-practices.md` | Cross-tool subagent design patterns |

## Shared standards (`shared/`)

| File | Description |
|---|---|
| `skill-authoring-best-practices.md` | Anthropic's skill authoring guide |
| `skills-standard/README.md` | Index of the Agent Skills open standard pages |
| `skills-standard/agentskills-specification.md` | File format, frontmatter, layout |
| `skills-standard/agentskills-best-practices.md` | Naming, description and authoring guidelines |
| `skills-standard/agentskills-optimizing-descriptions.md` | Writing descriptions that trigger reliably |
| `skills-standard/agentskills-evaluating-skills.md` | Measuring skill output quality |
| `skills-standard/agentskills-using-scripts.md` | Bundling and running scripts |
| `skills-standard/agentskills-what-are-skills.md` | Core concepts |

## Reading order by task

- **Context files:** `analysis/state-of-practice-2026-11.md` → `claude-code/memory/` → `general-llm/Evaluating-AGENTS-paper.md`.
- **Cursor setup:** `cursor/README.md` → `cursor/rules/` → `cursor/hooks/`.
- **Skills, any tool:** `shared/skill-authoring-best-practices.md` → `shared/skills-standard/` → `claude-code/skills/` or `cursor/skills/`.
- **Context optimization:** `general-llm/research-context-engineering-comprehensive.md`, then its scoped files. Read each one's `Revision` block first.
- **Prompting:** `claude-code/claude-prompting-best-practices.md`.
