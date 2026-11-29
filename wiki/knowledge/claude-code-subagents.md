# Claude Code Subagents

**Summary**: Task-specific assistants defined as Markdown files with YAML frontmatter that run in isolated context windows within Claude Code sessions — supporting tool restriction, model selection, permission modes, persistent memory, and worktree isolation.
**Sources**: creating-custom-subagents.md, claude-orchestrate-of-claude-code-sessions.md, analysis-creating-custom-subagents.md, research-subagent-best-practices.md, agent-teams.md, dynamic-workflows.md, parallel-sessions-worktrees.md
**Last updated**: 2026-11-29

---

## Definition Format

```yaml
---
name: code-reviewer
description: Reviews code for bugs, security issues, and style
tools: Read, Grep, Glob
model: haiku
maxTurns: 15
---
You are a senior code reviewer. Focus on correctness, security, and maintainability.
Report only issues with >80% confidence.
```

## Frontmatter Fields

Only `name` and `description` are required (source: creating-custom-subagents.md).

| Field             | Required | Default | Description                                                            |
| ----------------- | -------- | ------- | ---------------------------------------------------------------------- |
| `name`            | Yes      | —       | Identifier, at most 256 characters; cannot contain `:` (reserved for plugin-scoped names) |
| `description`     | Yes      | —       | When to invoke                                                         |
| `tools`           | No       | All     | Allowlist, comma-separated string or YAML list                         |
| `disallowedTools` | No       | None    | Denylist                                                               |
| `model`           | No       | model order | `sonnet`, `opus`, `haiku`, `fable`, a full ID (e.g. `claude-opus-5-5`), or `inherit` |
| `maxTurns`        | No       | —       | Max agentic turns; at the limit output is marked partial and Claude can resume the subagent (marking needs v2.1.246+) |
| `permissionMode`  | No       | inherits | default (alias `manual`), acceptEdits, auto, dontAsk, bypassPermissions, plan; ignored for plugin subagents |
| `memory`          | No       | —       | user, project, local (cross-session learning)                         |
| `isolation`       | No       | —       | `worktree` for git worktree isolation; the copy branches from the default branch, not the parent's `HEAD` |
| `background`      | No       | false   | `true` keeps the subagent in the background even when Claude asks to wait; custom subagents spawned from the main conversation already start in the background by default |
| `autoCompactWindow` | No     | —       | Token count of `100000` or more at which this subagent auto-compacts (v2.1.296+); write `200000`, not `200k` |
| `omitClaudeMd`    | No       | false   | `true` starts the subagent without user, project, and local CLAUDE.md (v2.1.271+) |
| `experimental`    | No       | —       | Map; `cacheTtl: 5m` or `1h` picks the prompt-cache lifetime (v2.1.248+) |
| `effort`          | No       | —       | low, medium, high, xhigh, max — available levels depend on the model   |
| `skills`          | No       | —       | Skills to preload — full skill content injected into context at startup |
| `mcpServers`      | No       | —       | Scoped MCP server access; ignored for plugin subagents                 |
| `hooks`           | No       | —       | Subagent-specific hooks; ignored for plugin subagents                  |
| `color`           | No       | —       | Display color in task list/transcript: red, blue, green, yellow, purple, orange, pink, cyan |
| `initialPrompt`   | No       | —       | Auto-submitted as first user turn when the agent runs as the main session agent (via `--agent` or the `agent` setting); ignored for plugin subagents |

All field descriptions above are sourced from `creating-custom-subagents.md`. Keep descriptions short: when the combined descriptions of custom (non-built-in) subagents exceed 15,000 tokens, Claude Code shows a startup warning with the total token count, and still loads every subagent (source: creating-custom-subagents.md). Field names are camelCase and must match exactly: Claude Code ignores an unrecognized field without error; on v2.1.296+ `claude --debug` names up to five unrecognized top-level fields (search the log for `does not recognize or apply`) (source: creating-custom-subagents.md). The earlier "default `inherit`" reading of `model` is superseded by the model order below (source: creating-custom-subagents.md). Claude Code skips an agent file with no `name`, a `name` starting with `-`, containing `:` or over 256 characters, a `name` without `description`, or unparseable YAML; `claude plugin validate <dir>` finds unparseable frontmatter (source: creating-custom-subagents.md). Claude Code watches `~/.claude/agents/` and `.claude/agents/` and picks up edits within seconds, but not `.claude/agents/` under `--add-dir` directories (source: creating-custom-subagents.md). The `auto` permission mode runs a background classifier that reviews commands and protected-directory writes (source: creating-custom-subagents.md). The `skills` field controls preloading only — without it, a subagent can still discover and invoke project, user, and plugin skills through the Skill tool (source: creating-custom-subagents.md).

