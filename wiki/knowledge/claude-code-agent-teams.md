# Claude Code Agent Teams

**Summary**: Experimental multi-session orchestration: a team lead spawns independent Claude Code teammates that share a file-locked task list, message each other point-to-point, and are governed by three team hooks.
**Sources**: agent-teams.md, creating-custom-subagents.md, dynamic-workflows.md
**Last updated**: 2026-11-29
---

Agent teams let one Claude Code session coordinate several others working together (source: agent-teams.md). One session acts as the **team lead** — it spawns teammates, assigns work, and synthesizes results — while each teammate runs independently in its own context window and communicates directly with the others; you can also message any teammate directly without going through the lead (source: agent-teams.md). The feature is experimental and disabled by default; enable it by setting the `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` environment variable to `1`, in your shell or in `settings.json` (source: agent-teams.md). The refreshed page no longer states the "v2.1.32 or later" minimum that earlier versions of this wiki page cited (source: agent-teams.md).

Spawning teammates requires an interactive session: with `-p`, including Agent SDK sessions, Claude does not spawn teammates and a named subagent runs as an ordinary subagent (source: agent-teams.md).

## When to use teams instead of subagents

Both agent teams and [[subagents]] parallelize work, but they differ on one decisive axis: communication (source: agent-teams.md). A [[claude-code-subagents]] worker runs in its own context and returns a result to the caller; the main agent manages all of the work (source: agent-teams.md). Subagents that Claude named when it spawned them can also message each other, so "subagents never talk to each other" is no longer strictly true; teammates, by contrast, are fully independent sessions that message each other directly and self-coordinate through a shared task list (source: agent-teams.md, creating-custom-subagents.md).

Use subagents when you need quick, focused workers whose result is all that matters; use agent teams when the workers need to share findings, challenge each other, and coordinate on their own (source: agent-teams.md). Teams are most effective for parallel research and review, building separate new modules or features, debugging with competing hypotheses, and cross-layer changes where each layer has a distinct owner (source: agent-teams.md). They add coordination overhead and use significantly more tokens than a single session, so for sequential tasks, same-file edits, or work with many dependencies, a single session or subagents are the better fit (source: agent-teams.md). Two lighter options sit beside teams: subagents within one session, and cross-session messaging for sessions you run yourself (source: agent-teams.md). [[claude-code-workflows]] are a fourth primitive in which a script, not an agent, holds the plan (source: dynamic-workflows.md). Teams are the concrete Claude Code realization of an orchestrator-style [[agent-workflows]] pattern, with self-coordination replacing a single managing agent.

## How Claude starts a team

Claude launches a teammate when it calls the Agent tool with a `name` while agent teams are enabled, unless the call is a fork or passes `isolation` on the call itself; Claude Code does not ask you to confirm the launch (source: agent-teams.md). Because Claude also names ordinary subagents on its own so it can message them later, enabling the flag changes ordinary delegation: teams can form when you never asked for one (source: agent-teams.md). This reverses the earlier statement on this page that Claude will not create a team without your approval (source: agent-teams.md). To make named subagents launch as subagents again, set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `0`; it is reapplied to the running session when you save `settings.json`, though higher-precedence project, local, `--settings`, or managed settings can still enable it (source: agent-teams.md). If Claude used subagents when you wanted a team, ask again and explicitly request an agent team; subagents appear in the same agent panel as teammates (source: agent-teams.md).

## Architecture

An agent team has four components (source: agent-teams.md):

- **Team lead** — the main session that spawns teammates and coordinates work (source: agent-teams.md).
- **Teammates** — separate Claude Code instances that each work on assigned tasks (source: agent-teams.md).
- **Task list** — a shared list of work items that teammates claim and complete (source: agent-teams.md).
- **Mailbox** — the messaging system for communication between agents; each agent's mailbox is a JSON file at `~/.claude/teams/{team-name}/inboxes/{agent-name}.json`, and entries that don't match the message format are reported as errors and removed (source: agent-teams.md).

A message counts as sent only when the write to the recipient's mailbox file succeeds; on failure the sender gets an error and nothing is sent (source: agent-teams.md).

## The shared task list and file-locked claiming

The shared task list coordinates work across the team: the lead creates tasks and teammates work through them (source: agent-teams.md). Each task is in one of three states — pending, in progress, or completed — and a task can depend on other tasks and shows as blocked until they complete; teammates don't self-claim a blocked task, though you or the lead can still assign it (source: agent-teams.md). The system unblocks dependent tasks automatically when a dependency completes (source: agent-teams.md). The list is available only to agents that have the Task tools; agents without them coordinate through messages (source: agent-teams.md).

