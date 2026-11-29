# Progressive Disclosure

**Summary**: An information architecture principle applied to LLM context management — load only what's needed for the current task, organized in tiers from always-loaded to on-demand to invoked, dramatically reducing token waste and improving agent focus.
**Sources**: a-guide-to-agents.md, Evaluating-AGENTS-paper.md, research-agent-workflows-and-patterns.md, research-context-engineering-comprehensive.md, progressive-disclosure-ai-agents.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md, analysis-evaluating-agents-paper.md
**Last updated**: 2026-11-29

---

Progressive disclosure is a core technique for managing agent configuration, and it has become the default packaging: a skill's description is always loaded and its body only on use; MCP tool schemas are deferred by default (source: progressive-disclosure-ai-agents.md, state-of-practice-2026-10.md). The [[evaluating-agents-paper]] (v3) found that context files do not significantly change task success but raise cost by 20–23% (LLM-generated) and up to 19% (developer-written). The earlier wording that comprehensive files "reduce task success by ~3%" is v1 and is superseded: the v3 drops (−0.5% and −2%) are not significant (source: analysis-evaluating-agents-paper.md). Every vendor page and study the library tracks agrees on the rule: always-loaded context is a recurring cost, so keep it short and specific and load the rest on demand; anything that must hold every time belongs in deterministic enforcement such as hooks, linters or CI (source: state-of-practice-2026-11.md). See [[state-of-practice]].

## The Problem: Configuration Bloat

- Typical overgrown AGENTS.md: **641 words and 9.7 sections on average** (CTXbench context-file statistics; the benchmark was called AGENTbench in v1) (source: Evaluating-AGENTS-paper.md)
- All tokens in config files load on **every request**, regardless of relevance
- Instruction compliance degrades as density rises: at 500 simultaneous instructions the best models reach about 68%, reasoning models hold to about 150 instructions, small models decay from low densities (IFScale, arXiv 2507.11538; synthetic keyword task on mid-2025 models, medium confidence) (source: state-of-practice-2026-11.md). The older "~150–200 instructions for frontier models" figure could not be verified for 2026 models (source: a-guide-to-agents.md)
- Context rot is documented by the vendor even with 1M-token windows, which are the default on current Claude models (source: research-context-engineering-comprehensive.md, state-of-practice-2026-10.md)
- LLM-generated context files improve success (+2.7%) only when all other documentation is removed, which implies a redundancy problem (source: analysis-evaluating-agents-paper.md)

## Three Loading Tiers

The 15–40 and 10–30 line budgets below are this toolkit's conventions; Anthropic's own figure is under 200 lines per CLAUDE.md, a soft recommendation with no benchmark (source: state-of-practice-2026-11.md). The 500-line SKILL.md cap is Anthropic guidance (about 5,000 tokens), with detail moved to supporting files (source: state-of-practice-2026-11.md, progressive-disclosure-ai-agents.md). A path-scoped rule loads only when a file matching its `paths` glob is read or edited; a rule without `paths` loads at launch (source: state-of-practice-2026-11.md).

| Tier          | Loaded When                         | Content                                                      | Budget                       |
| ------------- | ----------------------------------- | ------------------------------------------------------------ | ---------------------------- |
| **Always**    | Every request                       | Project description, build commands, critical invariants     | 15–40 lines (root CLAUDE.md) |
| **On-demand** | When matching files are touched     | Language-specific rules, component patterns, API conventions | 10–30 lines per rule file    |
| **Invoked**   | Explicitly called or auto-triggered | Full workflow instructions, reference material, templates    | Under 500 lines per SKILL.md |

## Implementation by Platform

### Claude Code

- **Root CLAUDE.md** → Always loaded (target: 15–40 lines)
- **`.claude/rules/`** → Path-scoped rules with glob patterns; load only when matching files are read
- **Skills (SKILL.md)** → Invoked by name or auto-triggered by description match; **a loaded skill body stays in context for the rest of the session**, and after compaction the most recent invocation of each skill is re-attached (first 5,000 tokens each, 25,000 shared) — scoping is not automatic (source: progressive-disclosure-ai-agents.md)
- **[[claude-code-subagents]]** → Isolated context windows, return only summaries

### Cursor IDE