## Locations (Priority Order)

When multiple subagents share the same name, the higher-priority location wins (source: creating-custom-subagents.md).

| Priority      | Location                     | Scope                   |
| ------------- | ---------------------------- | ----------------------- |
| 1 (highest)   | Managed settings             | Organization-wide       |
| 2             | `--agents` CLI flag          | Current session         |
| 3             | `.claude/agents/`            | Current project         |
| 4             | `~/.claude/agents/`          | All your projects       |
| 5 (lowest)    | Plugin's `agents/` directory | Where plugin is enabled |

Project subagents are discovered by walking up from the working directory, and the definition closest to the working directory wins when nested directories define the same name (source: creating-custom-subagents.md). Managed subagents are deployed by organization administrators via the managed settings directory and take precedence over project and user subagents with the same name (source: creating-custom-subagents.md).

## Built-in Subagents

Claude Code includes built-in subagents it uses automatically when appropriate; each inherits the parent conversation's permissions with additional tool restrictions (source: creating-custom-subagents.md).

| Name              | Model   | Tools            | Purpose                                                   |
| ----------------- | ------- | ---------------- | --------------------------------------------------------- |
| Explore           | Parent conversation's model (on Fable: Opus or Fable by connection route) | Read-only (Write and Edit denied) | File discovery and code search; invocation level: quick/medium/very thorough |
| Plan              | inherit | Read-only        | Codebase research during plan mode                        |
| general-purpose   | inherit | All              | Complex, multi-step tasks: exploration + action           |
| claude            | model order | All          | Catch-all when no specialized agent fits; default agent for a dispatched background session |
| statusline-setup  | Sonnet  | —                | Configures the status line when you run `/statusline`     |
| claude-code-guide | Haiku   | —                | Answers questions about Claude Code features              |
| web-fetch         | Haiku, or the conversation's model when it can't use Haiku | — | Reads web pages in sessions that use this subagent |

The earlier "Explore runs on Haiku" is no longer true; to run exploration on a cheaper model, define a user or project subagent named `Explore` with `model: haiku` (source: creating-custom-subagents.md, analysis-creating-custom-subagents.md).

Explore and Plan skip CLAUDE.md files and the parent session's git status to keep research fast; every other built-in and custom subagent loads both (source: creating-custom-subagents.md). Built-in subagents are always registered in interactive sessions. To block a specific built-in type, add `Agent(<name>)` to `permissions.deny`; to remove only Explore and Plan, set `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1` (v2.1.198+). In non-interactive mode and the Agent SDK, set `CLAUDE_AGENT_SDK_DISABLE_BUILTIN_AGENTS=1` to remove all built-in types and supply only your own (source: creating-custom-subagents.md). An Agent call that omits `subagent_type` fails when the session has no `general-purpose` subagent to fall back on (source: creating-custom-subagents.md).

## /agents Command UI

On Claude Code v2.1.197 and earlier, `/agents` opens a tabbed wizard: a **Running** tab for live subagents and a **Library** tab to view, create, edit, and delete subagents. On later versions `/agents` prints a reminder to ask Claude or edit `.claude/agents/` and `~/.claude/agents/` directly; `/tasks` shows running subagents, with their model and effort (v2.1.242+) (source: creating-custom-subagents.md). This replaces the earlier description of the tabbed interface as current behavior (source: creating-custom-subagents.md).

## Effort Levels

The `effort` frontmatter field controls how hard the model works. It overrides the session effort level, but not the `CLAUDE_CODE_EFFORT_LEVEL` environment variable (source: creating-custom-subagents.md). When Claude runs a non-fork subagent it can also pass a per-invocation `effort` parameter (v2.1.292+) that overrides the field and persists on resume (source: creating-custom-subagents.md). With neither, a subagent runs at the first of: `CLAUDE_CODE_EFFORT_LEVEL`; the effort of the subagent that spawned it or a skill's per-turn effort; `CLAUDE_CODE_SUBAGENT_EFFORT`; otherwise the session level on the main conversation's model, and on another model that level does not apply (source: creating-custom-subagents.md). Subagents inherit extended-thinking settings; there is no per-subagent thinking setting (source: creating-custom-subagents.md).

