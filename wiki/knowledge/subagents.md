# Subagents

**Summary**: Specialized assistants running in isolated context windows with custom system prompts and restricted tool sets — the primary mechanism for keeping main agent context clean while enabling complex parallel work across both Claude Code and Cursor platforms.
**Sources**: creating-custom-subagents.md, subagents-guide.md, research-subagent-best-practices.md, analysis-creating-custom-subagents.md, analysis-research-subagent-best-practices.md, skill-issue-harness-engineering-for-coding-agents.md, dynamic-workflows.md, agent-teams.md, plugin-full-reference.md
**Last updated**: 2026-11-29

---

Subagents are the workhorse of [[agent-workflows]]. A Claude Code subagent starts fresh: it receives its own system prompt, environment details, the delegation message, and the CLAUDE.md files the main conversation loads (except Explore, Plan, `web-fetch`, or an agent with `omitClaudeMd`) — **not** the parent conversation history (source: creating-custom-subagents.md). The earlier "only their system prompt" wording was not re-verified against the current startup-loading rules by the research revision (source: research-subagent-best-practices.md). The one exception is a fork, which inherits the whole conversation (source: creating-custom-subagents.md). The isolation is a feature: it keeps the main context clean and lets subagents focus on their specific task. For which of these claims still hold, see [[state-of-practice]].

## Cross-Platform Comparison

| Feature          | Claude Code                          | Cursor                                                         |
| ---------------- | ------------------------------------ | -------------------------------------------------------------- |
| Format           | `.md` with YAML frontmatter          | `.md` with YAML frontmatter (`.cursor/agents/<name>.md`; `.mdc` appears only for plugin-bundled `agents/`) |
| Required fields  | `name`, `description`                | None (`name` derived from filename, `description` optional)    |
| Model default    | Parent's model unless the model order says otherwise | `inherit` (from parent)                        |
| Model options    | sonnet, opus, haiku, fable, full ID, inherit | inherit or a specific ID, optionally with parameters such as `[effort=high]` |
| Tool restriction | `tools` / `disallowedTools` fields   | `readonly: true` only                                          |
| Nesting          | Up to 3 layers below the main conversation by default; configurable via `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` (v2.1.217+), `1` disables | Nested launches since Cursor 2.5, within a limit: the main agent and its direct subagents can launch, deeper cannot (source: subagents-guide.md) |
| Execution        | Background by default for custom subagents spawned from the main conversation; foreground blocks and passes prompts through | Foreground (blocking) or Background (async) |
| Locations        | session, project, user, plugin       | project, user, compatibility dirs, plugin `agents/`            |
| Max turns        | `maxTurns` field; output marked partial and resumable at the limit | Not available                                    |
| Hooks            | Frontmatter-scoped hooks supported   | Not available                                                  |
| Effort           | `effort` field (low/medium/high/xhigh/max) plus a per-invocation parameter (v2.1.292+) | Set through model parameters, e.g. `claude-opus-5[effort=high]` |

Sources: Claude Code column from creating-custom-subagents.md; Cursor column from subagents-guide.md; Cursor format/plugin-agent rows also from plugin-full-reference.md (plugin `agents/` accepts `.md`, `.mdc`, `.markdown`) and [[cursor-plugins]]. The Cursor `fast` model value and the `Bash` built-in appear in the earlier capture but not in the refreshed guide (source: subagents-guide.md).

## Common Tool Profiles

| Agent Role         | Tools                        | Model              | Notes                                            |
| ------------------ | ---------------------------- | ------------------ | ------------------------------------------------ |
| Code reviewer      | Read, Grep, Glob, Bash       | Haiku (fast/cheap) | ~97% of community agents use this read-only core (not re-checked) |
| Explorer           | Read, Grep, Glob             | Haiku (optional)   | Minimal set for fast codebase search; the built-in Explore no longer defaults to Haiku |
| Code modifier      | Read, Grep, Glob, Edit, Bash | Sonnet             | Standard work requiring writes                   |
| Architect/Reasoner | Read, Grep, Glob, Bash       | Opus               | Complex reasoning and planning                   |
| Security auditor   | Read, Grep, Glob             | Sonnet             | Read-only with stronger model for nuance         |

## Built-in Subagents

Both platforms provide built-in subagents:

