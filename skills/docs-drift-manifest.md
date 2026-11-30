# Docs Drift Manifest — Standalone Skills

Centralized registry of all reference file → source doc mappings for drift detection
across all skills in the `skills/` standalone distribution.
Updated: 2026-11-29

> **2026-11-29 — sources re-synced again.** `docs/` was refreshed from the 2026-10-11 currency audit
> and the vendor mirrors were re-fetched (ADR-0018). Line-range citations whose passage only moved
> now cite the section heading. Rows marked `drifted (2026-11-29)` cite a source that changed since
> the reference was written; their content has not been re-verified.

## Contents

1. [How to Use](#how-to-use)
2. [Reference File Registry](#reference-file-registry)
3. [Source Doc Index](#source-doc-index)

## How to Use

The `docs-drift-checker` agent reads this manifest and verifies that each reference file's
attributed source docs still exist and that the cited line ranges contain content consistent
with the reference file's claims. Run via the `quality-gate` skill (Phase 3: Docs Drift)
or manually.

---

## Reference File Registry

| Reference File | Source Docs | Status |
|----------------|-------------|--------|
| `init-agents/references/codebase-analyzer.md` | `plugins/agents-initializer/agents/codebase-analyzer.md` | baseline |
| `init-agents/references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md` | AGENTS.md-only — hook phrasing replaced with "rely on tooling enforcement" (XC-11/#115); drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed |
| `init-agents/references/progressive-disclosure-guide.md` | `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | AGENTS.md-only — CLAUDE.md-specific hierarchy section removed, claudeMdExcludes block removed, .claude/rules/ row removed from hierarchy table (XC-11/#115); drifted (2026-11-29): `a-guide-to-agents.md`, `research-context-engineering-comprehensive.md` changed |
| `init-agents/references/scope-detector.md` | `plugins/agents-initializer/agents/scope-detector.md` | baseline |
| `init-agents/references/validation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md` (lines 23-59) | AGENTS.md-only — CLAUDE.md-specific rows deleted, hook phrasing replaced with "rely on tooling enforcement", obsolete cross-skill source ref removed (XC-11/#115) |
| `init-agents/references/what-not-to-include.md` | `docs/general-llm/research-context-engineering-comprehensive.md` (§ Confidence Assessment), `docs/general-llm/Evaluating-AGENTS-paper.md` (abstract) | AGENTS.md-only — Hook row removed from exclusion table, migration table rewritten to AGENTS.md-only targets (subdirectory AGENTS.md, docs/), hooks/automate-workflow-with-hooks.md source removed (XC-11/#115); drifted (2026-11-29): `Evaluating-AGENTS-paper.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-agents/references/automation-migration-guide.md` | `.claude/PRPs/prds/completed/context-aware-improve-optimization.prd.md`, `docs/analysis/analysis-skill-authoring-best-practices.md`, `docs/analysis/analysis-how-claude-remembers-a-project.md`, `docs/general-llm/research-context-engineering-comprehensive.md` | AGENTS.md-only — hook/subagent rows removed; Claude-aware variant lives in plugin distribution per ADR-0006; drifted (2026-11-29): `analysis-how-claude-remembers-a-project.md`, `analysis-skill-authoring-best-practices.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-agents/references/codebase-analyzer.md` | `plugins/agents-initializer/agents/codebase-analyzer.md` | baseline |
| `improve-agents/references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md` | baseline; drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed |
| `improve-agents/references/evaluation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md`, `docs/general-llm/research-context-engineering-comprehensive.md` | AGENTS.md-only automation signals; hook/subagent candidates replaced with subdirectory AGENTS.md; Claude-aware variant lives in plugin distribution per ADR-0006; drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed |
| `improve-agents/references/file-evaluator.md` | `plugins/agents-initializer/agents/file-evaluator.md` | AGENTS.md-only: removes `.claude/rules/` from file search, replaces hook/subagent automation indicators with subdirectory AGENTS.md; Claude-aware variant lives in plugin distribution per ADR-0006 |
| `improve-agents/references/progressive-disclosure-guide.md` | `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | baseline; drifted (2026-11-29): `a-guide-to-agents.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-agents/references/validation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md` (lines 23-59) | CLAUDE.md-specific structural checks replaced with AGENTS.md-only checks (subdirectory AGENTS.md, domain docs); Claude-aware variant lives in plugin distribution per ADR-0006 |
| `improve-agents/references/what-not-to-include.md` | `docs/general-llm/research-context-engineering-comprehensive.md` (§ Confidence Assessment), `docs/general-llm/Evaluating-AGENTS-paper.md` (abstract) | hook-enforced behaviors row replaced with tooling-enforced; exclusion actions table de-duplicated and updated for AGENTS.md mechanisms; Claude-aware variant lives in plugin distribution per ADR-0006; drifted (2026-11-29): `Evaluating-AGENTS-paper.md`, `research-context-engineering-comprehensive.md` changed |
| `create-skill/references/artifact-analyzer.md` | self-contained — stripped to generic SKILL.md inventory using open Agent Skills standard; no external source dependency | updated (#116) |
| `create-skill/references/behavioral-guidelines.md` | self-contained — no external source documents; all content is inline with ✅/❌ examples | baseline |
| `create-skill/references/artifact-format-routing.md` | `docs/adr/0007-skill-body-semantic-tag-convention.md` (superseded by `docs/adr/0019-plugin-component-bodies-are-plain-markdown.md`), `docs/html-structure/thariq-html-effectiveness.md` (currency: could not verify) | registered 2026-11-29 |
| `create-skill/references/prompt-engineering-strategies.md` | `docs/general-llm/prompt-engineering-guide.md` (§ Cost constraints and optimization), `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | baseline; re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `create-skill/references/skill-authoring-guide.md` | `docs/shared/skills-standard/agentskills-specification.md`, `docs/shared/skills-standard/agentskills-best-practices.md`, `docs/shared/skill-authoring-best-practices.md`, `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | baseline; re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `create-skill/references/skill-format-reference.md` | `docs/shared/skills-standard/agentskills-specification.md` | updated (#116); re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `create-skill/references/skill-validation-criteria.md` | `docs/shared/skills-standard/agentskills-specification.md`, `docs/shared/skill-authoring-best-practices.md`, `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | updated (#116); re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `improve-skill/references/artifact-analyzer.md` | self-contained — stripped to generic SKILL.md inventory using open Agent Skills standard; no external source dependency | updated (#116) |
| `improve-skill/references/behavioral-guidelines.md` | self-contained — no external source documents; all content is inline with ✅/❌ examples | baseline |
| `improve-skill/references/prompt-engineering-strategies.md` | `docs/general-llm/prompt-engineering-guide.md` (§ Cost constraints and optimization), `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | baseline; re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `improve-skill/references/skill-authoring-guide.md` | `docs/shared/skills-standard/agentskills-specification.md`, `docs/shared/skills-standard/agentskills-best-practices.md`, `docs/shared/skill-authoring-best-practices.md`, `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | baseline; re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `improve-skill/references/skill-evaluation-criteria.md` | `docs/shared/skill-authoring-best-practices.md`, `docs/general-llm/Evaluating-AGENTS-paper.md` — plugin-doctrine bloat row removed (#116) | updated (#116); drifted (2026-11-29): `Evaluating-AGENTS-paper.md`, `skill-authoring-best-practices.md` changed |
| `improve-skill/references/skill-evaluator.md` | `plugins/agent-customizer/agents/skill-evaluator.md` | baseline |
| `improve-skill/references/skill-format-reference.md` | `docs/shared/skills-standard/agentskills-specification.md` | updated (#116); re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |
| `improve-skill/references/skill-validation-criteria.md` | `docs/shared/skills-standard/agentskills-specification.md`, `docs/shared/skill-authoring-best-practices.md`, `.github/instructions/karpathy-guidelines.instructions.md`, `docs/general-llm/persuasion-principles.md` | updated (#116); re-sourced to docs/shared 2026-11-29 (ADR-0006); Claude-only content removed |

---

## Source Doc Index

| Source Doc | Referenced By (count) |
|------------|----------------------|
| `.claude/PRPs/prds/completed/context-aware-improve-optimization.prd.md` | 1 |
| `.github/instructions/karpathy-guidelines.instructions.md` | 6 |
| `docs/adr/0007-skill-body-semantic-tag-convention.md` (superseded by `docs/adr/0019-plugin-component-bodies-are-plain-markdown.md`) | 1 |
| `docs/analysis/analysis-how-claude-remembers-a-project.md` | 1 |
| `docs/analysis/analysis-skill-authoring-best-practices.md` | 1 |
| `docs/general-llm/Evaluating-AGENTS-paper.md` | 3 |
| `docs/general-llm/a-guide-to-agents.md` | 2 |
| `docs/general-llm/persuasion-principles.md` | 6 |
| `docs/general-llm/prompt-engineering-guide.md` | 2 |
| `docs/general-llm/research-context-engineering-comprehensive.md` | 8 |
| `docs/html-structure/thariq-html-effectiveness.md` | 1 |
| `docs/shared/skill-authoring-best-practices.md` | 5 |
| `docs/shared/skills-standard/agentskills-best-practices.md` | 2 |
| `docs/shared/skills-standard/agentskills-specification.md` | 6 |
| `plugins/agent-customizer/agents/skill-evaluator.md` | 1 |
| `plugins/agents-initializer/agents/codebase-analyzer.md` | 2 |
| `plugins/agents-initializer/agents/file-evaluator.md` | 4 |
| `plugins/agents-initializer/agents/scope-detector.md` | 1 |