| Level    | Behavior                       | Availability                       |
| -------- | ------------------------------ | ---------------------------------- |
| `low`    | Quick, shallow analysis        | available levels depend on the model |
| `medium` | Standard depth                 | available levels depend on the model |
| `high`   | Thorough analysis              | available levels depend on the model |
| `xhigh`  | Extended-depth reasoning       | available levels depend on the model |
| `max`    | Deepest reasoning              | available levels depend on the model |

Which effort levels are accepted depends on the model in use — there is no fixed "all models" or model-specific guarantee (source: creating-custom-subagents.md).

## Session-Scoped Hooks for Subagents

[[claude-code-hooks]] can be defined directly in subagent YAML frontmatter, scoped to the subagent's lifecycle:

```yaml
---
name: secure-writer
tools: Edit, Write
hooks:
  PreToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: "validate-paths.sh"
  Stop:
    - hooks:
        - type: command
          command: "run-tests.sh"
---
```

All hook events are supported. Key behaviors:

- `Stop` hooks defined in subagent frontmatter are **automatically converted** to `SubagentStop` events (source: creating-custom-subagents.md)
- Frontmatter hooks of a project-level subagent run only after you accept the workspace trust dialog for the folder holding the agent file; trusting a parent folder is not enough and a `-p` session does not count as trusted. Hooks from `~/.claude/agents/` and `--agents` definitions run without this step (source: creating-custom-subagents.md)
- Hooks are cleaned up when the subagent finishes
- Project-level hooks for `SubagentStart`/`SubagentStop` also fire for custom subagents

## Agent Teams (Experimental)

A fixed team lead spawns independent Claude Code teammate instances — each with its own context window — that share a file-locked task list and message each other point-to-point through a mailbox, governed by three team-specific hooks (source: agent-teams.md). This is distinct from single-session subagents, which return a result to their caller; subagents that Claude named at spawn can also message each other, and with agent teams enabled a subagent Claude names launches as a teammate (source: agent-teams.md, creating-custom-subagents.md). See the canonical page [[claude-code-agent-teams]] for architecture, communication, team hooks, sizing, and limitations.

## Fork Mode (Experimental)

A **fork** is a subagent that inherits the entire conversation so far instead of starting fresh (source: creating-custom-subagents.md). It drops the input isolation a normal subagent provides: the fork sees the same system prompt, tools, model, and message history as the main session, so a side task can be handed off without re-explaining context. The fork's own tool calls still stay out of the main conversation — only its final result returns (source: creating-custom-subagents.md).

Fork mode is on by default from Claude Code v2.1.302 (in an interactive terminal session from v2.1.232), and the earlier "enabled by default as of v2.1.161" is superseded; set `CLAUDE_CODE_FORK_SUBAGENT=0` to turn it off, or add `"Agent(fork)"` to `permissions.deny` to stop forks only (source: creating-custom-subagents.md).

While fork mode is on (source: creating-custom-subagents.md):

- Claude can start a fork on its own, and in interactive terminal, VS Code, or desktop sessions it cannot wait for a subagent other than `web-fetch`; to let Claude wait, turn fork mode off.
- A subagent Claude spawns from the main conversation starts in the background by default.
- You start a fork yourself with `/subtask <task>`, whether or not fork mode is on; `/fork` now copies the whole session into a new background session, and starts the forked subagent only when agent view is turned off. This replaces the earlier `/fork` directive syntax (source: creating-custom-subagents.md).

A fork inherits the same system prompt, tools, model, and message history as its parent, and only its final result returns; its first request reuses the parent's prompt cache, so it costs less than a fresh subagent for tasks that need the same context (source: creating-custom-subagents.md). Forks appear in a panel below the prompt; select a row and press Enter to open its transcript and send follow-ups (source: creating-custom-subagents.md). Through the Agent tool a fork can pass `isolation: "worktree"`, and a fork cannot spawn further forks (source: creating-custom-subagents.md).

## Claude-Code-Specific Subagent Behavior

- **Workflow-spawned subagents**: subagents spawned by a [[claude-code-workflows]] dynamic workflow use your permission rules and take their permission mode from the standard subagent rules; the earlier claim that they always run in `acceptEdits` mode is not in the refreshed source (source: dynamic-workflows.md). Add the tools they need to your allow rules before a long run (source: dynamic-workflows.md). Workflow agents and agent-team teammates follow their own concurrency limits rather than the subagent limit (source: creating-custom-subagents.md).
- **Subagent worktrees**: subagent (and background-session) worktrees are swept once older than the `cleanupPeriodDays` setting if they are clean (no changed or untracked files, unpushed commits, or dirty submodules), whereas worktrees of a `--worktree` session you haven't backgrounded are never swept; subagent worktrees inherit the same base branch as `--worktree` (the default branch unless `worktree.baseRef` is `"head"`) (source: parallel-sessions-worktrees.md). See [[claude-code-worktrees]].

