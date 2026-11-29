# Point-in-time docs carry a currency block; syntheses are revised inline

**Status**: accepted — amends [ADR-0010](0010-vendor-doc-mirrors-are-living.md)

ADR-0010 kept every non-vendor artifact under `docs/` immutable. By late 2026 most of those
snapshots (articles, papers, our own research syntheses) had gone partly stale. The 1M-token
default, the removal of prefill and thinking budgets, and harness features such as nested
subagents and native `AGENTS.md` loading made some of their advice wrong. An immutable body
with no warning misleads any reader who reaches it through the `docs/` fallback.

The sibling `ai-study-library` ran a full currency audit of the same corpus on 2026-10-11. We
adopt its marking scheme, so each file says under its title what kind it is and whether it
still holds:

| Block under the H1 | Kind | Rule |
|---|---|---|
| `> Source: <url> — mirrored <date>` | Vendor mirror (`claude/`, `claude-code/`, `cursor/`, plus vendor pages in `shared/`, `structured-outputs/`, `tool-calling/`, `mcp/`) | Body is the upstream page, verbatim. Re-sync when drift is material. |
| `> **Currency check (<date>):** <verdict>` | Third-party snapshot, or an analysis of one | Body untouched. Verdict is `Current`, `Partially outdated`, `Superseded`, `Obsolete` or `could not verify`, followed by what changed. |
| `> **Revision <date>:**` | Our own synthesis (`general-llm/`, `analysis/`) | Corrected inline as `~~old~~ → new [source]`. |

A snapshot whose verdict reaches `Superseded` or `Obsolete` is deleted, and git history keeps it. So
is a capture whose content cannot be traced to the source it names.

Project-internal working notes (handoffs, run briefs, sync logs) are not sources. They are
deleted once delivered and nothing outside `docs/` references them. Git history keeps them.

## Considered alternative

Keep the bodies and headers immutable, and put all currency information in one dated
state-of-practice file. Rejected because a reader who opens a stale file directly never sees
the summary. The warning has to sit in the file itself.

## Consequences

- Mirrors are re-synced with `scripts/refresh_mirror.py`, which replaces the `/grill-with-docs` docs-sync workflow ADR-0010 named (that skill is not installed).
- `docs/CLAUDE.md` replaces "all other `docs/` artifacts are immutable" with the three block
  rules above.
- The audit's summary lives in `docs/analysis/state-of-practice-2026-10.md`. Later deltas get
  their own dated file, such as `state-of-practice-2026-11.md`. They are never merged into the
  October one.
- The ADR-0010 consequences still apply after a re-sync. Line-range citations in `docs/analysis/`
  must be re-verified, and the affected `wiki/knowledge/` pages must be recompiled.
