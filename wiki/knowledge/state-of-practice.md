# State of Practice

**Summary**: What still holds and what is obsolete in agent context files and agent artifacts, as of November 2026, plus how `docs/` marks the currency of each source.
**Sources**: state-of-practice-2026-10.md, state-of-practice-2026-11.md, 0018-docs-snapshots-carry-currency-blocks.md
**Last updated**: 2026-11-29

---

This page is the entry point for "is this advice still current?". It condenses two audits of the raw layer. The October audit checked every source against current vendor docs and papers (source: state-of-practice-2026-10.md). The November delta added a verified deep-research pass on context files and agent artifacts (source: state-of-practice-2026-11.md).

## The underlying principle

Put the smallest set of high-signal tokens in front of the model. Separate the worker from the judge. Prefer a deterministic check to a model's opinion. The principle survived both audits; what changed is which scaffolding serves it (source: state-of-practice-2026-10.md).

Every harness component encodes an assumption about what the model cannot do alone, and those assumptions go stale. The working rule: make each piece of scaffolding a switch you can turn off, and re-test it when the model changes (source: state-of-practice-2026-10.md). See [[harness-engineering]].

## What moved underneath (October 2026)

- **1M-token context is the default** on every current Claude model, so the "context is scarce" advice becomes "context is not free". HumanLayer's warning moved from 40% of the window to a fixed ~100K tokens, which is stricter in absolute terms (source: state-of-practice-2026-10.md). See [[context-engineering]] and [[context-rot]].
- **The API removed old controls.** Prefill, `budget_tokens` thinking budgets and forced `tool_choice` now return HTTP 400 on current models; only `ultrathink` is a recognized keyword (source: state-of-practice-2026-10.md). See [[prompt-engineering]].
- **Harnesses absorbed the workarounds.** Nested subagents, deferred MCP tool schemas, native `AGENTS.md` reading and skills everywhere make hand-built scaffolding redundant (source: state-of-practice-2026-10.md). See [[subagents]] and [[claude-code-mcp]].

## Context files (November 2026)

- Keep each `CLAUDE.md` under 200 lines. `@imports` organize a file but do not save context. `CLAUDE.md` is advisory, so anything that must hold every time goes in a `PreToolUse` hook (source: state-of-practice-2026-11.md). See [[claude-code-memory]] and [[agent-configuration-files]].
- Claude Code reads `AGENTS.md` natively from v2.1.277 when no `CLAUDE.md` exists, which makes pointer files and `SessionStart` print hooks redundant (source: state-of-practice-2026-11.md).
- Cursor rules: under 500 lines each, `.mdc` only, focused and composable; add a rule only after the agent repeats a mistake (source: state-of-practice-2026-11.md). See [[cursor-rules]].
- Content: only what the agent cannot infer from the repository. Repository overviews and LLM-generated files show no success gain and raise cost by 20%+. A separate study found a root `AGENTS.md` made Codex faster without measuring correctness, so cite the two studies together (source: state-of-practice-2026-11.md). See [[evaluating-agents-paper]] and [[progressive-disclosure]].

## Agent artifacts (November 2026)

- **Skills:** `SKILL.md` under 500 lines. The listing truncates `description` plus `when_to_use` at 1,536 characters, so front-load the use case. After compaction, only the first 5,000 tokens of a skill are re-attached (source: state-of-practice-2026-11.md). See [[claude-code-skills]] and [[skill-authoring]].
- **Commands:** merged into skills; `.claude/commands/` keeps working (source: state-of-practice-2026-11.md). See [[claude-code-commands]].
- **Subagents:** use them for context isolation first. A startup warning fires above 15,000 tokens of combined custom descriptions (source: state-of-practice-2026-11.md). See [[claude-code-subagents]].
- **Hooks:** on most events a failed or timed-out hook lets the action through. Claude Code blocks only with `onFailure: "block"`; Cursor only with `failClosed: true` (source: state-of-practice-2026-11.md). See [[claude-code-hooks]] and [[cursor-hooks]].
- **Tools and MCP:** a minimal tool set with no overlapping tools (source: state-of-practice-2026-11.md). See [[agent-protocols]].

## How `docs/` marks currency

Each source file states what it is in a block under its title (source: 0018-docs-snapshots-carry-currency-blocks.md):

| Block | Kind | Rule |
|---|---|---|
| `> Source: <url> — mirrored <date>` | Vendor mirror | Body is the upstream page, verbatim |
| `> **Currency check (<date>):** <verdict>` | Third-party snapshot | Body untouched; verdict says what changed |
| `> **Revision <date>:**` | Our own synthesis | Corrected inline as `~~old~~ → new` |

A source whose verdict reaches `Superseded` or `Obsolete` is deleted, and git history keeps it. On 2026-11-29 that removed the original RPI writeup, the percentage context-zone framework, the HumanLayer repository analysis and a Reddit MCP thread (source: state-of-practice-2026-11.md). See [[rpi-workflow]] for HumanLayer's revised position.

## Not verified

No study has been rerun on the 5.5 model family. The direction of context degradation is well supported, but the absolute thresholds are not. Cursor rule counts, plugin packaging and slash-command design have no evidence base beyond vendor docs (source: state-of-practice-2026-11.md).

## Related pages

- [[context-engineering]]
- [[context-rot]]
- [[agent-configuration-files]]
- [[evaluating-agents-paper]]
- [[claude-code-memory]]
- [[claude-code-skills]]
- [[claude-code-hooks]]
- [[cursor-rules]]
- [[harness-engineering]]
- [[rpi-workflow]]