- **`.cursor/rules/*.mdc`** → Four activation modes: Always Apply, Apply Intelligently, Apply to Specific Files (globs), Apply Manually
- **Skills** → Auto-discovered or manually invoked with `/skill-name`
- **AGENTS.md** → Plain-markdown alternative to rules; nested files supported, the more specific wins (source: state-of-practice-2026-11.md)
- **[[cursor-subagents]]** → Foreground (blocking) or background (async) execution

## Ideal Target: The Minimal Config

The ideal AGENTS.md/CLAUDE.md is a **one-liner project description + package manager + build commands** (<10 tokens). Everything else belongs in scoped files:

```
This is a TypeScript React app. Use pnpm. Run tests with pnpm test.
```

Domain-specific rules go in separate files (e.g., `.claude/rules/typescript.md` with `paths: ["**/*.ts"]`).

## Monorepo Pattern

- Root config describes overall structure and shared conventions
- Package-level configs contain package-specific guidelines
- See [[monorepo-large-codebase-setup]]; note that `@imports` do not save context — imported files load with the importer, so splitting a long file with imports is organization, not progressive disclosure (source: state-of-practice-2026-11.md)
- Agents navigate hierarchies efficiently without bloating the main prompt

## Evidence

The [[evaluating-agents-paper]] (ETH Zurich / LogicStar.ai, v3 posted 2026-09-29) measured (source: analysis-evaluating-agents-paper.md):

- LLM-generated context: **−0.5%** (SWE-bench) and **−2%** (CTXbench) success rate vs. no context, neither significant (p = 0.87 and 0.37), with a significant **20–23% cost increase**
- Developer-provided context: **+2.4%** on average (p = 0.21, not significant), cost up by at most 19%; significantly better than LLM-generated (p = 0.038)
- Context files encourage broader exploration but don't improve direction-finding: repository overviews do not reduce steps to the relevant files

The companion efficiency study (arXiv 2601.20404) found a root AGENTS.md cut median wall-clock time by 28.64% and mean output tokens by 20.08% on 124 small PRs, without measuring correctness (source: state-of-practice-2026-11.md). Cite the two together. Neither has been rerun on the current model family (source: state-of-practice-2026-10.md).

## Phase-Based Loading

Rather than pre-loading all context for a task, phase-based loading exposes content dynamically as the task progresses through phases. This aligns context with the current phase of work rather than the entire anticipated task.

Four implementation patterns (source: progressive-disclosure-ai-agents.md):

1. **Index-first loading** — Load a lightweight table of contents first; fetch full sections only when a query matches. Prevents loading 50,000 tokens of documentation when only a 500-token section is relevant.
2. **Scout pattern** — A lightweight read-only subagent previews the task space and returns a summary; the main agent loads detail only for relevant areas.
3. **Phase-based loading** — Research phase loads broad context; implementation phase loads only the spec and relevant code; review phase loads test results. Each phase starts with a fresh, minimal context.
4. **Skill files without embedded references** — SKILL.md files contain only phase definitions and pointers; reference files are loaded on-demand by phase instruction, not bundled into the skill.

Pattern 4 is now official guidance: "Keep `SKILL.md` under 500 lines. Move detailed reference material to separate files" (source: progressive-disclosure-ai-agents.md).

### Context Trigger System

A trigger system conditionalizes context loading:

1. **Condition detection** — Agent identifies which task phase or content type is active (e.g., "processing payment logic")
2. **Fetch** — Agent retrieves the matching reference file (e.g., `rules/payments.md`)
3. **Scoping** — Fetched content is marked as phase-local and removed after the phase completes

This allows a 50,000-token knowledge base to present as a ~2,000-token effective load per interaction (source: progressive-disclosure-ai-agents.md). Caveat: the article's premise that fetched content does not need to persist is wrong for Claude Code skills, where a loaded body persists for the session; phase-local removal must be done by starting a fresh context or subagent (source: progressive-disclosure-ai-agents.md).

## Related pages

- [[context-engineering]]
- [[context-rot]]
- [[evaluating-agents-paper]]
- [[agent-configuration-files]]
- [[claude-code-memory]]
- [[cursor-rules]]
- [[harness-engineering]]
- [[rpi-workflow]]
- [[state-of-practice]]
- [[monorepo-large-codebase-setup]]
