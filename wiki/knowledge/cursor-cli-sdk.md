# Cursor CLI, SDK and Bugbot

**Summary**: Programmatic and automated surfaces of Cursor outside the editor — the `agent` CLI (interactive and print mode, output formats, authentication, sandbox and worker commands), the TypeScript and Python SDKs plus the SDK Bridge for other languages, and Bugbot, the pull-request reviewer with rules, effort levels and Autofix.
**Sources**: overview.md, parameters.md, authentication.md, headless.md, output-format.md, typescript.md, python.md, bridge.md, release-notes-sdk.md, bugbot.md
**Last updated**: 2026-11-29

---

## Cursor CLI

The CLI starts an interactive agent session with `agent`, optionally with an initial prompt, and uses the same modes as the editor: **Agent** (default), **Plan** (`Shift+Tab`, `/plan`, `--plan`, `--mode=plan`) and **Ask** (`/ask`, `--mode=ask`, read-only) (source: overview.md). Install with `curl https://cursor.com/install -fsS | bash` (macOS, Linux, WSL) or the PowerShell one-liner (source: overview.md).

- **Sessions**: `agent ls`, `agent resume`, `--continue`, `--resume="<chat-id>"` (source: overview.md).
- **Cloud Agent handoff**: prepend `&` to a message to push the conversation to a Cloud Agent; pick it up at cursor.com/agents (source: overview.md).
- **Sandbox and sudo**: `/sandbox` or `--sandbox <enabled|disabled>`; a masked sudo password prompt sends the password over a secure IPC channel the model never sees (source: overview.md).
- **Worktrees**: `-w, --worktree [name]` runs in a new Git worktree under `~/.cursor/worktrees/<reponame>/<name>`, with `--worktree-base` and `--skip-worktree-setup` (source: parameters.md). Setup scripts come from `.cursor/worktrees.json`; see [[cursor-tools]].
- **Other global options**: `--model`, `--list-models`, `--workspace`, `--plugin-dir` (load a local plugin directory, see [[cursor-plugins]]), `--approve-mcps`, `--trust` (headless only), `-f/--force` (alias `--yolo`), `-H` custom headers (source: parameters.md).
- **Commands**: `login`, `logout`, `status`/`whoami`, `about`, `models`, `mcp` (`login`, `list`, `list-tools`, `enable`, `disable`; see [[cursor-mcp]]), `sandbox` (`enable`, `disable`, `reset`, `run`), `worker` (private cloud worker, with `start` and `debug`, pool and label options, optional `--computer-use`), `generate-rule`, `update`, `create-chat`, and a hidden `acp` server mode (source: parameters.md).

### Authentication

Two methods: browser login (`agent login`, recommended; `NO_OPEN_BROWSER=1` prints the URL instead of opening a browser) and API keys for automation, via `CURSOR_API_KEY` (recommended) or `--api-key`; generate keys in the Cursor Dashboard (source: authentication.md). `agent status` shows authentication state and endpoint configuration (source: authentication.md).

### Headless / print mode

`-p, --print` is non-interactive and **has access to all tools, including write and shell** (source: parameters.md). Without `--force` (or `--yolo`) changes are only proposed, not applied; with it the agent edits files directly (source: headless.md). Files and images are passed by including paths in the prompt; the agent reads them through tool calls (source: headless.md).

### Output formats (`--output-format`, print mode only)

| Format | Behavior |
| ------ | -------- |
| `text` (default) | Only the final assistant message |
| `json` | One JSON object on success (`type: "result"`, `result`, `session_id`, `duration_ms`); on failure a non-zero exit and a message on stderr, no JSON |
| `stream-json` | NDJSON, one line per complete assistant message, ending in a terminal `result` event on success; system `init`, `user`, `assistant` and `tool_call` (started/completed) events |

(source: output-format.md). With `--stream-partial-output`, only assistant events that have `timestamp_ms` and no `model_call_id` carry new text; the other two kinds are duplicates to skip (source: output-format.md). `thinking` events are suppressed in print mode, and consumers should ignore unknown fields (source: output-format.md).

## Cursor SDK

`@cursor/sdk` (TypeScript, Node.js 22.13 or later) and `cursor-sdk` (Python 3.10 or later) expose the same agent that runs in the IDE, CLI and web app (source: typescript.md, python.md). Since 1.0.24 both ship from the same release with a shared version number (source: release-notes-sdk.md).

