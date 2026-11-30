# Initializers interview for non-inferable content; AGENTS.md is the base file on Claude Code

**Status**: accepted (2026-11-29)

Both initializers generated context files from codebase analysis alone, and `agents-initializer`
enforced a 15-line floor on the root file that its own template described as padding. The current
evidence (`docs/analysis/state-of-practice-2026-11.md` rows 6 and 9) says the opposite: files an
LLM writes from what it can read do not help, the content worth keeping is what the agent cannot
infer, and a rule earns its place only after the agent repeats a mistake.

An initializer now works in two steps. It detects what the repository proves (build, test and
lint commands, with the file that shows each), then asks the user for **Non-inferable content**:
up to about five questions, chosen from what the analysis could not answer, each one skippable.
It writes only what was detected with evidence or supplied by the user. A short file, or no file,
is a valid result. No artifact has a minimum length.

On Claude Code, `AGENTS.md` is the base file. Claude Code reads it natively since v2.1.277, but
only when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists in the working directory
or any directory above it (`~/.claude/CLAUDE.md` and `.claude/rules/` do not count). The
"neither file" check therefore tests those three names in the project and its ancestors. When it
passes, `init-claude` writes `AGENTS.md` only, plus `.claude/rules/` files for path-scoped content. The
`init-claude`/`improve-claude` pair covers the surfaces only Claude Code has and never repeats
what `AGENTS.md` holds. The plugins no longer recommend a symlink between the two files.

When a `CLAUDE.md` already exists, `improve-claude` proposes moving the content every agent can
use into `AGENTS.md`. If nothing Claude Code-only remains, it proposes deleting `CLAUDE.md`;
otherwise `CLAUDE.md` keeps those lines and imports the rest with `@AGENTS.md`. Both moves happen
only after the user confirms.

The interview also applies to the standalone `init-agents` skill.

## Considered alternatives

- **Minimal generator, no questions**: keep one-command generation and emit only verifiable
  commands. Rejected because it leaves out exactly the content that makes the file worth loading.
- **`AGENTS.md` plus a `CLAUDE.md` that imports it** (`@AGENTS.md`). This also works before
  v2.1.277 and in the sessions where the vendor says native reading is unavailable. This was the
  recommended option; the owner chose `AGENTS.md` only. The trade-off on record: one file fewer,
  against no fallback where native reading does not happen.
- **Merge the four `agents-initializer` skills into two.** Rejected: it renames skills users
  already invoke.

## Consequences

- Initialization is interactive. This is a breaking change: `agents-initializer` and
  `cursor-initializer` move to 2.0.0.
- `agents-initializer` requires Claude Code v2.1.277 or later for a project that has no
  `CLAUDE.md`; its README says so.
- A `CLAUDE.local.md` added later, or a `CLAUDE.md` in an ancestor directory, stops Claude Code
  from reading the generated `AGENTS.md`. The init skill warns when it detects either.
- The Cursor initializer stays rules-first (ADR-0001). The interview applies to it unchanged.
- Test scenarios for the init skills need scripted user answers, including the skip-everything
  case.
