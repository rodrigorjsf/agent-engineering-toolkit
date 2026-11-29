# Claude Code Memory

**Summary**: The multi-layered system by which Claude Code maintains persistent project context across sessions — comprising CLAUDE.md and CLAUDE.local.md file hierarchies, native AGENTS.md reading, path-scoped rules in `.claude/rules/`, auto memory from corrections, and import-based composition.
**Sources**: how-claude-remembers-a-project.md, analysis-how-claude-remembers-a-project.md, monorepos-and-large-repos.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

## Memory Layers

| Layer                 | Written By          | Persistence                    | Scope                  |
| --------------------- | ------------------- | ------------------------------ | ---------------------- |
| **CLAUDE.md**         | Human               | Permanent (version-controlled) | Project, user, managed |
| **CLAUDE.local.md**   | Human               | Permanent (gitignored)         | Per-project, just you  |
| **`.claude/rules/`**  | Human               | Permanent (version-controlled) | Launch, or path-specific via `paths` |
| **AGENTS.md**         | Human               | Permanent (version-controlled) | Read natively when no CLAUDE.md exists (v2.1.277+) |
| **Auto memory**       | Claude              | Persistent (local storage)     | Per repository         |
| **Imports** (`@file`) | Human (referencing) | Derived from source files      | Composable             |

## When to Add to CLAUDE.md

Treat CLAUDE.md as the place you write down what you would otherwise re-explain (source: how-claude-remembers-a-project.md). It is context, not enforced configuration: it reaches the model as a user message after the system prompt, and to block an action regardless of what Claude decides you need a `PreToolUse` hook (source: how-claude-remembers-a-project.md). Add to it when:

- Claude makes the same mistake a second time
- A code review catches something Claude should have known about this codebase
- You type the same correction or clarification into chat that you typed last session
- A new teammate would need the same context to be productive