The lead can assign a task explicitly, or a teammate can self-claim the next unassigned, unblocked task after finishing its current one (source: agent-teams.md). Task claiming uses **file locking** to prevent race conditions when multiple teammates try to claim the same task simultaneously (source: agent-teams.md).

## Context and communication

Each teammate has its own context window (source: agent-teams.md). When spawned, a teammate loads the same project context as a regular session — CLAUDE.md, MCP servers, and skills — plus the spawn prompt from the lead, but the lead's conversation history does not carry over; if the lead starts with `--setting-sources`, teammates load from the same restricted list (source: agent-teams.md). Because teammates read CLAUDE.md from their working directory like any other session, [[claude-code-memory]] is the way to give project-specific guidance to every teammate at once (source: agent-teams.md).

Messaging is **point-to-point**: you send a message to one specific teammate by name, and to reach everyone you send one message per recipient — there is no broadcast primitive (source: agent-teams.md). Delivery is automatic, without the lead polling (source: agent-teams.md). The lead assigns every teammate a name when spawning it, and any teammate can message any other by that name; tell the lead what to call each teammate to get predictable names (source: agent-teams.md). When a teammate finishes and stops, it automatically notifies the lead and includes its final answer; a teammate whose turn ends on an API error notifies the lead with the error text (source: agent-teams.md).

A `SendMessage` from another agent is flagged to the receiver as coming from another Claude session, not from you: a teammate cannot approve a permission prompt or supply consent on your behalf, and cannot relay a denied action to another teammate to bypass the check (source: agent-teams.md). In auto mode the classifier treats relayed approval claims as untrusted input and reviews `SendMessage` messages, including structured protocol messages, before delivery (source: agent-teams.md).

## Quality-gate hooks

Three [[claude-code-hooks]] events fire over a team's lifecycle, and each one **blocks by exiting with code 2** (source: agent-teams.md):

- **`TeammateIdle`** — runs when a teammate is about to go idle; exit code 2 sends feedback and keeps the teammate working (source: agent-teams.md).
- **`TaskCreated`** — runs when a task is being created; exit code 2 prevents creation and sends feedback (source: agent-teams.md).
- **`TaskCompleted`** — runs when a task is being marked complete; exit code 2 prevents completion and sends feedback (source: agent-teams.md).

## Reusing subagent definitions as teammate roles

When spawning a teammate, you can reference a subagent type from the project, user, managed, or plugin scope, so a role like a security reviewer can be defined once and reused both as a delegated [[claude-code-subagents]] worker and as a teammate (source: agent-teams.md). What applies depends on the display mode (source: agent-teams.md):

- `tools` limits the teammate (in-process teammates also get `SendMessage` and, in a session with the Task tools, `TaskCreate`/`TaskGet`/`TaskList`/`TaskUpdate`); `model` applies in either mode when the spawn prompt names none (source: agent-teams.md).
- For an in-process teammate, `disallowedTools`, `effort`, `autoCompactWindow` (v2.1.296+) apply and the definition body is appended to the default system prompt; for a split-pane teammate the body replaces the default system prompt and `autoCompactWindow` is ignored (source: agent-teams.md).
- `skills` is **not** applied in either mode; `mcpServers` applies to split-pane teammates only, while in-process teammates load MCP servers from project and user settings (source: agent-teams.md).

## Choosing a teammate's model

