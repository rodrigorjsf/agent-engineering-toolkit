# Docs Drift Manifest — cursor-initializer

Centralized registry of all reference file → source doc mappings for drift detection across the `cursor-initializer` plugin.

base_path: `plugins/cursor-initializer/skills/`

Updated: 2026-11-29 — created; every reference re-validated against the 2026-11-11 Cursor mirrors. Research claims were re-checked only where the Status cell says so.

## Purpose

This manifest maps every reference file under `plugins/cursor-initializer/skills/*/references/` to the source documents it distills:

- **Primary** — Cursor official documentation under `docs/cursor/` (`rules/rules.md`, `best-practices/agent-best-practices.md`, `hooks/hooks-guide.md`, `skills/agent-skills-guide.md`).
- **Industry Research** — vendor-neutral research under `docs/general-llm/` and the state-of-practice summaries under `docs/analysis/`. Cited as research, never as product guidance.

When a source document changes, every reference derived from it must be re-validated and either confirmed or refreshed. `init-cursor` and `improve-cursor` copies of the same file name differ on purpose (generation vs improvement); they are not a parity family.

## How to Use

1. Each reference file below must exist on disk, and each source document it cites must exist.
2. When a source changes (`git diff <last-validated> -- <source>`), re-check the claims of every reference that lists it.
3. The set of reference files must match the set tracked here: no orphans, no missing entries.

---

## Reference File Registry

### init-cursor

| Reference File | Source Document(s) | Status |
|----------------|--------------------|--------|
| `references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md`, `docs/general-llm/research-context-rot-and-management.md`, `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/Evaluating-AGENTS-paper.md` | Cursor facts validated 2026-11-29; research sources not re-checked |
| `references/cursor-rules-system.md` | `docs/cursor/rules/rules.md`, `docs/cursor/best-practices/agent-best-practices.md` | validated 2026-11-29 (`.mdc` required, 500-line guidance, nested `AGENTS.md`) |
| `references/progressive-disclosure-guide.md` | `docs/cursor/rules/rules.md`, `docs/general-llm/a-guide-to-agents.md` | validated 2026-11-29 (stale line citations removed) |
| `references/validation-criteria.md` | `docs/cursor/rules/rules.md` | validated 2026-11-29 |
| `references/what-not-to-include.md` | `docs/general-llm/Evaluating-AGENTS-paper.md`, `docs/general-llm/a-guide-to-agents.md`, `docs/cursor/rules/rules.md`, `docs/analysis/state-of-practice-2026-10.md`, `docs/analysis/state-of-practice-2026-11.md` | validated 2026-11-29 (ETH paper v3 figures) |

### improve-cursor

| Reference File | Source Document(s) | Status |
|----------------|--------------------|--------|
| `references/automation-migration-guide.md` | `docs/cursor/hooks/hooks-guide.md`, `docs/cursor/skills/agent-skills-guide.md`, `docs/cursor/rules/rules.md` | Cursor facts validated 2026-11-29; research sources not re-checked |
| `references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md`, `docs/general-llm/research-context-rot-and-management.md`, `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/Evaluating-AGENTS-paper.md` | Cursor facts validated 2026-11-29; research sources not re-checked |
| `references/cursor-rules-system.md` | `docs/cursor/rules/rules.md`, `docs/cursor/best-practices/agent-best-practices.md` | validated 2026-11-29 (`.mdc` required, 500-line guidance, nested `AGENTS.md`) |
| `references/evaluation-criteria.md` | `docs/cursor/rules/rules.md` | validated 2026-11-29 |
| `references/improvement-card-template.md` | `docs/cursor/rules/rules.md` | validated 2026-11-29 |
| `references/progressive-disclosure-guide.md` | `docs/cursor/rules/rules.md`, `docs/general-llm/a-guide-to-agents.md` | validated 2026-11-29 |
| `references/validation-criteria.md` | `docs/cursor/rules/rules.md` | validated 2026-11-29 |
| `references/what-not-to-include.md` | `docs/general-llm/Evaluating-AGENTS-paper.md`, `docs/general-llm/a-guide-to-agents.md`, `docs/cursor/rules/rules.md`, `docs/analysis/state-of-practice-2026-10.md`, `docs/analysis/state-of-practice-2026-11.md` | validated 2026-11-29 (ETH paper v3 figures) |

---

## Source Doc Index

| Source Doc | Referenced By (count) |
|------------|----------------------|
| `docs/cursor/rules/rules.md` | 11 |
| `docs/cursor/best-practices/agent-best-practices.md` | 2 |
| `docs/cursor/hooks/hooks-guide.md` | 1 |
| `docs/cursor/skills/agent-skills-guide.md` | 1 |
| `docs/general-llm/a-guide-to-agents.md` | 6 |
| `docs/general-llm/Evaluating-AGENTS-paper.md` | 4 |
| `docs/general-llm/research-context-engineering-comprehensive.md` | 2 |
| `docs/general-llm/research-context-rot-and-management.md` | 2 |
| `docs/analysis/state-of-practice-2026-10.md` | 2 |
| `docs/analysis/state-of-practice-2026-11.md` | 2 |