## CLI-Defined Subagents (`--agents` flag)

Pass subagents as JSON when launching Claude Code for session-scoped definitions that are not saved to disk (source: creating-custom-subagents.md):

```bash
claude --agents '{
  "code-reviewer": {
    "description": "Expert code reviewer. Use proactively after code changes.",
    "prompt": "You are a senior code reviewer.",
    "tools": ["Read", "Grep", "Glob", "Bash"],
    "model": "sonnet"
  }
}'
```

The `--agents` flag accepts the same frontmatter fields as file-based subagents, with `prompt` substituting for the markdown body. Useful for automation scripts and quick testing. `--strict-mcp-config` does not filter inline servers defined here, since they are explicit caller input.

## Model Resolution Order

When more than one source sets a model, Claude Code uses the first of these (source: creating-custom-subagents.md):

1. The per-invocation `model` parameter Claude can pass (it takes an alias, not a full ID or `inherit`)
2. The subagent definition's `model` frontmatter, including `inherit`
3. The `CLAUDE_CODE_SUBAGENT_MODEL` environment variable
4. The main conversation's model, or the spawning subagent's model for a nested subagent

This corrects the earlier order that placed `CLAUDE_CODE_SUBAGENT_MODEL` first; the revision block of the subagent research document says it became a fallback default at v2.1.251 (source: research-subagent-best-practices.md). Setting `CLAUDE_CODE_SUBAGENT_MODEL` alone does not change the model of the built-in Explore and Plan subagents; to force one model onto every subagent, teammate, and workflow agent, set it together with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+), which makes Claude Code ignore the `model` field and per-invocation model, except for forks and `model: inherit` skills (source: creating-custom-subagents.md). A family alias such as `opus` runs on the parent's model when the parent is in the same family; if an `availableModels` allowlist blocks the model, Claude Code substitutes the newest permitted version of the family, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the parent's model (source: creating-custom-subagents.md). By default a nested subagent runs on its spawning subagent's model (source: creating-custom-subagents.md). A fallback model chain keeps a subagent working when its model is unavailable; its report then opens with a "switched to <model>" line (source: creating-custom-subagents.md).

## Agent(agent_type) Spawn Restrictions

When an agent runs as the main thread with `claude --agent`, use `Agent(worker, researcher)` syntax in the `tools` field to restrict which subagent types it can spawn — an allowlist. `Agent` without parentheses allows any subagent. Omitting `Agent` from `tools` prevents spawning any subagents. The `Agent(agent_type)` allowlist syntax applies **only** to an agent running as the main thread with `claude --agent`; in a subagent definition, listing `Agent` in `tools` lets that subagent spawn subagents of its own while the depth limit allows it, but any type list inside the parentheses is ignored (source: creating-custom-subagents.md).

## MCP Server Restrictions (v2.1.153+)

As of v2.1.153, the MCP restrictions that apply to the main session also cover servers declared in subagent `mcpServers` frontmatter: `--strict-mcp-config`, `--bare`, enterprise managed MCP configuration, and `allowedMcpServers`/`deniedMcpServers` policies. When a restriction blocks a server, Claude Code skips it and shows a warning. Managed-settings restrictions apply to every subagent regardless of definition method (source: creating-custom-subagents.md).

## Nested subagents

**A subagent can spawn subagents of its own**, by default up to three layers below the main conversation. At the depth limit Claude Code withholds the `Agent` tool from every subagent except a fork; a fork at the limit keeps `Agent` in its inherited tool list but the tool returns an error instead of spawning (source: creating-custom-subagents.md). Nested subagents suit a delegated task that itself splits into parallel subtasks — a reviewer subagent that dispatches a verifier per finding, for instance — so the intermediate output never reaches the main conversation; only the top-level subagent's summary returns (source: creating-custom-subagents.md).

The limit is configurable through `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`, set to the number of subagent layers wanted below the main conversation; `1` turns nesting off (source: creating-custom-subagents.md). This supersedes the older "subagents cannot spawn subagents" claim still found in the research and analysis documents (source: analysis-creating-custom-subagents.md, research-subagent-best-practices.md). In an interactive terminal session a subagent that launches background subagents waits for their results, so only the top-level subagent's summary returns; in `claude -p` and the Agent SDK it waits only for foreground nested subagents (source: creating-custom-subagents.md). The terminal shows nested subagents as a tree with a `(+N)` descendant count (source: creating-custom-subagents.md).