- **Explore** — Fast, read-only codebase search; in Claude Code it runs on the parent conversation's model, not Haiku (source: creating-custom-subagents.md, research-subagent-best-practices.md). In Cursor it uses a faster model (source: subagents-guide.md)
- **Plan** — Research-focused read-only agent (Claude Code)
- **general-purpose** — Full tool access (Claude Code)
- **claude**, **statusline-setup**, **claude-code-guide**, **web-fetch** — Claude Code helper agents: a catch-all, `/statusline` setup, feature questions, and web reads (source: creating-custom-subagents.md)
- **Browser** — Web automation via MCP tools (Cursor); Cursor now lists only Explore and Browser as built-ins (source: subagents-guide.md)

The Claude Code documentation lists no `Bash` built-in, and the Cursor guide's earlier `Bash` built-in is gone (source: creating-custom-subagents.md, subagents-guide.md). See [[claude-code-subagents]] for the full Claude Code built-in table and [[cursor-subagents]] for Cursor built-ins.

## System Prompt Structure

Effective subagent prompts follow a five-part structure:

1. **Role** — Who the agent is and its expertise area
2. **Process** — Step-by-step procedure to follow
3. **Checklist** — Specific items to verify or produce
4. **Output Format** — Exact structure of the response (field names, grouping, format)
5. **Success Criteria** — What constitutes a complete, useful result

Keep prompts focused and under 2000 words (needs verification: no source in docs/). Longer prompts are slower to process and harder to maintain.

## Design Principles

1. **Restrict tools to minimum necessary** — Read-only agents get Read+Grep+Glob; prevents accidental modifications
2. **Choose the model per role as a cost decision** — Haiku for fast, cheap read-only agents, Sonnet for standard work, Opus for complex reasoning; this is a cost heuristic not re-benchmarked on the 5.5 models, and Anthropic now suggests starting with Opus 5.5 for most workloads (source: analysis-research-subagent-best-practices.md)
3. **Set `maxTurns`** to prevent runaway agents (15 for exploration, 20 for evaluation are community figures) — missing `maxTurns` is a common source of unexpected token consumption; at the limit Claude Code marks the output partial and Claude can resume the subagent (source: research-subagent-best-practices.md, creating-custom-subagents.md)
4. **Implement confidence-based filtering** — Report only >80% confidence issues (source: research-subagent-best-practices.md). This threshold reduces noise (source: analysis-research-subagent-best-practices.md); the "significantly" and "preserving actionable findings" wording has no source in docs/ (needs verification). The agent prompt must explicitly instruct: "Report only issues where you are at least 80% confident"
5. **Specify exact output structure** — Field names, format, grouping in the system prompt. Without this, output varies between invocations and is hard to parse programmatically
6. **Use normal guidance language** — Replace "CRITICAL: You MUST" with "Use when...". Natural phrasing performs equivalently without wasting tokens on emphasis markers
7. **Restrict spawnable agents** — Use `Agent(worker, researcher)` syntax to limit which agents a main-thread (`claude --agent`) agent can spawn; inside a subagent definition the type list is ignored, and to stop a subagent spawning, omit `Agent` from `tools` or add it to `disallowedTools` (source: creating-custom-subagents.md, research-subagent-best-practices.md)

## Effort Levels (Claude Code Only)

| Level    | Behavior                             | Availability                         |
| -------- | ------------------------------------ | ------------------------------------ |
| `low`    | Quick, shallow analysis              | available levels depend on the model |
| `medium` | Standard depth                       | available levels depend on the model |
| `high`   | Thorough analysis                    | available levels depend on the model |
| `xhigh`  | Extended-depth reasoning             | available levels depend on the model |
| `max`    | Deepest reasoning, extended thinking | available levels depend on the model |

Which `effort` levels are accepted depends on the model in use (source: creating-custom-subagents.md).

## Plugin Security (Claude Code)

Agents bundled in [[claude-code-plugins]] have restricted capabilities — the `hooks`, `mcpServers`, `permissionMode`, and `initialPrompt` frontmatter fields are ignored when the agent is loaded from a plugin context (source: creating-custom-subagents.md, analysis-research-subagent-best-practices.md). To use these fields, copy the agent file to `.claude/agents/` or `~/.claude/agents/`.

## Anti-Patterns

Ten common mistakes when building and deploying subagents:

