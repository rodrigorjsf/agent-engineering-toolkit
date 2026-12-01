# Docs Drift Manifest — agents-initializer

Centralized registry of all reference file → source doc mappings for drift detection.
Updated: 2026-11-29

## How to Use

The `docs-drift-checker` agent reads this manifest and verifies that each reference file's
attributed source docs still exist and that the cited line ranges contain content consistent
with the reference file's claims. Run via the `quality-gate` skill (Phase 3: Docs Drift)
or manually.

---

## Reference File Registry

| Reference File | Source Docs | Status |
|----------------|-------------|--------|
| `init-claude/references/claude-rules-system.md` | `docs/claude-code/memory/how-claude-remembers-a-project.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | XC-2 trim; drifted (2026-11-29): `how-claude-remembers-a-project.md`, `research-context-engineering-comprehensive.md` changed |
| `init-claude/references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md` | XC-2 trim; drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed |
| `init-claude/references/progressive-disclosure-guide.md` | `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | XC-2 trim; drifted (2026-11-29): `a-guide-to-agents.md`, `research-context-engineering-comprehensive.md` changed |
| `init-claude/references/validation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md` | XC-2 trim; drifted (2026-12-01): `file-evaluator.md` rewritten around platform facts, no hard limits |
| `init-claude/references/what-not-to-include.md` | `docs/general-llm/research-context-engineering-comprehensive.md` (§ Confidence Assessment), `docs/general-llm/Evaluating-AGENTS-paper.md` (abstract, inline citations) | XC-2 trim; drifted (2026-11-29): `Evaluating-AGENTS-paper.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-claude/references/automation-mechanism-comparison.md` | `.claude/PRPs/prds/completed/context-aware-improve-optimization.prd.md`, `docs/analysis/analysis-automate-workflow-with-hooks.md`, `docs/analysis/analysis-skill-authoring-best-practices.md`, `docs/analysis/analysis-how-claude-remembers-a-project.md` | XC-2 split (was automation-migration-guide.md); drifted (2026-11-29): `analysis-automate-workflow-with-hooks.md`, `analysis-how-claude-remembers-a-project.md`, `analysis-skill-authoring-best-practices.md` changed |
| `improve-claude/references/automation-token-impact.md` | `.claude/PRPs/prds/completed/context-aware-improve-optimization.prd.md`, `docs/analysis/analysis-evaluating-agents-paper.md`, `docs/general-llm/research-context-engineering-comprehensive.md` | XC-2 split (was automation-migration-guide.md); load only when Phase 1 returns automation candidates; drifted (2026-11-29): `analysis-evaluating-agents-paper.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-claude/references/claude-rules-system.md` | `docs/claude-code/memory/how-claude-remembers-a-project.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | XC-2 trim; drifted (2026-11-29): `how-claude-remembers-a-project.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-claude/references/context-optimization.md` | `docs/general-llm/research-context-engineering-comprehensive.md` | XC-2 trim; drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed |
| `improve-claude/references/evaluation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md`, `docs/general-llm/research-context-engineering-comprehensive.md` | XC-2 trim; drifted (2026-11-29): `research-context-engineering-comprehensive.md` changed; drifted (2026-12-01): `file-evaluator.md` rewritten around platform facts, no hard limits |
| `improve-claude/references/improvement-card-template.md` | `plugins/agents-initializer/skills/improve-claude/SKILL.md` (extracted Phase 5) | XC-2 added |
| `improve-claude/references/progressive-disclosure-guide.md` | `docs/general-llm/a-guide-to-agents.md`, `docs/general-llm/research-context-engineering-comprehensive.md` (inline citations) | XC-2 trim; drifted (2026-11-29): `a-guide-to-agents.md`, `research-context-engineering-comprehensive.md` changed |
| `improve-claude/references/validation-criteria.md` | `plugins/agents-initializer/agents/file-evaluator.md` | XC-2 trim; drifted (2026-12-01): `file-evaluator.md` rewritten around platform facts, no hard limits |
| `improve-claude/references/what-not-to-include.md` | `docs/general-llm/research-context-engineering-comprehensive.md` (§ Confidence Assessment), `docs/general-llm/Evaluating-AGENTS-paper.md` (abstract, inline citations) | XC-2 trim; drifted (2026-11-29): `Evaluating-AGENTS-paper.md`, `research-context-engineering-comprehensive.md` changed |

---

## Source Doc Index

| Source Doc | Referenced By (count) |
|------------|----------------------|
| `.claude/PRPs/prds/completed/context-aware-improve-optimization.prd.md` | 2 |
| `docs/analysis/analysis-automate-workflow-with-hooks.md` | 1 |
| `docs/analysis/analysis-evaluating-agents-paper.md` | 1 |
| `docs/analysis/analysis-how-claude-remembers-a-project.md` | 1 |
| `docs/analysis/analysis-skill-authoring-best-practices.md` | 1 |
| `docs/claude-code/memory/how-claude-remembers-a-project.md` | 2 |
| `docs/general-llm/Evaluating-AGENTS-paper.md` | 2 |
| `docs/general-llm/a-guide-to-agents.md` | 2 |
| `docs/general-llm/research-context-engineering-comprehensive.md` | 10 |
| `plugins/agents-initializer/agents/file-evaluator.md` | 3 |
| `plugins/agents-initializer/skills/improve-claude/SKILL.md` | 1 |
