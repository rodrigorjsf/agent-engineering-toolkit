# Cursor Tools

**Summary**: Built-in tool capabilities in Cursor IDE — browser automation with visual testing, Instant Grep code search with an Explore subagent, sandboxed terminal execution governed by Run Modes, and git worktrees for parallel agent execution and multi-model comparison.
**Sources**: browser-guide.md, search-guide.md, terminal-guide.md, worktrees-guide.md, README.md (docs/cursor), agent-best-practices.md, mcp-guide.md
**Last updated**: 2026-11-29

---

## Browser Tool

Native browser integration for web automation and visual testing:

| Capability | Description                             |
| ---------- | --------------------------------------- |
| Navigate   | URLs, links, back/forward, refresh      |
| Click      | Click, double-click, right-click, hover |
| Type       | Forms, input fields                     |
| Scroll     | Navigate long pages                     |
| Screenshot | Capture visual state                    |
| Console    | Read logs, errors, warnings             |
| Network    | Monitor HTTP requests/responses         |

Browser logs are written to files the agent greps and reads selectively; screenshots go through the file-reading tool so the agent sees them as images; the agent is prompted to detect running dev servers and reuse their ports (source: browser-guide.md). The Network capability is currently only available in the Agent panel (source: browser-guide.md). The earlier **Design Sidebar** claim is not in the current source.

**Session persistence**: Cookies, localStorage, sessionStorage, IndexedDB preserved across sessions with per-workspace isolation (source: browser-guide.md).

Recommended models per the source: Sonnet 4.5, GPT-5, Auto (the page has not updated this list; treat as dated) (source: browser-guide.md).

**Approval**: browser tools need approval by default (Manual approval recommended, Allow-listed actions, Auto-run); allow/block lists are best-effort and the source warns never to use auto-run with untrusted code or sites. The browser runs as a secure web view controlled through an MCP server extension, with a random per-session token and per-tab IDs (source: browser-guide.md).

**Enterprise**: governed by MCP allowlist/denylist; an optional Browser Origin Allowlist (v2.1+, must be enabled for the organization) restricts automatic navigation and MCP tool execution to listed origins, but link clicks, redirects and client-side navigation from an allowed origin can still reach non-allowed ones (source: browser-guide.md). See [[cursor-mcp]].

## Search Tool

**Instant Grep** is Cursor's custom search engine (it replaces the earlier "Ripgrep" description and outperforms `ripgrep` on large codebases per the source); it supports full regex and word-boundary matching, runs automatically and needs no configuration (source: search-guide.md).

The earlier wiki text described a second mechanism, **Semantic Search** over vector embeddings, with indexing that was 80% complete before use and synced every 5 minutes, plus a 6-week deletion policy. The current search-guide.md no longer mentions semantic search, indexing, `.cursorignore` or those retention terms, so those claims are unverified (needs verification against Cursor's current docs).

**Privacy** (current source): Instant Grep builds and queries its index on your machine; Cursor does not upload file paths or code to build a search index and does not store embeddings of your codebase for search. When the agent opens a match, that file content can still be included in the model request (source: search-guide.md). This contradicts the older "file paths encrypted before sending; embeddings created without source code" wording.

**Explore subagent**: the agent can spawn it to run many parallel searches in its own context window with a faster model and return only relevant findings; it can be requested directly (source: search-guide.md). See [[cursor-subagents]].

**Multi-root workspaces** are supported, but features that rely on a single git root, such as worktrees, are disabled for them; Cloud Agents do not support multi-root workspaces (source: search-guide.md).

## Terminal Tool

The current terminal-guide.md is a **stub**: it says your **Run Mode** controls when commands run, when Cursor asks, and when commands enter the sandbox, and points to the Run Modes page (not mirrored) for platform requirements, network modes, environment variables and `sandbox.json` (source: terminal-guide.md; docs/cursor/README.md, which says Run Modes now holds the sandbox, allowlist, Auto-review, AppArmor and network content). The remaining terminal guidance is troubleshooting: shell themes such as Powerlevel9k/10k can garble inline output, so detect the `CURSOR_AGENT` environment variable in your shell config and skip fancy prompts (source: terminal-guide.md).

MCP tool calls follow the same Run Modes, including **Auto-review**, in which allowlisted tools run immediately and the rest go through a classifier (source: mcp-guide.md). See [[cursor-mcp]].

The sandbox details previously recorded here came from an older terminal-guide.md capture and are **not in the mirrored sources any more; needs verification** against the Run Modes page: macOS built-in sandbox (v2.0+), Windows via WSL2, Linux kernel 6.2+ with Landlock v3 and unprivileged user namespaces, the `cursor-sandbox-apparmor` package (`0.6.0`) for remote environments and the standalone CLI, the auto-run modes **Allowlist**, **Allowlist (with Sandbox)** and **Run Everything** (renamed in Cursor 3.5 from Run in Sandbox / Ask Every Time / Run Everything), and the protection settings list. The Auto-review mode named in the current sources is not part of that older list.

## Worktrees Tool

Git-based isolation so Agent works in separate checkouts while the main checkout stays untouched — used to run several agents on the same repo without conflicts (source: worktrees-guide.md).

The UI-native worktrees feature is **only available in the Agents Window** (the IDE uses the Worktree Skills below); Cursor 3.5 notes also show worktrees working from the Cursor CLI (source: worktrees-guide.md). It lives in the Agents Window: starting or moving an agent into a worktree creates a separate checkout, and after the agent finishes you review the result and can keep working, create a commit or PR from that checkout, or bring the result back into the main workspace.

In the **Editor Window**, use the Worktree Skills commands instead:

| Command                      | Purpose                        |
| ---------------------------- | ------------------------------ |
| `/worktree <task>`           | Isolated experimental run      |
| `/best-of-n <models> <task>` | Multi-model comparison         |
| `/apply-worktree`            | Bring changes to main checkout |
| `/delete-worktree`           | Remove worktree                |

**Setup**: `.cursor/worktrees.json` (checked in the worktree path first, then the project root; used by the Agents Window, the IDE and the Cursor CLI) with `setup-worktree`, `setup-worktree-unix`, and `setup-worktree-windows` keys; the OS-specific keys take precedence over the generic fallback, and each accepts an array of shell commands or a script filepath relative to `worktrees.json`. Debug via the Output panel entry `Worktrees Setup` (source: worktrees-guide.md).

**Discovery** (Cursor 3.5): modified-time checkpoints for the machine worktree root and each workspace subdirectory decide whether to re-scan on startup, so worktrees created while Cursor was closed are not missed (source: worktrees-guide.md).

**Cleanup** (Cursor 3.5+): runs on an interval and keeps the newest worktrees up to a machine-wide cap. Configured via machine-scoped settings — `cursor.worktreeCleanupIntervalHours` and `cursor.worktreeMaxCount` (default cap **25** worktrees per machine, shared across all workspaces) (source: worktrees-guide.md). Worktrees created outside the manager (`/worktree` skills or `git worktree add`) are eligible for deletion. `/best-of-n` only compares runs; it does not merge back (source: worktrees-guide.md). Subagents can also be isolated in their own worktrees; see [[cursor-subagents]].

**Key practice**: Don't symlink dependencies into the worktree (it breaks the main worktree) — use a fast package manager (`bun`, `pnpm`, `uv`) and copy `.env` files instead.

## Related pages

- [[cursor-mcp]]
- [[cursor-plugins]]
- [[cursor-subagents]]
- [[cursor-cli-sdk]]
- [[state-of-practice]]
- [[agent-workflows]]
- [[claude-code-worktrees]]