1. **Giving all tools to read-only agents** → Risk of accidental file modifications; restrict to Read+Grep+Glob
2. **Using subagents for simple, single-purpose tasks** → Use [[claude-code-skills]] instead; subagents add context-switching overhead
3. **Generic or vague subagent descriptions** → The description determines when the orchestrator delegates; unclear descriptions mean missed or wrong invocations
4. **Over-delegation by larger models** → Opus may delegate when a simpler direct approach suffices; not every task needs a subagent; the overuse warning is now documented for Opus 5 as well as 4.6 (source: research-subagent-best-practices.md)
5. **Overly long prompts (2000+ words)** (needs verification: no source in docs/) → Slower processing, harder maintenance, diminishing returns on quality
6. **Too many subagents (50+)** → Agent confusion during selection, increased maintenance burden (source: subagents-guide.md, which warns that 50+ vaguely described subagents are ineffective); consolidate or use skill-based dispatch
7. **Duplicating slash commands as subagents** → If the task is single-purpose, a skill or command is more appropriate
8. **Missing `maxTurns`** → Runaway agents consuming tokens with no bound; always set a turn limit
9. **Not restricting tool access** → Security risk and unfocused behavior; every agent should have the minimum tools it needs
10. **Not checking into version control** → Team members can't benefit; `.claude/agents/` should be committed

## Subagents as Context Firewalls

The primary value of subagents is **context isolation**, not task delegation (source: skill-issue-harness-engineering-for-coding-agents.md, creating-custom-subagents.md). Each non-fork subagent starts with a fresh context window — no accumulated parent history, no unrelated exploration results, no poisoned trajectory from earlier errors — and only its final report returns to the parent (source: creating-custom-subagents.md). The Claude Code docs frame the same priority: use a subagent when a side task would flood the main conversation with search results, logs, or file contents you won't reference again; tool restriction, reuse, and a cheaper model are secondary benefits (source: creating-custom-subagents.md). The HumanLayer post calls this a "context firewall" that keeps intermediate noise out of the orchestrating parent thread, and its currency check says the isolation argument still matches Anthropic's docs (source: skill-issue-harness-engineering-for-coding-agents.md).

This makes subagents a primary mechanism for keeping the main context lean (see [[context-engineering]]). Routing noisy work to a subagent returns a summary in place of tens of thousands of exploration tokens (source: skill-issue-harness-engineering-for-coding-agents.md). The earlier "route to a subagent when the main context passes ~40%" rule of thumb is dated: all current Claude models default to a 1M-token window, and HumanLayer moved its own warning to a fixed 100K tokens instead of 40% of the usable context; whether native-1M models still show the weaker instruction-following that motivated that is unverified (source: skill-issue-harness-engineering-for-coding-agents.md).

The earlier research-isolation and compaction-subagent applications were sourced only to a document since removed as superseded and are dropped here; see [[rpi-workflow]] for the current research-plan-implement flow.

The mistake is treating subagents as role-based workers ("the researcher", "the planner") when their real value is as **context windows you can throw away** (source: skill-issue-harness-engineering-for-coding-agents.md). See [[harness-engineering]] for how this integrates with the full harness model.

**Nesting changes the flat picture.** The HumanLayer diagrams assume one level; Claude Code subagents now nest three layers by default and can fork the parent's history (source: skill-issue-harness-engineering-for-coding-agents.md, creating-custom-subagents.md). Older research and analysis documents that say "subagents cannot spawn other subagents" are wrong on this point (source: research-subagent-best-practices.md, analysis-creating-custom-subagents.md).

**Workflows are an orchestration layer above subagents.** Dynamic workflows are a new orchestration layer that sits *above* subagents: the workflow script spawns and coordinates many subagents (up to 16 concurrent by default, 1,000 total per run) and holds their intermediate results in script variables, while subagents remain the worker primitive (source: dynamic-workflows.md). This reinforces the context-firewall framing — the orchestration loop and intermediate results stay off the main context. See [[claude-code-workflows]].

**Compared with agent teammates.** Subagents and agent teammates differ on one axis: communication. A subagent runs in an isolated context window and reports its result back to the caller (subagents Claude named at spawn can also message each other); an agent teammate is a fully independent Claude Code session that messages other teammates directly and self-coordinates through a shared task list (source: agent-teams.md). The subagent isolation is the context firewall; teammates trade that firewall for peer-to-peer coordination. See [[claude-code-agent-teams]].

## Related pages

- [[claude-code-subagents]]
- [[cursor-subagents]]
- [[agent-workflows]]
- [[progressive-disclosure]]
- [[claude-code-plugins]]
- [[harness-engineering]]
- [[rpi-workflow]]
- [[context-engineering]]
- [[state-of-practice]]
- [[claude-code-workflows]]
- [[claude-code-agent-teams]]