Keep it to facts Claude should hold in **every** session — build commands, conventions, project layout, "always do X" rules. If an entry is a multi-step procedure, move it to a [[claude-code-skills]] skill; if it only matters for one part of the codebase, move it to a [[#Path-Scoped Rules]] file instead.

## CLAUDE.md File Hierarchy

CLAUDE.md files live in several locations, listed below in **load order** — broadest scope first, most specific last, so a project instruction lands in context after a user instruction (source: how-claude-remembers-a-project.md):

| Scope                | Location                                                                                                                              | Purpose                                |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| Managed policy       | macOS `/Library/Application Support/ClaudeCode/CLAUDE.md`; Linux/WSL `/etc/claude-code/CLAUDE.md`; Windows `C:\Program Files\ClaudeCode\CLAUDE.md` | Org-wide instructions, cannot be excluded |
| User instructions    | `~/.claude/CLAUDE.md`                                                                                                                 | Personal preferences, all projects     |
| Project instructions | `./CLAUDE.md` or `./.claude/CLAUDE.md`                                                                                                | Team-shared, via source control        |
| Local instructions   | `./CLAUDE.local.md`                                                                                                                   | Personal per-project, add to `.gitignore` |

Within the directory tree, content is ordered from filesystem root down to the working directory; within each directory `CLAUDE.local.md` is appended after `CLAUDE.md` (source: how-claude-remembers-a-project.md). Subdirectory `CLAUDE.md`/`CLAUDE.local.md` files (e.g. `./src/CLAUDE.md`) are not loaded at launch — they load once Claude reads, writes, or edits another file in that directory (source: how-claude-remembers-a-project.md). This on-demand rule holds only when you start Claude from the repository root or an ancestor of the subdirectory; when you **start Claude from a subdirectory**, it loads that directory's `CLAUDE.md` plus every ancestor's at launch (source: monorepos-and-large-repos.md).

Project `.claude/settings.json` is **not** inherited from parent directories the way `CLAUDE.md` is (the refreshed doc defers to its "where Claude Code looks for each file" reference for exactly which directory's file a session reads), so each subdirectory's settings file must be self-contained (source: monorepos-and-large-repos.md).

### AGENTS.md

Claude Code reads `AGENTS.md` as project instructions natively since **v2.1.277**, so a repository already set up for other agents works without a `CLAUDE.md`, an import, or a setting (source: how-claude-remembers-a-project.md). This supersedes the older advice to symlink `AGENTS.md` to `CLAUDE.md` (source: analysis-how-claude-remembers-a-project.md, state-of-practice-2026-11.md).

| Your repository has | Claude reads |
| ------------------- | ------------ |
| `AGENTS.md`, and no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` in the working directory or above | `AGENTS.md` |
| `AGENTS.md` plus any of those `CLAUDE` files | the `CLAUDE.md` files only |
| A `CLAUDE.md` that imports `AGENTS.md` | `CLAUDE.md`, with `AGENTS.md` included through the import |

(source: how-claude-remembers-a-project.md). `~/.claude/CLAUDE.md`, the managed CLAUDE.md and `.claude/rules/` do not count for that check. Because `CLAUDE.local.md` counts, adding one in an `AGENTS.md`-only project stops Claude reading `AGENTS.md` (source: how-claude-remembers-a-project.md). The **Project instructions** setting (`/config`) changes the default: `claude-md-or-agents-md` (default), `claude-md-and-agents-md`, `claude-md`, `managed-only` (source: how-claude-remembers-a-project.md). `AGENTS.local.md`, `AGENTS.override.md` and anything under `.agents/` are not read; `InstructionsLoaded` hooks do not fire for an `AGENTS.md` read through the setting (source: how-claude-remembers-a-project.md).

Remove older workarounds: a `CLAUDE.md` that only tells Claude in words to read `AGENTS.md` should become `@AGENTS.md` or be deleted, and a `SessionStart` hook that prints `AGENTS.md` now loads a second copy (source: state-of-practice-2026-11.md). Keep an `@AGENTS.md` import where sessions cannot read `AGENTS.md` directly (older versions, built-in plugin disabled). Prefer the import over a symlink on Windows, and note Edit/Write refuse to write through a symlink (source: how-claude-remembers-a-project.md). See [[agent-configuration-files]].

### CLAUDE.local.md

`CLAUDE.local.md` at the project root holds private per-project preferences (sandbox URLs, preferred test data) that should not be checked in (source: how-claude-remembers-a-project.md). It loads alongside `CLAUDE.md` and is treated the same way. Add it to `.gitignore` — running `/init` with the personal option does this for you. Because a gitignored `CLAUDE.local.md` only exists in the worktree where it was created, share personal instructions across worktrees by importing a home-directory file (`@~/.claude/my-project-instructions.md`) instead.

The managed-policy layer can also be supplied as a `claudeMd` key inside `managed-settings.json` rather than a separate file; `claudeMd` set in user, project, or local settings has no effect.

`claudeMdExcludes` is a static path/glob exclusion that skips matching `CLAUDE.md`/rules files — it is a settings-level list, not a per-task switch (source: monorepos-and-large-repos.md). Globs are matched against **absolute** paths, so prefix patterns with `**/` to match by basename or relative location. The arrays merge across user, project, local, and managed scopes, and the exclusion cannot remove a managed-policy `CLAUDE.md`. For a rules file reached through a symlink, a pattern matching either the link path or the target excludes it (before v2.1.239 only the target matched) (source: how-claude-remembers-a-project.md). To focus on one part of the tree per task, start Claude from the relevant directory instead of editing exclusions (source: monorepos-and-large-repos.md).

## Path-Scoped Rules

Rules in `.claude/rules/` are the implementation of [[progressive-disclosure]] for instructions. A rule file **without** `paths` frontmatter loads at launch with the same priority as `.claude/CLAUDE.md`; only a rule with `paths` is conditional (source: how-claude-remembers-a-project.md). `paths` is the only frontmatter field Claude Code reads from a rule (source: how-claude-remembers-a-project.md).

```yaml
---
paths:
  - "src/api/**/*.ts"
---
Use Zod for all API input validation.
Return standardized error responses with error codes.
```

A path-scoped rule loads when Claude uses Read, Write or Edit on a matching file, or views one with a single-file Bash read such as `cat` or `head` (source: how-claude-remembers-a-project.md). Patterns are relative to the rule's base directory (the folder holding `.claude`; for user-level rules, the primary working directory). Brace expansion works (`src/**/*.{ts,tsx}`), within a budget of 1,000 expanded patterns and 4 MiB per `paths` list (source: how-claude-remembers-a-project.md).

### Pattern Examples

- `**/*.ts` — All TypeScript files
- `src/components/*.tsx` — React components
- `src/**/*` — Everything in src
- `*.md` — `.md` files anywhere under the base directory
- `/*.md` — `.md` files directly in the base directory only

User-level rules in `~/.claude/rules/` apply to every project and load before project rules; if a user rule and a project rule conflict, Claude may follow either (source: how-claude-remembers-a-project.md). Symlinked rules whose target is outside the working directory count as external imports: they load only after the one-time approval, and then only those without `paths` (source: how-claude-remembers-a-project.md).

## Import Syntax

Compose instructions from existing files:

- `@README` — Import README content
- `@package.json` — Import package manifest
- `@~/.claude/my-instructions.md` — Cross-project shared instructions
- **Depth limit**: **4 hops** maximum (source: how-claude-remembers-a-project.md). Older notes and wiki text say 5; the current docs say four (source: analysis-how-claude-remembers-a-project.md)
- **No context saving**: imports organize a long file but do not reduce its context cost, because imported files load with the importing CLAUDE.md. Do not split a file with `@imports` "to save tokens"; use `paths`-scoped rules or skills (source: how-claude-remembers-a-project.md, state-of-practice-2026-11.md)
- **Literal mentions**: import parsing skips code spans and fenced blocks; write `` `@README` `` in backticks to mention a path without importing it (source: how-claude-remembers-a-project.md)
- **External imports** (path outside the working directory) trigger a one-time approval dialog per project; user-scope files are trusted without it (source: how-claude-remembers-a-project.md)
- **Symlinks**: Supported for sharing rules across projects (`ln -s ~/shared-claude-rules .claude/rules/shared`), subject to the external-import approval above

## Line Budget

| File             | Target      | Maximum   |
| ---------------- | ----------- | --------- |
| Root CLAUDE.md   | 15–40 lines | 200 lines |
| Plugin CLAUDE.md | 10–30 lines | —         |
| Rule files       | 10–30 lines | —         |

Every token loads on **every request**. The test: "Would removing this cause the agent to make mistakes?" If not, cut it.

The vendor's own figure is "target under 200 lines per CLAUDE.md file"; it is a soft recommendation and Anthropic cites no benchmark for it (source: state-of-practice-2026-11.md, how-claude-remembers-a-project.md). The tighter 15–40 and 10–30 targets are this toolkit's conventions, not vendor figures. Claude Code warns at startup and in `/status` when a file exceeds the recommended length or the files add up past a combined limit (source: how-claude-remembers-a-project.md).

Separate hard limits: Claude Code skips a CLAUDE.md over **4 MiB** entirely (source: how-claude-remembers-a-project.md). On-demand files (subdirectory CLAUDE.md, path-scoped rules) have a smaller per-file limit — 40,000 characters on a 200K window; on a 1M window 200,000 characters on Opus 4.6 and Sonnet 4.6 and 150,000 on later models — beyond which Claude receives only the start of the file plus a note to read the rest (source: how-claude-remembers-a-project.md; applied from v2.1.309).

`/doctor` proposes trims for a checked-in CLAUDE.md, cutting content derivable from the codebase (directory layouts, dependency lists, architecture overviews). `/doctor prompt-audit` (v2.1.283+) reports outdated, broken or contradictory instructions across CLAUDE.md, AGENTS.md, rules, skills, subagents and output styles, and changes nothing until you ask (source: how-claude-remembers-a-project.md).

## Auto Memory

Claude accumulates learnings across sessions without you writing anything (source: how-claude-remembers-a-project.md). It saves four kinds of notes, recorded as a `type` field in the memory file's frontmatter: `user` (role, expertise, preferences), `feedback` (corrections and confirmed approaches), `project` (ongoing work and decisions not derivable from code or git history) and `reference` (where information lives outside the project). It skips anything derivable from the codebase or already in CLAUDE.md, and does not save every session (source: how-claude-remembers-a-project.md). This replaces the earlier description of build commands, debugging insights and architecture notes as typical content. On by default in local sessions; sessions in a self-hosted environment run with it off by default. Toggle via `/memory` (saves `autoMemoryEnabled` to user settings), the `autoMemoryEnabled` setting, or `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`. The `/memory` toggle cannot turn it back on in background sessions or sessions started by another Claude Code session (source: how-claude-remembers-a-project.md).

- **Storage**: `~/.claude/projects/<project>/memory/`, derived from the git repository — all worktrees and subdirectories of one repo share a single auto-memory directory. Machine-local; not shared across machines. Outside a git repo the project root is used. Relocatable via `autoMemoryDirectory` (absolute path or `~/`), now read from any settings scope — user, project, local, policy or `--settings` — with project-level values subject to workspace trust; the earlier "user/policy only" claim is outdated (source: how-claude-remembers-a-project.md). `CLAUDE_CODE_PROJECT_DIR_NAME` (v2.1.234+) names the `<project>` directory explicitly (source: how-claude-remembers-a-project.md). Memory files are excluded from the `cleanupPeriodDays` transcript sweep (source: how-claude-remembers-a-project.md).
- **Structure**: a `MEMORY.md` index plus one topic file per memory (e.g. `user_role.md`, `feedback_testing.md`). Only the first 200 lines or 25 KB of `MEMORY.md` (whichever comes first) load at session start; topic files load on demand. After a write, Claude Code reminds Claude to shorten the index near a limit and returns an error when it is over (source: how-claude-remembers-a-project.md).
- **Subagents**: the main conversation's auto memory is not loaded into subagents (a fork inherits it); a subagent's own memory, enabled with its `memory` field, is a separate directory (source: how-claude-remembers-a-project.md).
- **Timestamps**: a memory file starting with YAML frontmatter gets a `modified` ISO 8601 field recorded on write (source: how-claude-remembers-a-project.md).
- **`/memory`** lists all loaded CLAUDE.md, CLAUDE.local.md, and rules files, toggles auto memory, and links to the auto-memory folder.

## Key Practices

- Use **specific, concrete instructions** ("Use 2-space indentation" not "Format properly")
- Use **markdown headers and bullets**, not dense paragraphs
- Run `/init` to generate a starter CLAUDE.md (`CLAUDE_CODE_NEW_INIT=1` enables an interactive multi-phase flow), but review and prune it by hand: generated context files showed no success gain and cost 20–23% more in the ETH study (source: state-of-practice-2026-11.md; see [[evaluating-agents-paper]])
- Project-root CLAUDE.md survives `/compact` (re-read from disk); instructions given only in conversation, or in a nested CLAUDE.md or path-scoped rule not yet reloaded, do not (source: how-claude-remembers-a-project.md)
- Commit project CLAUDE.md to version control; put private per-project notes in gitignored `CLAUDE.local.md`
- Put personal preferences in user CLAUDE.md, not project
- Don't mix conflicting rules (Claude picks one arbitrarily)
- Prune periodically: 67.4% of CLAUDE.md files in 1,925 repositories changed across several commits, which the authors call "context debt" (source: state-of-practice-2026-11.md)
- Block-level HTML comments (`<!-- ... -->`) in CLAUDE.md are stripped before injection — use them for human-only maintainer notes

## Related pages

- [[agent-configuration-files]]
- [[progressive-disclosure]]
- [[context-engineering]]
- [[claude-code-hooks]]
- [[cursor-rules]]
- [[monorepo-large-codebase-setup]]
- [[state-of-practice]]
- [[evaluating-agents-paper]]
