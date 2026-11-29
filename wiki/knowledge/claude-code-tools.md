# Claude Code Tools

**Summary**: Catalog of every built-in tool available to Claude Code, including permission requirements, per-tool behavior details, and the rule-format syntax used in permissions, hooks, and subagent definitions.
**Sources**: tools-ref.md, env-var-ref.md
**Last updated**: 2026-11-29

---

Claude Code ships with a fixed set of built-in tools. Tool names are the exact strings used in permission rules, subagent `tools` fields, and hook matchers — see [[claude-code-hooks]], [[claude-code-subagents]], and [[claude-code-skills]] for where each surface accepts them (source: tools-ref.md). Custom tools are added via MCP servers; reusable prompt-based extensions use the `Skill` tool and the [[claude-code-skills]] system instead of adding new tool entries (source: tools-ref.md).

## Built-in Tool Catalog

| Tool | Description | Permission Required |
|:---|:---|:---|
| `Agent` | Spawns a subagent with its own context window; with agent teams enabled, a call that carries a `name` can launch a teammate instead. See [Agent tool](#agent-tool) | No |
| `Artifact` | Publishes an HTML or Markdown file to claude.ai as a private, interactive page; requires a Pro, Max, Ultra, Team, or Enterprise plan and `/login` auth. Turn off with `CLAUDE_CODE_DISABLE_ARTIFACT` | Yes |
| `AskUserQuestion` | Asks multiple-choice questions to gather requirements or clarify ambiguity; questions stay open until answered unless the `askUserQuestionTimeout` setting (`60s`, `5m`, `10m`) is set | No |
| `Bash` | Executes shell commands. See [Bash tool](#bash-tool) | Yes |
| `CronCreate` | Schedules a recurring or one-shot prompt within the current session (session-scoped scheduled tasks) | No |
| `CronDelete` | Cancels a scheduled task by ID | No |
| `CronList` | Lists all scheduled tasks in the session | No |
| `Edit` | Makes targeted edits to specific files. See [Edit tool](#edit-tool) | Yes |
| `EndConversation` | Ends the session in rare cases of sustained abusive input or when you ask and confirm. Shown only on Opus 4.8 / Sonnet 5 / Fable 5 or later, in interactive terminal sessions, not `--bare`, not on Bedrock, Claude Platform on AWS, Google Cloud's Agent Platform, Foundry or cloud-gateway sessions. Never prompts, `PreToolUse` hooks do not run for it, and deny rules cannot remove it | No |
| `EnterPlanMode` | Switches to plan mode to design an approach before coding | No |
| `EnterWorktree` | Creates an isolated git worktree and switches into it, or switches into an existing worktree via `path`; a `path` outside `.claude/worktrees/` prompts (since v2.1.206); from within a worktree only the `path` form under `.claude/worktrees/` is available; removed once `permissions.blockWritesOutsideWorkingDirectories` is on. See [[claude-code-worktrees]] | Some worktrees |
| `ExitPlanMode` | Presents a plan for approval and exits plan mode | Yes |
| `ExitWorktree` | Exits a worktree session and returns to the original directory; not available to subagents that already run in their own working directory. See [[claude-code-worktrees]] | No |
| `Glob` | Finds files by name pattern. **Absent by default on macOS, Linux and WSL.** See [Glob tool](#glob-tool) | No |
| `Grep` | Searches file contents for patterns. **Absent by default on macOS, Linux and WSL.** See [Grep tool](#grep-tool) | No |
| `ListAgents` | Lists the agents Claude can message with `SendMessage`: session subagents, agent-team teammates, your other local sessions and, over Remote Control, cloud sessions | No |
| `ListPlugins` / `ListSkills` / `SearchPlugins` / `SearchSkills` | List or search the plugins and skills enabled for your claude.ai account; only in cloud sessions or the desktop app, not on third-party providers | No |
| `ListMcpResourcesTool` | Lists resources exposed by connected MCP servers | No |
| `LSP` | Code intelligence via language servers: definitions, references, type errors. See [LSP tool](#lsp-tool) | No |
| `Monitor` | Runs a command in the background and feeds each output line back to Claude; can also open a WebSocket and treat each message as an event. See [Monitor tool](#monitor-tool) | Yes |
| `NotebookEdit` | Modifies Jupyter notebook cells. See [NotebookEdit tool](#notebookedit-tool) | Yes |
| `PowerShell` | Executes PowerShell commands natively. See [PowerShell tool](#powershell-tool) | Yes |
| `PushNotification` | Sends a desktop notification; phone push when Remote Control is connected. Not available on Amazon Bedrock, Google Vertex AI, or Microsoft Foundry | No |
| `Read` | Reads file contents with line numbers. See [Read tool](#read-tool) | No |
| `REPL` | Runs the JavaScript Claude writes in Code Mode; available only when Code Mode is on | No |
| `ReportFindings` | Reports code-review findings as a structured list (file, summary, failure scenario, optional `category`) so Claude Code can render them | No |
| `ReadMcpResourceTool` | Reads a specific MCP resource by URI | No |
| `RemoteTrigger` | Creates, updates, runs, and lists cloud scheduled tasks (formerly routines) on claude.ai; backs the `/schedule` command. Requires a claude.ai plan and is not available on third-party providers | No |
| `ScheduleWakeup` | Reschedules the next iteration of a self-paced `/loop` (one minute to one hour out); called by Claude, not users; `stop: true` cancels the pending wakeup | No |
| `SendFeedback` | Drafts a feedback report about Claude Code and queues it under `~/.claude/feedback/drafts/`; nothing is sent until you send it (v2.1.238+) | No |
| `SendMessage` | Sends a message to an agent-team teammate, resumes a subagent by agent ID or name, or messages one of your other Claude Code sessions (cross-session messaging needs v2.1.224+). See [[claude-code-agent-teams]] | No |
| `SendUserFile` | Sends files from the session to you with an optional caption; available when a Remote Control or similar client is connected | No |
| `ShareOnboardingGuide` | Uploads `ONBOARDING.md` and returns a share link; called from `/team-onboarding`. Requires Pro/Max/Team/Enterprise on Anthropic | Yes |
| `Skill` | Executes a skill within the main conversation; prompts only for skills that set `allowed-tools`, `disallowed-tools`, or `hooks`, and for MCP-server skills. See [[claude-code-skills]] | Some skills |
| `SubagentHandback` | Delivers a subagent's final report to the conversation that receives its result; provided only in auto mode, to locally run non-fork subagents | No |
| `SuggestPluginInstall` / `SuggestSkills` | Show a card of plugins or claude.ai skills you can add; same sessions as `ListPlugins` | No |
| `TaskCreate` | Creates a new task in the task list; provided by default only on the models listed under Task Tool Availability | No |
| `TaskGet` | Retrieves full details for a specific task | No |
| `TaskList` | Lists all tasks with their current status | No |
| `TaskOutput` | **Removed in v2.1.277.** Claude reads a background task's output file with `Read` instead | No |
| `TaskStop` | Stops a running background task by ID; also accepts an agent-team teammate or named background agent by ID or name | No |
| `TaskUpdate` | Updates task status, dependencies, or details; can delete tasks | No |
| `TodoWrite` | Manages the session task checklist. Disabled by default in favor of `TaskCreate`/`TaskGet`/`TaskList`/`TaskUpdate`; `CLAUDE_CODE_ENABLE_TASKS=0` re-enables it in sessions that have the task tools | No |
| `ToolSearch` | Searches for and loads deferred tools when MCP tool search is enabled | No |
| `WaitForMcpServers` | Waits for MCP servers still connecting in background; only appears when tool search is disabled (since `ToolSearch` handles the wait when enabled). | No |
| `WebFetch` | Fetches content from a URL. See [WebFetch tool](#webfetch-tool) | Yes |
| `WebSearch` | Performs web searches. See [WebSearch tool](#websearch-tool) | Yes |
| `Workflow` | Runs a dynamic workflow script that orchestrates subagents in background. See [[claude-code-workflows]] | Yes |
| `Write` | Creates or overwrites files. See [Write tool](#write-tool) | Yes |

(source: tools-ref.md)

The 2026-11-29 mirror no longer lists `TeamCreate` or `TeamDelete`; agent teams are now launched through the `Agent` tool with a `name` (source: tools-ref.md). `PushNotification` is unavailable on Bedrock, Claude Platform on AWS, Google Cloud's Agent Platform and Foundry (source: tools-ref.md).

## Task Tool Availability

The Task tools and `TodoWrite` are provided by default only on Opus 4.7, Sonnet 4.6, Haiku 4.5 and earlier models (Claude Code v2.1.268+); on newer or unrecognized models they are left out unless you opt in with `CLAUDE_CODE_ENABLE_TODO_TOOLS=1`, name one in `--allowedTools`, or list them in `--tools`. Background and cloud sessions always provide them. Subagents and in-process teammates have them only when your session does (source: tools-ref.md).

## Permission Rule Formats

All configuration surfaces that accept tool names use the `ToolName(specifier)` format (source: tools-ref.md):

- `permissions.allow` / `permissions.deny` in settings
- `--allowedTools` / `--disallowedTools` CLI flags
- Subagent `tools` / `disallowedTools` frontmatter
- Skill `allowed-tools` frontmatter
- Hook `if` condition fields

Several tools share a specifier format — one rule type covers a group (source: tools-ref.md):

| Rule Format | Covers | Specifier Type |
|:---|:---|:---|
| `Bash(npm run *)` | `Bash`, `Monitor` | Command pattern |
| `PowerShell(Get-ChildItem *)` | `PowerShell` | Command pattern |
| `Read(~/secrets/**)` | `Read`, `Grep`, `Glob`, `LSP` | Path pattern |
| `Edit(/src/**)` | `Edit`, `Write`, `NotebookEdit` | Path pattern |
| `Skill(deploy *)` | `Skill` | Skill name pattern |
| `Agent(Explore)` | `Agent` | Subagent type |
| `WebFetch(domain:example.com)` | `WebFetch` | Domain |
| `WebSearch` | `WebSearch` | No specifier (bare name only) |

An `Edit(...)` allow rule also grants read access to the same path, so no matching `Read(...)` rule is needed. Conversely, a `Read(...)` deny rule also blocks Edit and Write on the same path, including creating a new file there (the Write check needs v2.1.228+) (source: tools-ref.md). Tools not listed in the table above (e.g. `ExitPlanMode`, `ShareOnboardingGuide`) accept only the bare tool name with no specifier (source: tools-ref.md).

Hook `matcher` fields use bare tool names, not the parenthesized rule format. See [[claude-code-hooks]] for matcher-pattern rules.

## Agent Tool

The `Agent` tool spawns a [[claude-code-subagents|subagent]] in a separate context window. The parent receives only the final text result — no intermediate tool calls or outputs (source: tools-ref.md). To cap turns, set `maxTurns` in the subagent definition (source: tools-ref.md).

Tool inheritance for named subagents (source: tools-ref.md):

- **Neither `tools` nor `disallowedTools` set**: inherits every tool available to the parent
- **`tools` only**: gets only the listed tools
- **`disallowedTools` only**: gets every parent tool except the listed ones
- **Both set**: `disallowedTools` takes precedence — a tool in both is removed

Launching the subagent does not itself prompt for permission; Claude Code checks the subagent's own tool calls against your permission rules as it runs. Claude Code runs subagents in the background by default, apart from the cases that run in the foreground. **Foreground subagents** show permission prompts as they happen; **background subagents** surface their prompts in your main session, naming the subagent, and Esc denies that one call without stopping it (source: tools-ref.md). This replaces the earlier claim that background subagents auto-deny any call that would prompt. A `tools` list in which every entry fails to match usually makes the Agent tool return an error instead of launching the subagent. The same `Agent` tool also launches teammates (with a `name`) and forked subagents; see [[claude-code-subagents]] for fork behavior.

## Bash Tool

Each Bash command runs in a separate process with the following persistence rules (source: tools-ref.md):

- **Working directory**: `cd` in the main session carries over to later Bash commands only from a foreground command that exits 0 and ends inside the project directory or an additional working directory (`--add-dir`, `/add-dir`, `additionalDirectories`). Otherwise Claude Code resets to the project directory and appends `Shell cwd was reset to <dir>`. Subagent sessions never carry working directory across commands. Set `CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR=1` to disable carry-over and start every Bash command in the project directory.
- **Environment variables**: do not persist — `export` in one command is not available in the next.
- **Aliases and shell functions**: available. Claude Code sources `~/.zshrc`, `~/.bashrc`, or `~/.profile` at session start and applies the resulting aliases, functions, and shell options to every Bash command.

Two limits apply per command (source: tools-ref.md):

- **Timeout**: 2 minutes by default (`BASH_DEFAULT_TIMEOUT_MS`) (source: tools-ref.md, env-var-ref.md); Claude passes a `timeout` parameter to ask for longer, and the effective ceiling is the larger of `BASH_MAX_TIMEOUT_MS` and the default (10 minutes out of the box).
- **Output length**: output streams to a working file (a command past 5 GB is killed) (source: tools-ref.md). A valid result returns up to roughly 30,000 characters inline (source: tools-ref.md); past that Claude gets the saved file's path plus a preview of up to the first 2,000 characters. A failed result returns up to roughly 10,000 characters as a head-and-tail excerpt with no file path. Exit 1 counts as valid only for `grep`, `rg`, `egrep`, `fgrep`, `find`, `diff`, `test`, `[`, `git diff` and `git grep`. `BASH_MAX_OUTPUT_LENGTH` sets the read-back window (30,000 default, ceiling 150,000); the `bashOutputMaxChars` setting (up to 128,000, v2.1.261+) sizes the inline ceiling and the window together and makes Claude Code ignore `BASH_MAX_OUTPUT_LENGTH`.

For long-running processes, Claude can set `run_in_background: true` to start a background task and continue working; list and stop them with `/tasks`. A foreground command that reaches its timeout is moved to the background instead of stopped (unless it starts with `sleep`; `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` or bare mode disables this). In unattended sessions (`-p`, SDK, CI, cloud; v2.1.285+) background commands have a time limit: 30 minutes by default (10 minutes for `-p` with a text prompt), at most 2 hours, raisable via `BASH_DEFAULT_TIMEOUT_MS` / `BASH_MAX_TIMEOUT_MS`. Local interactive sessions have no limit. On Linux and WSL, `CLAUDE_CODE_TOOL_MEMORY_LIMIT` (v2.1.233+) caps memory for Bash, PowerShell and Monitor commands (source: tools-ref.md).

Activate virtualenv or conda environments before launching Claude Code. To persist environment variables across Bash commands, set `CLAUDE_ENV_FILE` to a shell script, or use a SessionStart hook — see [[claude-code-hooks]] (source: tools-ref.md).

## Edit Tool

`Edit` performs exact string replacement using `old_string` and `new_string`. No regex or fuzzy matching (source: tools-ref.md).

Three checks must pass in order (source: tools-ref.md):

1. **Read-before-edit**: Claude Opus 4.6, Haiku 4.5 and older models always must have read the file in the current conversation, and a `PARTIAL view` read does not count. Newer models can edit an unread file when reading it would need no permission prompt and Read is available. A `Read` deny rule on the path refuses the edit first.
2. **Match**: `old_string` must appear in the file exactly as written — a single character of whitespace difference causes a miss.
3. **Uniqueness**: `old_string` must appear exactly once. For multiple occurrences, Claude either supplies more surrounding context to pin one occurrence, or sets `replace_all: true`.

A file that changed on disk after the last read can still be edited when `old_string` matches the current content exactly and unambiguously. Viewing a file with Bash also satisfies read-before-edit when the command is `cat`, `nl`, `bat`, `batcat`, `head`, `tail`, `sed -n 'X,Yp'`, `grep`, `egrep`, `fgrep`, or `rg` on a single file with no pipes or redirects; if the command printed none of the file's text, the check still applies. Edit and NotebookEdit refuse non-UTF-8 files (except Edit on little-endian UTF-16 with a BOM); `CLAUDE_CODE_PERFORCE_MODE=1` makes Edit, Write and NotebookEdit refuse read-only Perforce files (source: tools-ref.md).

## Glob Tool

`Glob` finds files by name pattern using standard glob syntax including `**` for recursive matching. On Windows it is in the default tool set; on macOS, Linux and WSL Claude Code leaves Glob and Grep out and Claude searches with `find` and `grep` through Bash (embedded `bfs` and `ugrep`), so searches reach hooks and permission rules as `Bash` calls. Both tools return if you name `Glob` or `Grep` in `--tools` or `--allowedTools` (either one in `--allowedTools` restores both; a settings-file allow rule does not), if Bash is removed from the session, or if a subagent lists them in `tools` without Bash (source: tools-ref.md):

- `**/*.js` — all `.js` files at any depth
- `src/**/*.ts` — all `.ts` files under `src/`
- `*.{json,yaml}` — `.json` and `.yaml` files in the current directory

Results are sorted by modification time and capped at 100 files; Claude sees a truncation flag if the cap is hit (source: tools-ref.md).

Glob does **not** respect `.gitignore` by default — it finds gitignored files alongside tracked ones. This differs from [Grep](#grep-tool) which skips gitignored files. To make Glob respect `.gitignore`, set `CLAUDE_CODE_GLOB_NO_IGNORE=false` (source: tools-ref.md).

## Grep Tool

`Grep` searches file contents using [ripgrep](https://github.com/BurntSushi/ripgrep) regex syntax, not POSIX grep (source: tools-ref.md). Metacharacters need escaping (e.g., `interface\{\}` for Go's `interface{}`).

Three output modes (source: tools-ref.md):

- `files_with_matches`: file paths only — the default
- `content`: matching lines with file path and line number
- `count`: match count per file

Scope results with `glob` (e.g. `**/*.tsx`) or `type` (e.g. `py`, `rust`). Set `multiline: true` to match across line boundaries (source: tools-ref.md).

Grep respects `.gitignore` — gitignored files are skipped. To search a gitignored file, Claude passes its path directly (source: tools-ref.md).

## LSP Tool

`LSP` gives Claude code intelligence from a running language server. After each file edit it automatically reports type errors and warnings so Claude can fix issues without a separate build step (source: tools-ref.md). Direct navigation operations include:

- Jump to a symbol's definition
- Find all references to a symbol
- Get type information at a position
- List symbols in a file
- Search for a symbol by name across the workspace
- Find implementations of an interface
- Trace call hierarchies

The tool is inactive until a code-intelligence plugin for the language is installed via [[claude-code-plugins]] (source: tools-ref.md).

## Monitor Tool

The `Monitor` tool requires Claude Code v2.1.98 or later; on Amazon Bedrock, Claude Platform on AWS, Google Cloud's Agent Platform or Foundry, or with `DISABLE_TELEMETRY` or `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` set (feature-flag fetching off), it requires v2.1.310 or later. On Windows it is available only with Git Bash installed (source: tools-ref.md).

`Monitor` lets Claude watch something in the background and react when it changes — without pausing the conversation. Use cases include tailing a log file for errors, polling a PR or CI job for status changes, watching a directory for file changes, or tracking output from any long-running script (source: tools-ref.md).

Claude writes a small watch script, runs it in the background, and receives each output line as it arrives; for a server that already pushes events, Claude can open a WebSocket instead. Every watch has a deadline: 5 minutes by default, at most 30 minutes, at most 10 minutes in `-p` runs with a single prompt; Claude gets one notice at the deadline. Stop a monitor by asking Claude to cancel it or by ending the session; stopping a subagent that started monitors stops them too (source: tools-ref.md).

Monitor uses the same permission rules as Bash — `allow`/`deny` patterns for Bash apply here too; in auto mode Claude Code sets aside allow rules that name `Monitor` itself (source: tools-ref.md). The earlier page said Monitor is unavailable on Bedrock, Vertex and Foundry and when telemetry is disabled; the refreshed source instead sets a v2.1.310 minimum for those cases.

[[claude-code-plugins]] can declare monitors that start automatically when the plugin is active (source: tools-ref.md).

## NotebookEdit Tool

`NotebookEdit` modifies a Jupyter notebook one cell at a time, targeting cells by `cell_id`. It does not perform string replacement across the notebook the way `Edit` does on plain files (source: tools-ref.md).

Three edit modes (source: tools-ref.md):

- `replace`: overwrite the cell's source — the default
- `insert`: add a new cell after the target; with no `cell_id`, adds at the start; requires `cell_type` set to `code` or `markdown`
- `delete`: remove the target cell

Permission rules use the `Edit(...)` path format. A rule like `Edit(notebooks/**)` covers NotebookEdit calls on files in that directory (source: tools-ref.md).

## PowerShell Tool

The `PowerShell` tool lets Claude run PowerShell commands natively (source: tools-ref.md). On Windows without Git Bash it is enabled automatically; with Git Bash installed it is on by default for claude.ai and Console accounts, and `CLAUDE_CODE_USE_POWERSHELL_TOOL=1` enables it on Bedrock, Google Cloud's Agent Platform and Foundry (`0` turns it off). On Linux, macOS and WSL it is opt-in. The earlier "rolling out progressively" wording is replaced by this. Hooks that inspect shell commands should match `Bash|PowerShell`. On Windows with Git Bash, a Bash deny rule (even scoped, like `Bash(git push *)`) also turns PowerShell off silently unless you set `CLAUDE_CODE_USE_POWERSHELL_TOOL=1` or add a scoped `PowerShell(...)` rule (source: tools-ref.md).

Enable via environment variable or settings (source: tools-ref.md):

```json
{
  "env": {
    "CLAUDE_CODE_USE_POWERSHELL_TOOL": "1"
  }
}
```

Linux/macOS/WSL require PowerShell 7+ (`pwsh`). On Windows, Claude Code auto-detects `pwsh.exe` (PS 7+) with fallback to `powershell.exe` (PS 5.1). Claude Code spawns PowerShell with `-ExecutionPolicy Bypass` at process scope only — enterprise Group Policy `MachinePolicy`/`UserPolicy` still applies. To respect the machine's effective execution policy, set `CLAUDE_CODE_POWERSHELL_RESPECT_EXECUTION_POLICY=1` (source: tools-ref.md).

The same working-directory reset behavior as the Bash tool applies, including `CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR` (source: tools-ref.md).

Additional shell-selection settings (source: tools-ref.md):

- `"defaultShell": "powershell"` in `settings.json`: routes interactive `!` commands through PowerShell
- `"shell": "powershell"` on individual command hooks: runs that hook in PowerShell (works regardless of `CLAUDE_CODE_USE_POWERSHELL_TOOL`)
- `shell: powershell` in skill frontmatter: runs inline `` !`command` `` blocks in PowerShell

**Known preview limitations**: PowerShell profiles are not loaded; sandboxing is not supported on Windows (source: tools-ref.md).

## Read Tool

`Read` takes a file path and returns contents with line numbers (source: tools-ref.md). One call returns at most 25,000 tokens (or `CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS`) and refuses a whole file over 256 KB; a whole-file read over the token limit returns the first page with a `PARTIAL view` notice, and from v2.1.296 Claude can read a whole file or long range in one call (source: tools-ref.md).

Supported file types beyond plain text (source: tools-ref.md):

- **Images** (PNG, JPEG, GIF, WebP): returned as visual content; large images are resized/recompressed; files over 128 MB are refused (source: tools-ref.md)
- **PDFs**: short files read whole; files longer than 10 pages require a `pages` range parameter (e.g. `"1-5"`), up to 20 pages per call; page-range reads need `pdftoppm` from poppler-utils on `PATH` (source: tools-ref.md)
- **Jupyter notebooks** (`.ipynb`): all cells with outputs; a notebook over 256 KB of cells or the token limit returns an error, and over 100 MB is refused (256 KB per tools-ref.md; the 100 MB figure is needs verification: no source in docs/). Binary extensions such as `.xlsx`, `.parquet`, `.heic`, `.zip` are refused

Read only reads files, not directories. Claude uses `ls` via Bash to list directory contents (source: tools-ref.md).

## WebFetch Tool

`WebFetch` takes a URL and an extraction prompt; for most pages Claude does not see the full text — a separate model call reads the page and returns an answer (source: tools-ref.md). Where the `web-fetch` built-in subagent is available (claude.ai sign-in on v2.1.287+; off on LLM gateways from v2.1.330 and when feature flags are not fetched), Claude calls the Agent tool to hand it the URL and question; the subagent runs on the `haiku` alias model by default and reads pages up to about 48,000 characters in full. Otherwise Claude calls WebFetch itself and the background-task model reads the page (source: tools-ref.md).

This makes WebFetch **lossy by design** — the extraction prompt determines what reaches Claude. A result that says a page doesn't mention something may only mean the prompt didn't ask about it. Fetch again with a more specific prompt, or use `curl` via Bash for the unprocessed page (source: tools-ref.md).

Key behaviors (source: tools-ref.md):

- Responses are cached for 15 minutes (`CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS` changes it) (source: tools-ref.md, env-var-ref.md); a redirect that changes the host beyond adding or dropping `www.` returns the new URL and no page content, and Claude fetches it with a second call
- Long pages: Claude can ask for the next part of a page (v2.1.290+)

Terminal and VS Code sessions start in auto mode by default: no prompt before a fetch except for domains an `ask` rule matches, and the classifier reviews the fetch instead. In Manual and `acceptEdits` modes Claude Code asks, except for a built-in set of preapproved documentation domains. Add `WebFetch(domain:example.com)` (or `WebFetch(domain:*.example.com)`) to `allow` to skip the prompt; a `domain:` allow rule also lets sandboxed Bash reach that domain. Turn WebFetch off with a `WebFetch` deny rule or `CLAUDE_CODE_DISABLE_WEB_FETCH=1` (source: tools-ref.md).

Sends `User-Agent` beginning with `Claude-User` and an `Accept` header that prefers Markdown (source: tools-ref.md).

## WebSearch Tool

`WebSearch` runs a query against Anthropic's web search backend and returns result titles and URLs. It does not fetch the pages — Claude follows up with WebFetch to read them (source: tools-ref.md).

The tool may issue up to eight backend searches per call. Claude can scope results with `allowed_domains` or `blocked_domains` — the two lists cannot be combined in a single call. Overloaded-API failures are retried with backoff. The search backend is not configurable; to use a different provider, connect an MCP server that exposes a search tool (source: tools-ref.md). An interactive terminal session is limited to 200 WebSearch calls, shared with subagents; from v2.1.290 the limit refills at about 100 calls per hour. Raise it with `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION`, change the refill with `CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR`, or run `/clear`. In `-p` and SDK runs the limit applies per turn (source: tools-ref.md).

WebSearch permission rules take no specifier — a bare `WebSearch` entry in `allow` or `deny` is the only form (source: tools-ref.md).

Availability: WebSearch is available on the Claude API, Claude Platform on AWS, Claude Models on Google Cloud (Anthropic managed), and Microsoft Foundry. On Google Cloud's Agent Platform it works with Opus 4, Sonnet 4, Haiku 4.5, and later models. Amazon Bedrock does not expose the server-side web search tool (source: tools-ref.md).

## Write Tool

`Write` creates a new file or overwrites an existing one with the full content provided. It does not append or merge (source: tools-ref.md).

Whether Claude must have read an existing file before overwriting depends on the model: Opus 4.6, Haiku 4.5 and older models always require it (a Write to an unread existing file fails); newer models can overwrite an unread file under the same conditions as read-before-edit. Notebooks and `PARTIAL view` reads require the read on every model. Write can replace a non-UTF-8 file unless the new content contains `U+FFFD`, and saves it as UTF-8, losing the original encoding. This constraint does not apply to new files. The same Bash commands that satisfy read-before-edit for `Edit` also satisfy it for `Write` (source: tools-ref.md).

For partial changes to an existing file, Claude uses `Edit` instead of `Write` (source: tools-ref.md).

## Checking Available Tools

The exact tool set depends on provider, platform, and settings. To check what's loaded in a running session (source: tools-ref.md):

```text
What tools do you have access to?
```

For exact MCP tool names, run `/mcp` (source: tools-ref.md).

> **Note**: The advisor tool is a server tool that the API runs, not a tool Claude Code implements. It has no name you can reference in permission rules or hook matchers (source: tools-ref.md).

## Related pages

- [[claude-code-hooks]]
- [[claude-code-subagents]]
- [[claude-code-skills]]
- [[claude-code-plugins]]
- [[claude-code-workflows]]
- [[claude-code-worktrees]]
- [[claude-code-agent-teams]]
- [[claude-code-mcp]]