Claude Code picks each teammate's model from the first that applies: the model your spawn prompt names; the subagent definition's `model` (`inherit` selects the lead's); `CLAUDE_CODE_SUBAGENT_MODEL` when set to anything other than `inherit`; the lead's current model (source: agent-teams.md). Before v2.1.251 `CLAUDE_CODE_SUBAGENT_MODEL` came first; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (v2.1.257+) makes the variable (or the lead's model) win over the first two sources (source: agent-teams.md, creating-custom-subagents.md). `teammateDefaultModel` was removed in v2.1.234 (source: agent-teams.md). A teammate's model and fast mode are fixed at spawn (source: agent-teams.md). If an `availableModels` allowlist blocks the chosen model, Claude Code substitutes the newest permitted version of the family alias or the lead's model (source: agent-teams.md).

## Plan approval for risky work

A teammate that Claude spawns while the lead is in plan mode also works in plan mode until its plan is ready, then sends a plan approval request to the lead (source: agent-teams.md). If you haven't changed that teammate's permission mode since spawn, Claude Code approves the plan as soon as the request arrives, without the lead reviewing it; if you put a running in-process teammate in plan mode with `Shift+Tab`, the lead reviews the plan and approves it or sends it back for revision (source: agent-teams.md). This corrects the earlier description in which the lead always approves or rejects every plan autonomously (source: agent-teams.md). Once approved, the teammate exits plan mode and begins implementation under the lead's current permission mode, or Manual if that is plan mode (source: agent-teams.md).

## Permissions and display modes

A new teammate starts with the lead's permission mode, including `bypassPermissions` (which `--dangerously-skip-permissions` turns on); if the lead is in `dontAsk`, the teammate starts in Manual (v2.1.317+ for split-pane teammates); per-teammate modes cannot be set at spawn (source: agent-teams.md). An in-process teammate not in plan mode runs in the lead's mode while the lead is in `acceptEdits`, `auto`, or `bypassPermissions`, even if its status bar shows Manual (source: agent-teams.md). In-process teammates run under the lead's live allow and deny rules; a split-pane teammate inherits `--disallowedTools` and `--tools` (v2.1.309+) but not `--allowedTools`, so pre-approve actions through `permissions.allow` in `--settings` (source: agent-teams.md). Teammate permission prompts appear in the lead session (source: agent-teams.md).

Teams support two display modes: **in-process**, where all teammates run inside the main terminal and you pick them in the agent panel with the arrow keys and Enter, and **split panes**, where each teammate gets its own pane (requiring tmux or iTerm2 with the `it2` CLI) (source: agent-teams.md). Teammates run in-process until you change the `teammateMode` setting; `"auto"` opens split panes inside tmux or iTerm2 and runs in-process elsewhere, `"tmux"` and `"iterm2"` force a backend, and the experimental `--teammate-mode` flag sets it per session (source: agent-teams.md). This corrects the earlier claim that `"auto"` is the default (source: agent-teams.md). Idle teammate rows hide 30 seconds after the whole panel goes idle and reappear on the teammate's next turn; more than three idle rows collapse into an `N idle agents` row (source: agent-teams.md).

## Storage layout

Teams and tasks are stored locally under a session-derived name, `session-` followed by the first eight characters of the session ID (source: agent-teams.md):

- **Team config**: `~/.claude/teams/{team-name}/config.json`; Claude Code removes this directory when the session ends (source: agent-teams.md).
- **Task list**: `~/.claude/tasks/{team-name}/`; this directory stays on disk after the session ends, governed by `cleanupPeriodDays` (source: agent-teams.md).

The team config holds runtime state such as session IDs and tmux pane IDs plus a `members` array of each member's name and agent ID; the lead's entry always carries the type `team-lead` (source: agent-teams.md). Claude Code rewrites these files on every state update, so they must not be hand-edited or pre-authored (source: agent-teams.md). There is no project-level equivalent: a file like `.claude/teams/teams.json` is treated as an ordinary file (source: agent-teams.md).

## Shutting down

To end a teammate gracefully, refer to it by name; the lead sends a shutdown request, which the teammate can approve or reject with an explanation (source: agent-teams.md). The team's shared directories are cleaned up automatically when the session ends, so there is no separate cleanup step (source: agent-teams.md). This replaces the earlier instruction to ask the lead to run cleanup and to shut teammates down first (source: agent-teams.md).

## Sizing and best practices

There is no hard limit on the number of teammates; start with 3-5 for most workflows, and aim for roughly 5-6 tasks per teammate (source: agent-teams.md). Token cost scales linearly with active teammates and coordination overhead grows, so three focused teammates often outperform five scattered ones (source: agent-teams.md). An in-process teammate's prompt cache holds five minutes by default; `subagentPromptCacheTtl` set to `1h` extends it at a higher cache-write rate (source: agent-teams.md). Give teammates enough task-specific context in the spawn prompt, size tasks as self-contained units with a clear deliverable, and have each teammate own a different set of files to avoid overwrites (source: agent-teams.md). If the lead starts implementing instead of waiting, tell it to wait for teammates (source: agent-teams.md). If you are new to teams, start with research and review tasks that don't require writing code (source: agent-teams.md). Competing-hypothesis debugging works because independent investigators trying to disprove each other avoid the anchoring of sequential investigation (source: agent-teams.md).

## Limitations

Agent teams are experimental, with several known limitations (source: agent-teams.md): `/resume` and `/rewind` do not restore in-process teammates; task status can lag when teammates fail to mark tasks complete, blocking dependent tasks; shutdown can be slow; **a session has exactly one team**, scoped to that session, and you cannot create additional named teams or share one across sessions (this replaces the earlier "clean up before creating another" wording); teammates cannot spawn their own teams or teammates; an in-process teammate's own subagents run in the foreground, and spawning one whose definition sets `background: true` returns an error; the lead is fixed for the team's lifetime; and per-teammate permission modes cannot be set at spawn (source: agent-teams.md).

## Related pages
- [[claude-code-subagents]]
- [[subagents]]
- [[claude-code-workflows]]
- [[agent-workflows]]
- [[claude-code-hooks]]
- [[claude-code-memory]]
- [[claude-code-skills]]
- [[monorepo-large-codebase-setup]]
