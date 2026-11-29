# Agent Configuration Files

**Summary**: Repository-level context files (AGENTS.md, CLAUDE.md, .cursorrules) that provide persistent project-specific instructions to coding agents — the primary interface between developers and AI tools, governed by the principle that less is more.
**Sources**: a-guide-to-agents.md, how-claude-remembers-a-project.md, rules.md, Evaluating-AGENTS-paper.md, analysis-a-guide-to-agents.md, analysis-how-claude-remembers-a-project.md, monorepos-and-large-repos.md, state-of-practice-2026-11.md, analysis-evaluating-agents-paper.md, state-of-practice-2026-10.md
**Last updated**: 2026-11-29

---

## File Types by Platform

| File                    | Platform       | Purpose                              | Loaded                               |
| ----------------------- | -------------- | ------------------------------------ | ------------------------------------ |
| **CLAUDE.md**           | Claude Code    | Project-specific instructions        | Every request (directory hierarchy)  |
| **AGENTS.md**           | Cross-platform | Portable agent instructions; read natively by Claude Code v2.1.277+ when no CLAUDE.md exists, and supported by Cursor | Every request (nearest nested file takes precedence in Cursor) |
| **.cursor/rules/*.mdc** | Cursor         | Scoped rules with activation modes   | By mode (always, auto, glob, manual) |
| **.claude/rules/*.md**  | Claude Code    | Path-scoped rules with glob patterns | When matching files touched          |

AGENTS.md is stewarded by the Agentic AI Foundation under the Linux Foundation and reported as used by over 60k open-source projects (source: a-guide-to-agents.md). The older advice that Claude Code "doesn't use AGENTS.md" and needs a `CLAUDE.md` symlink is **outdated**: since v2.1.277 it reads `AGENTS.md` when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the working directory or above; with both present only `CLAUDE.md` loads unless **Project instructions** is set to `claude-md-and-agents-md` (source: a-guide-to-agents.md, analysis-a-guide-to-agents.md, how-claude-remembers-a-project.md). Tool-specific interpretation differences between agents remain (source: analysis-a-guide-to-agents.md). Details and workaround cleanup in [[claude-code-memory]].

## CLAUDE.md Hierarchy

Claude Code discovers CLAUDE.md files via directory traversal:

1. **Managed policy** — `/etc/claude-code/CLAUDE.md` (Linux), `C:\Program Files\ClaudeCode\CLAUDE.md` (Windows)
2. **User** — `~/.claude/CLAUDE.md`
3. **Project** — `./CLAUDE.md` or `./.claude/CLAUDE.md`
4. **Subdirectory** — Nested CLAUDE.md files (lazy loading: loaded once Claude reads, writes or edits a file there)

All discovered files are **concatenated**, not overridden: content runs from the filesystem root down to the working directory, so instructions closer to the working directory are read last (source: how-claude-remembers-a-project.md). Managed policy loads first and cannot be excluded. The older shorthand "Enterprise > Personal > Project" precedence is not what the docs describe; conflicting instructions are resolved by the model, which may pick either (source: how-claude-remembers-a-project.md). CLAUDE.md is advisory; enforce with hooks or managed settings (source: state-of-practice-2026-11.md).

### Import Syntax

- `@README` — Import file content
- `@package.json` — Import project files
- `@~/.claude/my-instructions.md` — Cross-project imports
- Import depth limit: **4 hops maximum** (earlier text said 5; the current docs say four) (source: how-claude-remembers-a-project.md, analysis-how-claude-remembers-a-project.md)
- Imports organize a file but do not save context: the imported file loads with the importer (source: state-of-practice-2026-11.md)

## Cursor Rules System

Four activation modes for `.cursor/rules/*.mdc` files:

| Mode                | Frontmatter                          | When Active           |
| ------------------- | ------------------------------------ | --------------------- |
| Always Apply        | `alwaysApply: true`                  | Every chat session    |
| Apply Intelligently | `alwaysApply: false` + `description` | Agent deems relevant  |
| Specific Files      | `globs: ["**/*.ts"]`                 | Pattern-matched files |
| Manual              | Neither                              | @-mentioned in chat   |

**Precedence**: Team Rules → Project Rules → User Rules

Project rules must use the `.mdc` extension: a plain `.md` file in `.cursor/rules/` is ignored. A file mention such as `@template.ts` inside a rule only tells the agent where to look; the contents are not inlined (source: rules.md, state-of-practice-2026-11.md). Plain-markdown alternative: AGENTS.md, with nested files supported and the more specific one winning (source: state-of-practice-2026-11.md).

## Line Budgets

| Config File      | Target          | Maximum   |
| ---------------- | --------------- | --------- |
| Root CLAUDE.md   | 15–40 lines     | 200 lines |
| Plugin CLAUDE.md | 10–30 lines     | 200 lines |
| Rule files       | 10–30 lines     | 200 lines |
| Cursor rules     | Under 500 lines | —         |

The 200-line CLAUDE.md figure is Anthropic's soft recommendation with no benchmark behind it; the 15–40 and 10–30 line targets are this toolkit's conventions (source: state-of-practice-2026-11.md). The ETH study found no relation between file length and outcome (source: analysis-evaluating-agents-paper.md).

## What Belongs in Config Files

The evidence on content (source: state-of-practice-2026-10.md, state-of-practice-2026-11.md): context files raise inference cost by over 20% on average without generally improving task success (Gloaguen et al., v3); repository overviews "are not helpful"; instructions about non-standard tooling and conventions are followed. Developer-written files significantly outperform LLM-generated ones. Run `/init` output through hand review rather than committing it as is. See [[evaluating-agents-paper]], which also covers the companion efficiency study (arXiv 2601.20404: a root AGENTS.md cut median wall-clock time 28.64% and output tokens 20.08%, correctness not measured).

**Include** (unique value):

- Build and test commands
- Project-specific conventions not inferable from code
- Non-obvious patterns and gotchas
- Package manager preferences
- Non-standard tools by name: agents use a tool when the file mentions it (`uv` 1.6 uses per task when mentioned vs <0.01 when not) (source: analysis-evaluating-agents-paper.md)

**Exclude** (redundant or harmful):

- Standard language conventions (agents already know these)
- Information inferable from the codebase, including repository overviews and directory layouts
- Copied style guides (use a linter) and documented common commands, for Cursor rules (source: rules.md)
- Dense paragraphs (use headers and bullets)
- Personal preferences in project files
- Conflicting rules (model picks one arbitrarily)

## Per-directory CLAUDE.md vs path-scoped rules

When a convention belongs to one part of a large repo, choose between two placement mechanisms:

- **Per-directory `CLAUDE.md`** — lives with the code it governs, versioned by that directory's owners, and loads either at launch (when you start Claude from that directory) or on demand (when Claude reads files there) (source: monorepos-and-large-repos.md).
- **Path-scoped `.claude/rules/`** — centralized at the repo root and loads only when files matching its `paths:` glob are touched (source: monorepos-and-large-repos.md).

Prefer path-scoped rules when one convention applies to many scattered paths, or when you want all conventions collected in one place rather than spread across directory-local files (source: monorepos-and-large-repos.md). See [[monorepo-large-codebase-setup]] for scoping Claude Code to part of a monorepo.

## Related pages

- [[progressive-disclosure]]
- [[evaluating-agents-paper]]
- [[claude-code-memory]]
- [[cursor-rules]]
- [[context-engineering]]
- [[monorepo-large-codebase-setup]]
- [[state-of-practice]]
