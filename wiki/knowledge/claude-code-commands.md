# Claude Code Commands

**Summary**: Complete reference for slash commands available in Claude Code — built-in commands, bundled skills, bundled workflows, and MCP prompt commands — organized by workflow phase and full alphabetical listing.
**Sources**: claude-code-commands.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

Commands control Claude Code from inside an active session. Type `/` to see every command available, or type `/` followed by letters to filter. A command is only recognized at the **start of a message**; any text that follows the command name is passed as arguments. At the terminal prompt you can chain up to six skills in one message (`/skill-a /skill-b do XYZ` loads both and passes the trailing text to each). A command sent while Claude is responding is queued until the turn ends, except `/status`, `/tasks` and `/usage`, which run immediately; in fullscreen rendering dialog commands such as `/theme` and `/help` also open immediately (v2.1.234+) (source: claude-code-commands.md).

## Command types

The command namespace has three kinds of entries (source: claude-code-commands.md):

| Kind | Description | Example |
|------|-------------|---------|
| **Built-in** | Fixed CLI logic, behavior coded into the binary | `/clear`, `/model`, `/diff` |
| **Bundled skill** | Prompt handed to Claude — works like [[claude-code-skills]] you write yourself | `/code-review`, `/batch`, `/run` |
| **Bundled workflow** | Dynamic [[claude-code-workflows]] script that fans work out across many subagents | `/deep-research` |