- **Runtimes**: `local` (the agent loop runs in your process, files from disk) or `cloud` (isolated Cursor-hosted VM with the repo cloned). "Local" is the loop and filesystem, not the model: all inference goes through Cursor's hosted models. The runtime is chosen by passing `local` or `cloud` to `Agent.create()` (source: typescript.md).
- **Concepts**: an **Agent** is a durable container for conversation state; a **Run** is one prompt submission with its own stream, status, result and cancellation; **SDKMessage** are normalized stream events (source: typescript.md).
- **Auth and billing**: `CURSOR_API_KEY` or `apiKey`; user and service-account API keys work, Team Admin keys do not yet. Spend follows IDE pricing and appears under the SDK tag on the usage dashboard. TypeScript also offers `Cursor.auth.login()` for a browser login (source: typescript.md, release-notes-sdk.md).
- **Configuration sources**: MCP servers, subagents and hooks resolve from inline options plus on-disk config, with precedence per-send over creation-time over project files over user files over team/dashboard config. Hooks are **file-based only** (`.cursor/hooks.json`), with no programmatic callback; see [[cursor-hooks]]. `local.settingSources` selects on-disk layers for local runs, and cloud runs always load project, team and plugins (source: typescript.md).
- **Subagents**: define inline via `agents` or in `.cursor/agents/*.md`; inline overrides file-based of the same name. Nested subagents are allowed within a limit: the top-level agent and its direct subagents can launch subagents, a subagent launched by another cannot (source: typescript.md). Background subagent results return to the parent as a follow-up turn on the same run (source: typescript.md). See [[cursor-subagents]].
- **Safety**: local agents run **without a sandbox and without approval** by default, because headless runs have no human to approve; `local.sandboxOptions.enabled: true` enables a platform sandbox, and `local.autoReview: true` routes tool calls through the Auto-review classifier, which the source calls best-effort convenience, not a security boundary (source: typescript.md). Admin command denylists apply to local runs (source: release-notes-sdk.md, 1.0.27).
- **Toolset**: `tools` allowlists built-in tools and `disallowedTools` removes some; both are local only and not persisted across `resume`. Custom tools (`local.customTools`) are local only (source: typescript.md, release-notes-sdk.md).
- **Usage**: per-run token usage on streams; `agent.getUsage()` (Python `get_usage()`) returns billed cost (source: release-notes-sdk.md).
- **Known limitations**: inline `mcpServers` are not persisted across `Agent.resume()`; artifact download is not implemented for local agents; the SDK does not auto-discover credentials from a local Cursor install (source: typescript.md).

### SDK Bridge

A small local server embedding the TypeScript SDK and exposing the same agent surface over a Connect/protobuf protocol (`sdk.v1`), for languages without a first-party SDK. Cursor supports the published protos, the standalone `cursor-sdk-bridge` binaries and the first-party TypeScript and Python SDKs; adapters built on the bridge are the adopter's responsibility. Use the Cloud Agents API instead when only cloud agents over HTTP are needed (source: bridge.md).

## Bugbot

Bugbot reviews pull requests for bugs, security issues and code-quality problems, running on every PR update or when someone comments `cursor review` or `bugbot run` (bot-posted commands are ignored) (source: bugbot.md).

- **Limits**: PRs above a default size are skipped with a comment; files marked `linguist-generated` are excluded; reviews of bot-authored PRs are capped per team (source: bugbot.md).
- **Status**: publishes a `Cursor Bugbot` check (GitHub) with `success`, `neutral` (default when it finds issues) or `failure`; requiring the check alone does not block merges on findings (source: bugbot.md).
- **Configuration**: dashboard settings, personal overrides, and an optional `.cursor/config/bugbot.yaml` (triggers, `review.effort`, PR summaries, `autofix.mode`) read from the PR's **base branch**, so a PR cannot change how Bugbot reviews itself. Precedence: personal overrides, then the YAML file, then team settings; the YAML can only lower Autofix, not raise it (source: bugbot.md).
- **Effort levels** (usage-based plans only): Low, Default, High, Smart (picks a level from your instructions plus PR title, author, repo name and diff) (source: bugbot.md).
- **Rules**: team rules, project `.cursor/BUGBOT.md` files (root always included, nested ones included when changed files fall under them), learned rules (including `@cursor remember [fact]` on a PR) and manual rules; merged in that order, each truncated at 30,000 characters with a 100,000-character combined cap. Cursor project rules in `.cursor/rules/*.mdc` do **not** apply to Bugbot runs (source: bugbot.md). Compare [[cursor-rules]]. Comment `bugbot run verbose=true` to see which rules a run used (source: bugbot.md).
- **Run before you push**: the `/review-bugbot` and `/review` skills (Cursor 3.7+, cursor.com/agents, the CLI) review your branch locally and store the diff's patch ID so Bugbot skips an identical PR diff later (source: bugbot.md). See [[cursor-skills]].
- **Autofix**: spawns a Cloud Agent to fix findings, pushing to a new branch or the existing one (max 3 attempts per PR); available modes depend on the provider (Azure DevOps supports neither), and it needs additional usage credit plus storage enabled (source: bugbot.md).
- **Other**: MCP support on Team and Enterprise plans; an Admin Configuration API for repositories and user access; usage-based billing since the May 2026 pricing update; Bugbot does not read the contents of credential-like files such as `.env` or `*.pem` (source: bugbot.md). Pricing pages under `docs/cursor/pricing/` are out of scope for this wiki page.

## Related pages

- [[cursor-tools]]
- [[cursor-mcp]]
- [[cursor-hooks]]
- [[cursor-subagents]]
- [[cursor-skills]]
- [[cursor-rules]]
- [[cursor-plugins]]
- [[state-of-practice]]
