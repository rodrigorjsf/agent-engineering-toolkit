# Cursor Subagents

**Summary**: Specialized task-delegation assistants in Cursor that run in isolated context windows — supporting foreground/background execution, model selection via `inherit` or a specific model ID (with per-model parameters), read-only mode, isolated project copies, cloud subagents, and automatic or explicit invocation without parent conversation history.
**Sources**: subagents-guide.md, agent-skills-guide.md, plugin-full-reference.md
**Last updated**: 2026-11-29

---

## Execution Modes

| Mode           | Behavior                                 | Use Case                      |
| -------------- | ---------------------------------------- | ----------------------------- |
| **Foreground** | Blocks until completion                  | Standard task delegation      |
| **Background** | Returns immediately, works independently | Long research, parallel tasks |

## Built-in Subagents

The source now lists **two** built-in subagents, Explore and Browser. The earlier **Bash** built-in is no longer listed (source: subagents-guide.md).

| Name        | Purpose                         | Why a subagent                                                  |
| ----------- | ------------------------------- | --------------------------------------------------------------- |
| **Explore** | Searches and analyzes codebases | Large intermediate output; uses a faster model for parallel searches |
| **Browser** | Controls browser via MCP tools  | Filters noisy DOM snapshots and screenshots                     |

Both were designed from analysis of conversations that hit context limits; no configuration needed (source: subagents-guide.md).

## Custom Subagent Definition

```yaml
---
name: security-auditor
description: "Audit code for security vulnerabilities in auth, payments, and sensitive data"
model: inherit
readonly: true
---
You are a security auditor. Focus on:
- Authentication and authorization flaws
- Input validation gaps
- Data exposure risks
Report only high-confidence findings.
```

### Frontmatter Fields

| Field           | Required | Default   | Description                             |
| --------------- | -------- | --------- | --------------------------------------- |
| `name`          | No       | Derived from filename | Display name and identifier; lowercase letters and hyphens |
| `description`   | No       | —         | Shown in Task tool hints; the agent reads it to decide delegation |
| `model`         | No       | `inherit` | `inherit` or a specific model ID, optionally with parameters |
| `readonly`      | No       | `false`   | No file edits, no state-changing shell commands |
| `is_background` | No       | `false`   | Background execution                    |

> **Cursor agents must not have** `tools` or `maxTurns` fields (those are Claude Code specific). Contradiction with older wiki text: the source marks `name` and `description` as not required, and the model options no longer include `fast` (source: subagents-guide.md). Still, write a specific `description`: it drives delegation.

### Model Configuration

`inherit` (default) uses the parent's model; a specific ID such as `composer-2` or `gpt-5.6-sol` pins it. Square brackets set per-model options as `id=value` pairs, for example `claude-opus-5[effort=high,context=300k]`, `composer-2.5[fast=false]`; empty brackets select the standard variant. Cursor falls back to a compatible model when a team admin blocked the model, the plan lacks it, or a legacy request-based plan needs Max Mode. The model picker (including Auto) applies to the parent only; each request bills at the list price of the model that ran, and a named third-party model bills as third-party usage even when the parent is on Auto (source: subagents-guide.md).

## File Locations

| Location                            | Scope         |
| ----------------------------------- | ------------- |
| `.cursor/agents/`                   | Project       |
| `~/.cursor/agents/`                 | User          |
| `.claude/agents/`, `.codex/agents/` (and `~/.claude/agents/`, `~/.codex/agents/`) | Compatibility |
| plugin `agents/` (auto-discovered `.md`, `.mdc`, `.markdown` files) | Plugin (see [[cursor-plugins]]; source: plugin-full-reference.md) |

Project subagents take precedence on name conflicts; `.cursor/` wins over `.claude/` or `.codex/` (source: subagents-guide.md).

## Invocation

- **Automatic**: Based on task complexity and description matching
- **Explicit**: `/name` syntax or natural language mention
- **Parallel**: Multiple Task tool calls in one message
- **Resumption**: Pass agent ID to continue previous conversations; background subagents write state to `~/.cursor/subagents/`
- **Delegation hint**: phrases like "use proactively" or "always use for" in `description` encourage automatic delegation

## Nested Launch Support

Since Cursor 2.5 subagents can launch child subagents, **within a nesting limit**: the main agent and its direct subagents can launch subagents, but a subagent launched by another subagent cannot launch further ones. Nested launches also need Task tool access in the current mode, and hooks or tool policies can block spawning (source: subagents-guide.md).

## Isolated Copies and Cloud Subagents

- **Isolated project copies**: subagents share the parent's checkout by default and can overwrite each other. Ask for isolation and each gets its own branch in an isolated Git worktree, or its own cloud VM and repo clone; changes stay on its branch until the parent merges (source: subagents-guide.md). See [[cursor-tools]].
- **Cloud subagents** run from the Agents Window on their own VM and branch: `/in-cloud` runs the next task as one, `/autopilot` hands a PR to a cloud agent. Their MCP servers come from the team configuration at cursor.com/agents, not the local session; local subagents inherit all parent tools including MCP tools (source: subagents-guide.md).

## Subagents vs Skills

Use subagents for context isolation, parallel workstreams, multi-step specialist work and independent verification; use skills for single-purpose, one-shot actions needing no separate context. Subagents cost roughly N times the tokens of one agent when N run in parallel and can be slower on simple tasks (source: subagents-guide.md). Avoid dozens of generic subagents; start with 2-3 focused ones (source: subagents-guide.md).

## Common Patterns

- **Verifier**: Validates completed work, runs tests (a cheaper pinned model, the old `fast` model value is gone)
- **Debugger**: Root cause analysis, stack trace capture
- **Search agent**: Codebase search on a cheaper model, run in parallel
- **Orchestrator**: Planner → Implementer → Verifier with structured handoffs

## Related pages

- [[subagents]]
- [[claude-code-subagents]]
- [[cursor-skills]]
- [[cursor-tools]]
- [[state-of-practice]]
- [[agent-workflows]]
