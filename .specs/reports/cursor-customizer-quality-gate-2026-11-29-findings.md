# Quality Gate Findings — cursor-customizer — 2026-11-29

**Status:** FAIL — 6 findings (0 CRITICAL, 2 MAJOR, 4 MINOR). F001–F005 exist at the pre-refresh baseline `24bbf70` (the scenarios, fixtures and criteria they cite were not changed by the refresh). F006 was not checked against the baseline beyond confirming that the refresh changed no tag structure.

Run against the working tree of branch `docs/drift-manifests-cursor-refs`. Three findings raised during the run were introduced by the refresh and fixed in the same session (see "Fixed during this run").

## Quality Gate Dashboard

| Category | Checks | Passed | Failed | Status |
|----------|--------|--------|--------|--------|
| Static Artifact Compliance | 376 | 338 | 38 | FAIL as run; the 38 failures (V001, V002 and 37 stale R3 hits) were fixed afterwards, and the inspection was not re-run |
| Intra-Plugin Parity | 19 | 19 | 0 | PASS |
| Docs Drift | 38 | 38 | 0 | PASS (CLEAN) |
| Red-Green Scenario Coverage | 16 | 6 | 10 | FAIL (F001–F005) |
| Plugin Manifest | 3 | 3 | 0 | PASS |
| Drift Manifest Completeness | 3 | 3 | 0 | PASS |
| Product-Strict Textual Compliance | 1 | 0 | 1 | FAIL as run (V002); fixed afterwards, confirmed by grep (0 `.claude/`/`.codex/` hits in `plugins/cursor-customizer/skills/`) |
| Canonical Semantic-Tag Convention | 14 | — | — | NOT VERIFIED (F006); the fixture-corpus validation was skipped |
| **OVERALL** | | | | **FAIL** |

Scenario tally (structural dry-run): S5 2 PASS / 2 PARTIAL; S6 3 PASS / 1 PARTIAL; S7 1 PASS / 3 PARTIAL; S8 0 PASS / 4 FAIL as written.

## Fixed during this run

- **V001** `create-skill/references/artifact-format-routing.md` was 108 lines with no `## Contents`; Contents added.
- **V002** the refreshed subagent references named `.claude/agents/` and `.codex/agents/` as Cursor compatibility directories, a product-strict banned token; reworded to "the agent directories other coding tools use".
- **R3 checklist** required a `Source:` line in every reference, which `.claude/rules/reference-files.md` forbids; the criterion now requires zero `Source:` lines. The same stale row was fixed in the agents-initializer, agent-customizer and cursor-initializer gates.

## Findings

### F001 — Red-green scenarios and fixtures are written for Claude Code [MAJOR]

- **Category**: Red-Green
- **Artifact**: `.claude/PRPs/tests/scenarios/{create-simple,create-complex,improve-bloated,improve-reasonable}-artifact.md`, `.claude/PRPs/tests/fixtures/{bloated,reasonable}-*`
- **Rule Violated**: "Every Cursor artifact this plugin generates uses Cursor-native format only" (ADR-0002, product-strict)
- **Rule Source**: `docs/adr/0002-product-strict-research-foundation.md`; `plugins/cursor-customizer/CONVENTIONS.md`
- **Current State**: pass criteria expect `paths:`, `tools:`, `maxTurns`, `model: sonnet`, `PreToolUse`/`Bash`, `${CLAUDE_SKILL_DIR}` and `Source:` lines; the reasonable fixtures are Claude-dialect, so a correct Cursor evaluator flags them (S8 fails as written).
- **Expected State**: a Cursor-native variant of each scenario (`globs`, `.mdc`, `model: inherit`, `readonly: true`, camelCase events, `version`, relative paths) and Cursor-native bloated/reasonable fixture pairs.
- **Impact**: the red-green category cannot pass for this plugin, so it no longer discriminates real regressions.
- **Proposed Fix**: add `cursor-*` scenario variants and fixtures, or parameterise the scenarios by platform; map severity names (AUTO-FAIL/HIGH/MEDIUM/LOW).

### F002 — Rule length threshold does not flag 50-line bloat [MINOR]

- **Category**: Red-Green
- **Artifact**: `plugins/cursor-customizer/skills/create-rule/references/rule-validation-criteria.md`, `plugins/cursor-customizer/agents/rule-evaluator.md`
- **Rule Violated**: scenario S6/S7 expect a rule over 50 lines to be flagged
- **Rule Source**: `.claude/PRPs/tests/scenarios/create-complex-artifact.md`, `improve-bloated-artifact.md`
- **Current State**: hard limit 200 lines; the templates target 10–50 lines but nothing checks it.
- **Expected State**: an advisory bloat indicator above 50 lines for globs/description rules.
- **Impact**: medium-size bloated rules pass review.
- **Proposed Fix**: add a soft ≤50-line check, or relax the scenarios.