To keep one subagent from spawning while nesting is on — a reviewer that must stay read-only, say — omit `Agent` from its `tools` list or add it to `disallowedTools` (source: creating-custom-subagents.md). A nested subagent is configured the same way as a top-level one and resolves from the same scopes; every nested spawn counts toward the session-wide subagent limit (source: creating-custom-subagents.md).

## Concurrency, Foreground/Background, and Resume

- **Concurrent limit**: by default the 21st concurrent subagent spawn fails with `Concurrent subagent limit reached` when 20 are running; set `CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` to change it (v2.1.217+); ultracode sessions are exempt, `/subtask` forks and resumes are not blocked by it, and there is no cap on the total spawned over a session (source: creating-custom-subagents.md).
- **Background default**: a subagent other than `web-fetch` that Claude spawns from the main conversation starts in the background. Background subagents run with a smaller built-in tool set (Read, Grep, Glob, LSP, Bash, Edit, Write, WebFetch, Skill, and a few more, plus every MCP tool) and surface every permission prompt in the main session (source: creating-custom-subagents.md). `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` makes Claude wait for subagents instead (source: creating-custom-subagents.md). Tools removed from every subagent include `AskUserQuestion`, `EnterPlanMode`, `ScheduleWakeup`, and `Workflow` (source: creating-custom-subagents.md).
- **Startup context**: a non-fork subagent starts fresh with its own system prompt, the delegation message, CLAUDE.md files (unless Explore, Plan, `web-fetch`, or `omitClaudeMd`), a git-status snapshot (not for Explore and Plan), preloaded skills, and a sibling roster when it has `SendMessage`; output style and the main conversation's auto memory do not reach it, and its context window is sized by its own model (source: creating-custom-subagents.md).
- **Resume**: each invocation creates a new instance; Claude resumes one with `SendMessage` using its agent ID or name, keeping full history. `SendMessage` does not require agent teams; a subagent you stopped yourself does not auto-resume; transcripts live in `~/.claude/projects/{project}/{sessionId}/subagents/` and are cleaned after `cleanupPeriodDays` (30 days by default) (source: creating-custom-subagents.md).
- **Auto-compaction**: subagents compact on their own context and honor `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (source: creating-custom-subagents.md).
- **Output scanning**: Claude Code scans each subagent's final report, inserting a backslash into text imitating its own output such as `<system-reminder>` and prepending a `[harness: subagent output matched instruction-shaped pattern(s):` marker line when a report imitates such a tag or mentions permission-bypass settings; it removes nothing and is no substitute for restricting the subagent (source: creating-custom-subagents.md).
- **Permission mode inheritance**: if the main conversation is in `bypassPermissions`, `acceptEdits`, or auto mode the subagent runs in that mode and ignores its own `permissionMode`; in plan mode it stays in plan mode; `bypassPermissions` set in a subagent applies only when the main conversation is in that mode (v2.1.267+) (source: creating-custom-subagents.md).
- **Subagents vs main conversation**: use subagents for verbose output, tool restrictions, and self-contained work that can return a summary; stay in the main conversation for frequent back-and-forth, phases that share context, and latency-sensitive changes (source: creating-custom-subagents.md).

**Plugin security**: Agents bundled in [[claude-code-plugins]] cannot use `hooks`, `mcpServers`, `permissionMode`, or `initialPrompt` frontmatter fields — these are ignored when loading from a plugin context (source: creating-custom-subagents.md). To use these fields, copy the agent file to `.claude/agents/` or `~/.claude/agents/`.

## Related pages

- [[subagents]]
- [[claude-code-skills]]
- [[claude-code-plugins]]
- [[claude-code-hooks]]
- [[agent-workflows]]
- [[cursor-subagents]]
- [[claude-code-agent-teams]]
- [[claude-code-workflows]]
- [[claude-code-worktrees]]
- [[state-of-practice]]
- [[monorepo-large-codebase-setup]]
- [[claude-code-commands]] — `/agents`, `/tasks`, `/fork`, `/batch`, and `/background` commands control subagent management
- [[claude-code-env-vars]] — `CLAUDE_AGENT_SDK_DISABLE_BUILTIN_AGENTS`, `CLAUDE_ASYNC_AGENT_STALL_TIMEOUT_MS`, `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY`, `TASK_MAX_OUTPUT_LENGTH`, and `CLAUDE_CODE_FORK_SUBAGENT` are documented there
- [[claude-code-tools]] — the Agent tool inheritance rules (tools/disallowedTools precedence) and foreground vs background permission behavior