MCP servers can also expose prompts as commands using the `/mcp__<server>__<prompt>` naming pattern — see [MCP prompt commands](#mcp-prompt-commands) below.

To add your own commands, author a skill in `.claude/skills/` or `~/.claude/skills/`. Custom commands have been merged into skills: `.claude/commands/*.md` keeps working and Claude can now invoke it on its own; convert to `.claude/skills/<name>/SKILL.md` only when it needs more than one file (source: state-of-practice-2026-11.md). See [[claude-code-skills]] and [[state-of-practice]].

> **Availability note**: Not every command appears for every user. Availability depends on your platform, plan, and environment. `/desktop` is macOS/Windows only; `/upgrade` only shows on Pro/Max plans. The menu hides unavailable commands and a few by design (e.g. `/heapdump`) until you type the full name; a typo highlights nothing and `Enter` reports `Unknown command` (source: claude-code-commands.md).

## Commands across a typical workflow

### First session in a repo

- `/init` — Generate a starter `CLAUDE.md`; set `CLAUDE_CODE_NEW_INIT=1` for an interactive multi-phase flow that also sets up skills, hooks, and personal memory. If `/init` finds OpenAI Codex or Google Gemini CLI configuration it offers to carry it over with `/import`. See [[claude-code-memory]].
- `/memory` — Refine `CLAUDE.md` memory files and manage auto-memory. See [[claude-code-memory]].
- `/mcp` — Set up MCP server connections. See [[claude-code-mcp]].
- `/agents` — Prints a reminder to ask Claude to create or manage [[claude-code-subagents]] or to edit `.claude/agents/` directly; the interactive interface existed only on v2.1.197 and earlier.
- `/permissions` — Set tool approval rules.

### During a task

- `/plan [description]` — Enter plan mode before a large change.
- `/model [model]` — Switch the AI model; use left/right arrows to adjust effort level.
- `/effort [level|auto|status|ultracode [on|off]]` — Set effort level directly (`low` to `xhigh`, `max`, or `auto`); `ultracode on|off` needs v2.1.284+.
- `/context [all]` — Visualize context usage as a colored grid; shows optimization suggestions.
- `/compact [instructions]` — Summarize the conversation to free up context.
- `/btw <question>` — Ask a quick side question without adding to the conversation history.

### Running work in parallel

- `/agents` — Reminder to manage subagents through Claude or `.claude/agents/`. See [[claude-code-subagents]].
- `/tasks` — List background tasks running in the current session.
- `/background [prompt]` — Detach the current session to run as a background agent; alias `/bg`.
- `/batch <instruction>` — **[Skill]** Decompose a large change into 5–30 independent units (source: claude-code-commands.md), spawn one subagent per unit in an isolated [[claude-code-worktrees|git worktree]], and open PRs. Requires a git repository.
- `/fork [prompt]` — Copy the current conversation into a new background session and keep working here; the copy is told to create its own worktree before code changes (v2.1.221+).
- `/subtask <task>` — Spawn a forked background subagent that inherits the conversation; its result returns to this conversation. See [[claude-code-subagents]].

### Before you ship

- `/diff` — Open an interactive diff viewer for uncommitted changes and per-turn diffs.
- `/code-review [level] [--fix] [--comment] [--max-findings n|all|default] [target]` — **[Skill]** Review the diff, or a PR number/branch/path, for correctness bugs; depending on model and effort the review also covers cleanups. `--fix` applies findings, `--comment` posts them on the GitHub PR or GitLab MR, `ultra` runs a deep cloud review. With no level given it reuses the last `low` through `max` level you typed.
- `/simplify [target]` — **[Skill]** (v2.1.154+, needs verification: no source in docs/) Review code for reuse/simplification/efficiency and apply fixes. Four parallel review agents (source: claude-code-commands.md). Does **not** hunt for bugs — use `/code-review` for that.
- `/review [level] [flags] [pr#|branch|path]` — Alias of `/code-review`, same levels and flags. For a deep cloud review use `/code-review ultra`.
- `/ship [level] [pr] [+bot]` and `/steward [pr] [+bot]` — **[Skill]** `/ship` commits and pushes, opens a PR if none, reviews it, then watches it and pushes fixes; `/steward` watches without the initial review (`/steward stop` ends it).
- `/security-review` — Analyze pending changes for security vulnerabilities (injection, auth, data exposure).

### Between sessions

- `/clear [name]` — Start a new conversation with empty context; previous conversation stays in `/resume`. Aliases: `/reset`, `/new`.
- `/resume [session]` — Resume a conversation by ID/name, or open the session picker. Background sessions appear marked with `bg`.
- `/branch [name]` — Create a branch of the current conversation to try a different direction.
- `/teleport` — Pull a Claude Code on the web session into this terminal; alias `/tp`.
- `/remote-control` — Make this session available for remote control from claude.ai; alias `/rc`.

### When something is wrong

- `/rewind` — Roll code and conversation back to a checkpoint, or summarize from a selected message. Aliases: `/checkpoint`, `/undo`.
- `/doctor` — Diagnose and verify the Claude Code installation; press `f` to fix reported issues.
- `/debug [description]` — **[Skill]** Enable debug logging mid-session and troubleshoot by reading the session debug log.
- `/feedback [report]` — Send product feedback; opens the same dialog as `/bug` with the same consent step.

## Full command reference

| Command | Type | Purpose |
|---------|------|---------|
| `/add-dir <path>` | Built-in | Add a working directory for file access this session. Most `.claude/` config is not discovered from the added path |
| `/advisor [model\|off]` | Built-in | Enable/disable the advisor tool. Accepts `fable`, `opus`, `sonnet`, or a full model ID; `fable` requires Fable access |
| `/agents` | Built-in | Prints a reminder to ask Claude to create/manage [[claude-code-subagents]] or edit `.claude/agents/` directly (interactive UI only on v2.1.197 and earlier) |
| `/autofix-pr [prompt]` | Built-in | Spawn a cloud session to watch the current branch's PR and push fixes on CI failure or review comments. Requires `gh` CLI |
| `/background [prompt]` | Built-in | Detach session to run as a background agent. Alias: `/bg` |
| `/batch <instruction>` | **Skill** | Orchestrate large-scale parallel changes: research codebase, decompose into 5–30 units, present a plan, and once approved spawn one background subagent per unit in an isolated [[claude-code-worktrees\|worktree]] |
| `/branch [name]` | Built-in | Fork the conversation at this point; preserves original, switchable via `/resume` |
| `/btw <question>` | Built-in | Ask a side question without adding to conversation history |
| `/cd <path>` | Built-in | Move the session to a new working directory, keeping the conversation; partial paths show suggestions, `Tab` accepts |
| `/chrome` | Built-in | Configure Claude in Chrome settings |
| `/claude-api [migrate\|managed-agents-onboard]` | **Skill** | Load Claude API reference material; `/claude-api migrate` upgrades model IDs and params; also auto-activates when code imports `anthropic` |
| `/clear [name]` | Built-in | Start new conversation; previous stays in `/resume`. Aliases: `/reset`, `/new` |
| `/code-review [level] [--fix] [--comment] [--max-findings n\|all\|default] [target]` | **Skill** | Review diff, PR, branch or path for correctness bugs (and cleanups, depending on model and effort). `--fix` applies findings; `--comment` posts on the GitHub PR / GitLab MR; `ultra` runs cloud multi-agent review. `/review` is an alias |
| `/color [color\|default]` | Built-in | Set prompt bar color for the session. Colors: `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan` |
| `/compact [instructions]` | Built-in | Summarize conversation to free context; pass focus instructions. See [[claude-code-memory]] |
| `/config [key=value ...]` | Built-in | Open Settings, or set a setting directly (`/config theme=dark`), also in `-p` mode. Alias: `/settings` |
| `/context [all]` | Built-in | Visualize context usage as a colored grid with optimization suggestions |
| `/copy [N]` | Built-in | Copy last assistant response to clipboard; `/copy N` for the Nth-latest; shows picker for code blocks; `w` writes to file |
| `/cost` | Built-in | Alias for `/usage` |
| `/debug [description]` | **Skill** | Enable debug logging and troubleshoot by reading the session debug log |
| `/deep-research <question>` | **Workflow** | Fan out web searches, fetch and cross-check sources, synthesize a cited report |
| `/desktop` | Built-in | Continue session in the Claude Code Desktop app. macOS/Windows only. Alias: `/app` |
| `/diff` | Built-in | Interactive diff viewer for uncommitted changes and per-turn diffs |
| `/doctor [prompt-audit [path]]` | **Skill** | Setup checkup of installation, settings, extensions and `CLAUDE.md`; proposes fixes Claude applies after you confirm; `prompt-audit` audits your instructions |
| `/effort [level\|auto\|status\|ultracode [on\|off]]` | Built-in | Set effort level: `low` to `xhigh`, `max` (session-only), or `auto`; `status` prints it. `ultracode` turns on ultracode (xhigh reasoning + automatic workflow orchestration) for the session, persisted by the `ultracode` setting |
| `/exit` | Built-in | Exit CLI (attached background sessions detach, not stop). Alias: `/quit` |
| `/export [filename]` | Built-in | Export conversation as plain text to file or clipboard |
| `/fast [on\|off]` | Built-in | Toggle fast mode |
| `/feedback [report]` | Built-in | Send product feedback; opens the same dialog as `/bug`, with the same consent step. (The earlier page listed `/bug` and `/share` as aliases; the refreshed source documents `/bug` as its own entry and `/share` could not be re-verified) |
| `/fewer-permission-prompts` | **Skill** | Scan transcripts for common read-only calls; add allowlist to `.claude/settings.json` |
| `/focus` | Built-in | Toggle focus view (last prompt + one-line tool summary + final response). Fullscreen only |
| `/fork [prompt]` | Built-in | Copy the current conversation into a new background session and keep working here; a prompt starts the copy immediately. The earlier "forked subagent whose result returns to your conversation" description now belongs to `/subtask` |
| `/subtask <task>` | Built-in | Spawn a forked background subagent that inherits the full conversation; its result returns to this conversation |
| `/goal [condition\|clear]` | Built-in | Set a session goal: Claude keeps working across turns until the condition is met or the goal clears for another reason; no argument shows the current or last achieved goal; `clear`, `stop`, `off`, `reset`, `none`, `cancel` remove it. Uses a prompt-based Stop hook internally. See [[claude-code-hooks]] |
| `/heapdump` | Built-in | Write a heap snapshot and memory breakdown to `~/Desktop` (or home on Linux without one); attach only the `-diagnostics.json` file when reporting, since the `.heapsnapshot` holds your conversation and credentials. Hidden from the menu until typed in full |
| `/help` | Built-in | Show help and available commands |
| `/hooks` | Built-in | View [[claude-code-hooks]] configurations for tool events |
| `/ide` | Built-in | Manage IDE integrations and show status |
| `/init` | Built-in | Initialize project with a `CLAUDE.md`. `CLAUDE_CODE_NEW_INIT=1` enables interactive flow with skills, hooks, and personal memory setup |
| `/insights` | Built-in | Generate a report analyzing Claude Code sessions: project areas, interaction patterns, friction points |
| `/install-github-app` | Built-in | Set up the Claude GitHub Actions app for a repository |
| `/install-slack-app` | Built-in | Install the Claude Slack app via browser OAuth |
| `/keybindings` | Built-in | Open keyboard shortcuts file |
| `/login` | Built-in | Sign in to Anthropic account |
| `/logout` | Built-in | Sign out from Anthropic account |
| `/loop [interval] [prompt]` | **Skill** | Run a prompt repeatedly while session stays open; omit interval for self-paced; omit prompt to run autonomous maintenance |
| `/mcp [reconnect (<server>\|all)\|enable\|disable [<server>\|all]]` | Built-in | Manage MCP server connections and OAuth. No argument opens interactive list. See [[claude-code-mcp]] |
| `/memory` | Built-in | Edit `CLAUDE.md` memory files, enable/disable auto-memory, view auto-memory entries. See [[claude-code-memory]] |
| `/mobile` | Built-in | Show QR code for the Claude mobile app. Aliases: `/ios`, `/android` |
| `/model [model]` | Built-in | Switch AI model and save as default. No argument opens picker; `s` on a row for session-only switch. With `-p`, a model argument is not saved (v2.1.205+) |
| `/permissions` | Built-in | Manage allow/ask/deny rules for tool permissions. Alias: `/allowed-tools` |
| `/plan [description]` | Built-in | Enter plan mode; pass description to start immediately |
| `/plugin [subcommand]` | Built-in | Manage [[claude-code-plugins]]. Subcommands: `list`, `install`, `enable`, `disable` |
| `/powerup` | Built-in | Discover Claude Code features through quick interactive lessons |
| `/privacy-settings` | Built-in | View and update privacy settings. Pro/Max subscribers only |
| `/radio` | Built-in | Open Claude FM lo-fi radio in browser |
| `/recap` | Built-in | Generate a one-line summary of the current session on demand |
| `/release-notes` | Built-in | View changelog in an interactive version picker |
| `/reload-plugins [--force]` | Built-in | Reload all active [[claude-code-plugins]] without restarting. `--force` bypasses prompt cache warning |
| `/reload-skills` | Built-in | Re-scan [[claude-code-skills]] directories so skills added or changed on disk become available (v2.1.152+) |
| `/remote-control` | Built-in | Make session available for remote control from claude.ai. Alias: `/rc` |
| `/remote-env` | Built-in | Choose the default environment for cloud agents |
| `/rename [name]` | Built-in | Rename the current session; auto-generates from conversation history if no name given |
| `/resume [session]` | Built-in | Resume a conversation by ID/name or open session picker. Background sessions marked `bg` (v2.1.144+). Alias: `/continue` |
| `/review [level] [flags] [pr#\|branch\|path]` | Alias | Alias of `/code-review`. For cloud multi-agent review use `/code-review ultra` |
| `/rewind` | Built-in | Rewind conversation and/or code to a previous point. Aliases: `/checkpoint`, `/undo` |
| `/run` | **Skill** | Launch and drive your project's app to see a change working in the running app (v2.1.145+) |
| `/run-skill-generator` | **Skill** | Write a per-project skill recording how to build and launch the app, so `/run` and `/verify` stop re-discovering it (v2.1.145+) |
| `/sandbox` | Built-in | Toggle sandbox mode. Supported platforms only |
| `/schedule [description]` | Built-in | Create/update/list/run cloud scheduled tasks (formerly routines) on Anthropic-managed infrastructure. Alias: `/routines` |
| `/scroll-speed` | Built-in | Adjust mouse wheel scroll speed interactively. Fullscreen rendering only |
| `/security-review` | Built-in | Analyze pending changes for security vulnerabilities |
| `/setup-bedrock` | Built-in | Configure Amazon Bedrock authentication, region, and model pins. Visible only when `CLAUDE_CODE_USE_BEDROCK=1` is set |
| `/setup-vertex` | Built-in | Configure Google Vertex AI authentication, project, region, and model pins. Visible only when `CLAUDE_CODE_USE_VERTEX=1` is set |
| `/simplify [target]` | **Skill** | Review changed code for cleanup opportunities and apply fixes (v2.1.154+, needs verification: no source in docs/). Four parallel review agents (source: claude-code-commands.md) cover reuse, simplification, efficiency, and abstraction level. Does not hunt for correctness bugs |
| `/skills` | Built-in | List available [[claude-code-skills]]; press `t` to sort by token count; `Space` to hide a skill; `Enter` to save |
| `/stats` | Built-in | Alias for `/usage`. Opens on the Stats tab |
| `/status` | Built-in | Open Settings (Status tab) with version, model, account, connectivity info. Works while Claude is responding |
| `/statusline` | Built-in | Configure Claude Code's status line; describe what you want or run without arguments to auto-configure |
| `/stickers` | Built-in | Check Claude Code sticker availability |
| `/stop` | Built-in | Stop the current background session. Only available while attached to a background session |
| `/tasks` | Built-in | View and manage everything running in the background. Alias: `/bashes` |
| `/team-onboarding` | Built-in | Generate a team onboarding guide from the last 30 days of usage history. Returns a share link for Pro/Max/Team/Enterprise |
| `/teleport` | Built-in | Pull a Claude Code on the web session into this terminal. Alias: `/tp`. Requires claude.ai subscription |
| `/terminal-setup` | Built-in | Configure terminal keybindings for Shift+Enter and other shortcuts. Only visible in terminals that need it (VS Code, Cursor, Devin Desktop, Alacritty, Zed) |
| `/theme` | Built-in | Change color theme; includes auto, light/dark, colorblind-accessible, ANSI, and custom themes from `~/.claude/themes/` |
| `/tui [classic\|fullscreen]` | Built-in | Set and relaunch into the terminal UI renderer; `default`, or `classic` on v2.1.327+, selects the classic renderer; no argument prints the active one |
| `/ultrareview [PR or branch]` | Built-in | Deep multi-agent cloud review; the preferred invocation is `/code-review ultra` |
| `/upgrade` | Built-in | Open the upgrade page to switch plan tier |
| `/usage` | Built-in | Show session cost, plan usage limits, and activity stats. On paid plans: breakdown by skill, subagent, plugin, MCP server. Aliases: `/cost`, `/stats` |
| `/usage-credits` | Built-in | Configure usage credits to keep working when hitting a limit |
| `/verify` | **Skill** | Confirm a code change does what it should by building and running the app and observing the result (v2.1.145+) |
| `/voice [hold\|tap\|off]` | Built-in | Toggle voice dictation or enable in a specific mode. Requires claude.ai account |
| `/artifacts` | Built-in | List artifacts you own or that are shared with you; attach one, open it in the browser, or copy its link |
| `/autocompact [auto\|<tokens>]` | Built-in | Set the auto-compact window (e.g. `500k`); saved to user settings |
| `/auto-mode-setup` | Built-in | Draft `autoMode.environment` entries from your project and recent sessions, then save to user settings |
| `/bug [report]` | Built-in | Report a bug or share the conversation after a consent screen |
| `/import [codex\|gemini\|cursor] [--dry-run] [--yes]` | Built-in | Bring instruction files, MCP servers, commands, subagents and skills from Codex, Gemini CLI or Cursor into Claude Code |
| `/list-agents` | Built-in | List subagents, teammates and other sessions Claude can message, with the name to use for each. Alias: `/peers` |
| `/output-style [style]` | Built-in | List or switch output styles (v2.1.269+) |
| `/rate-limit-options` | Built-in | Ways to keep working when a claude.ai usage limit blocks a request |
| `/restart` | Built-in | Restart Claude Code and resume the session to apply an installed update (v2.1.288+, native install on macOS/Linux, not WSL). Alias: `/update` |
| `/skill-doctor` | Built-in | Show what each skill costs in context and how often it is used, to find skills to turn off (v2.1.252+) |
| `/ship [level] [pr] [+bot]` | **Skill** | Commit and push, open a GitHub PR if none, review, then watch the PR and push fixes |
| `/steward [pr] [+bot]` | **Skill** | Watch the open PR and push fixes for review feedback and failing checks, without the initial review; `/steward stop` ends it |
| `/update-config [request]` | **Skill** | Describe a settings change (allow a command, set an env var, add a hook) and Claude edits the matching `settings.json` |
| `/dataviz`, `/design`, `/design-sync`, `/motion`, `/slides`, `/whiteboard`, `/artifact-capabilities`, `/artifact-diagramming` | **Skill** | Artifact-related bundled skills: chart design guidance, UI/design canvases, syncing a React design system, animations, slide decks, whiteboards, and the artifact runtime and diagramming references (details in the source) |
| `/claude-in-chrome [task]`, `/claude-approvals`, `/plugin-authoring`, `/workflow-authoring` | **Skill** | Browser tasks through Claude in Chrome; edit or tune a Claude Approvals policy (v2.1.331+); the mod-writing reference; the dynamic-workflow script reference |
| `/design-login`, `/passes` | Built-in | Authorize design-system access for `/design-sync`; share a free week of Claude Code (only if eligible) |
| `/web-setup` | Built-in | Connect GitHub account to Claude Code on the web using local `gh` CLI credentials |
| `/workflows` | Built-in | Open the workflow progress view to watch, pause, resume, or save running/completed [[claude-code-workflows]] |

## MCP prompt commands

MCP servers can expose prompts that appear as commands in the `/` menu. These are dynamically discovered from connected servers and use the format:

```
/mcp__<server>__<prompt>
```

For example, a connected `memory` MCP server might expose `/mcp__memory__store`. See the `/mcp` command to manage server connections (source: claude-code-commands.md).

## Removed commands

| Command | Removed | Migration |
|---------|---------|-----------|
| `/pr-comments [PR]` | v2.1.91 | Ask Claude directly to view pull request comments |
| `/vim` | v2.1.92 | Use `/config` → Editor mode to toggle Vim/Normal editing |
| `/ultraplan <prompt>` | removed | Use plan mode instead |

## Bundled skills quick reference

Bundled skills listed separately from the full table for easy scanning (source: claude-code-commands.md):

| Skill command | Purpose |
|--------------|---------|
| `/batch` | Parallel large-scale codebase changes in isolated worktrees |
| `/claude-api` | Claude API reference loader + migration helper |
| `/code-review` | Diff review for correctness bugs; `--fix`, `--comment`, `ultra` variants |
| `/debug` | Debug logging + log analysis |
| `/fewer-permission-prompts` | Auto-populate allowlist from transcript analysis |
| `/loop` | Repeated prompt execution or autonomous maintenance |
| `/run` | Launch app and observe change in the running process |
| `/run-skill-generator` | Record per-project launch recipe for `/run`/`/verify` |
| `/ship`, `/steward` | Commit/push/review/watch a PR; watch-only variant |
| `/update-config` | Edit `settings.json` from a description |
| `/simplify` | Cleanup-only review (no bug-hunting); applies fixes |
| `/verify` | Build + run + observe to confirm a change works |

## Related pages

- [[claude-code-skills]]
- [[claude-code-workflows]]
- [[claude-code-subagents]]
- [[claude-code-hooks]]
- [[claude-code-memory]]
- [[claude-code-plugins]]
- [[claude-code-worktrees]]
- [[claude-code-mcp]]
- [[agent-workflows]]
- [[state-of-practice]]