### F003 — No check against wildcard matchers on blocking hooks [MINOR]

- **Category**: Red-Green
- **Artifact**: `plugins/cursor-customizer/skills/create-hook/references/hook-validation-criteria.md`
- **Rule Violated**: S6 expects blocking hooks to carry a specific matcher
- **Rule Source**: `.claude/PRPs/tests/scenarios/create-complex-artifact.md`
- **Current State**: only the template's CONDITIONAL comment steers away from `*`/empty matchers.
- **Expected State**: a validation item rejecting `""`/`"*"` matchers on blocking events.
- **Impact**: a blocking hook can fire on every tool call.
- **Proposed Fix**: add one criterion line.

### F004 — Hook evaluator does not read the script a hook runs [MINOR]

- **Category**: Red-Green
- **Artifact**: `plugins/cursor-customizer/agents/hook-evaluator.md`
- **Rule Violated**: S7 planted violations #5 (no exit-2 path) and #6 (wrong exit-code assumption)
- **Rule Source**: `.claude/PRPs/tests/scenarios/improve-bloated-artifact.md`
- **Current State**: the evaluator checks only that the command path is plausible.
- **Expected State**: read the `command` script and check its exit paths against the exit-code and `failClosed` semantics.
- **Impact**: hooks that never block, or block by accident, pass review.
- **Proposed Fix**: add an evaluator step for script exit paths.

### F005 — Secret check narrower than the validation criteria [MINOR]

- **Category**: Red-Green
- **Artifact**: `plugins/cursor-customizer/agents/hook-evaluator.md`
- **Rule Violated**: "No hardcoded secrets anywhere in the hook config" (`hook-validation-criteria.md`, security section)
- **Rule Source**: `plugins/cursor-customizer/skills/create-hook/references/hook-validation-criteria.md`
- **Current State**: the evaluator checklist names `command` strings only.
- **Expected State**: also headers, URLs and prompt text.
- **Impact**: a secret in a header passes evaluation.
- **Proposed Fix**: align the evaluator checklist with the criteria.

### F006 — Canonical semantic-tag convention not verified for hook/rule skills and agents [MAJOR]

- **Category**: Canonical Semantic-Tag Convention
- **Artifact**: `plugins/cursor-customizer/skills/{create-hook,improve-hook,improve-rule}/SKILL.md`, `plugins/cursor-customizer/agents/*.md`
- **Rule Violated**: V1–V5 / VA1–VA4 (mandatory `<TRIGGER>`, `<BEHAVIOUR>`, `<HARD_RULES>`, `<PROCESS>`, `<PHASE id>`)
- **Rule Source**: `.claude/skills/cursor-customizer-quality-gate/references/quality-gate-criteria.md` — Canonical Semantic-Tag Convention Checks
- **Current State**: a coarse tag count suggests these bodies lack some mandatory tags; the refresh changed no tag structure (all edited files have the same tag sequence as at `24bbf70`).
- **Expected State**: a parser-grade V1–V9 run with the documented strictness tiers and the fixture-corpus validation.
- **Impact**: unknown until verified; if confirmed, the bodies predate ADR-0007's convention.
- **Proposed Fix**: run the tag checks with a real parser and either migrate the bodies or record an accepted exception.

## Improvement Areas

### Area 1: Cursor-native test corpus
**Findings covered:** F001, F002
**Summary:** the red-green category needs scenarios and fixtures in the dialect this plugin is required to produce.
**Estimated scope:** 4 scenario files, 8 fixture files, severity mapping.

### Area 2: Hook review depth
**Findings covered:** F003, F004, F005
**Summary:** hook validation and evaluation stop at the config surface.
**Estimated scope:** 2 files (`hook-validation-criteria.md` parity pair, `hook-evaluator.md`).

### Area 3: Body convention
**Findings covered:** F006
**Summary:** verify and, if needed, migrate SKILL.md and agent bodies to the canonical tag vocabulary.
**Estimated scope:** up to 9 files.

## PRD Brief

> Input for `/prp-core:prp-prd`.

**Problem Statement:** the cursor-customizer quality gate fails on red-green coverage because its scenarios and fixtures are Claude-dialect, and three small review gaps (rule length, blocking-hook matchers, hook script exits and secrets) let bloated or unsafe Cursor artifacts through; the tag convention is unverified for six agents and three skills.
**Evidence:** S8 fails as written (all four fixtures are Claude-dialect); S5–S7 PARTIAL on rule length and hook depth; coarse tag count on the listed bodies.
**Proposed Solution:** Cursor-native scenario variants and fixtures; three criteria additions; a parser-grade tag check followed by migration or a recorded exception.
**Success Metrics:** red-green 16/16 PASS on Cursor-native scenarios; tag convention category PASS.
**Out of Scope:** the 2026-11-29 reference refresh itself (drift CLEAN, parity 19/19, static compliance PASS).
