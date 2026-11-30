---
name: cursor-customizer-quality-gate
description: "Performs a complete quality gate analysis of the cursor-customizer plugin. Validates all artifacts against documented Cursor-platform conventions, checks intra-plugin shared-copy parity, runs docs drift detection, executes red-green test scenarios, and generates a structured findings report compatible with /prp-core:prp-prd when issues are found."
---

# Cursor-Customizer Quality Gate Analysis

Perform a complete quality gate of the cursor-customizer plugin. This meta-skill validates every
artifact against documented Cursor-platform conventions, verifies intra-plugin shared-copy
consistency, detects docs drift via the plugin's own `docs-drift-checker` subagent, and runs
the test scenarios against the real skills.

**Scope:** `plugins/cursor-customizer/` — 8 SKILL.md files, 6 Cursor-native subagent files,
30+ reference files, 8 template directories, plugin manifest, and the docs drift manifest.

**Convention sources:**
`.claude/rules/cursor-plugin-skills.md`, `.claude/rules/reference-files.md`,
`plugins/cursor-customizer/CONVENTIONS.md`, `docs/adr/0001-cursor-distribution-rules-first.md`,
`docs/adr/0002-product-strict-research-foundation.md`,
`docs/adr/0003-cursor-skills-default-path.md`.

**Test scenarios:** `.claude/PRPs/tests/scenarios/cursor/` — `create-simple-artifact.md`,
`create-complex-artifact.md`, `improve-bloated-artifact.md`, `improve-reasonable-artifact.md`
(four families × four artifact types each, in the dialect Cursor accepts).

**Report output:** `.specs/reports/cursor-customizer-quality-gate-[YYYY-MM-DD]-findings.md`
(only generated when issues are found).

---

## Phase 1: Static Artifact Inspection

Read `.claude/skills/cursor-customizer-quality-gate/agents/artifact-inspector.md`. Skip the YAML
frontmatter block (the content between the first and second `---` delimiters) — it is documentation
metadata only. Pass the remaining content as the task to a general-purpose agent via the Task tool.

**Wait for completion.** Collect structured output as `artifact_report`, which contains:
- Compliance matrix per category (Plugin SKILL.md × 8, Cursor Subagents × 6, Reference Files,
  Templates × 8 dirs, Plugin Manifest, Drift Manifest)
- Violation list: file path, rule violated, rule source, severity (CRITICAL/MAJOR/MINOR), evidence

---

## Phase 2: Intra-Plugin Shared-Copy Parity

Read `.claude/skills/cursor-customizer-quality-gate/agents/parity-checker.md`. Skip the YAML
frontmatter block. Pass the remaining content as the task to a general-purpose agent via the Task tool.

**Wait for completion.** Collect structured output as `parity_report`, which contains:
- Parity matrix: 19 shared file groups with MATCH/MISMATCH status
- Divergence list: file pair, nature of difference, diff excerpt

---

## Phase 3: Docs Drift Detection

Delegate to the existing `docs-drift-checker` subagent registered in the cursor-customizer plugin:
`plugins/cursor-customizer/agents/docs-drift-checker.md`.

The subagent's frontmatter is Cursor-native and forbids spawning other agents. Skip the YAML
frontmatter block. Pass the remaining content as the task to a general-purpose agent via the
Task tool, with this appended instruction:

> **Manifest to check:** Read `plugins/cursor-customizer/docs-drift-manifest.md` and verify all
> source documents and section attributions it cites for every reference file under
> `plugins/cursor-customizer/skills/*/references/`.

**Wait for completion.** Collect structured output as `drift_report`, which contains:
- Per-row drift status: `{reference_file, source_doc, cited_range, drift_status, evidence}`
- Inventory audit: any `UNREGISTERED` or `MISSING_FILE` entries
- Overall status: `CLEAN` or `DRIFT_DETECTED`

---

## Phase 4: Executed Scenario Runs

Run every cell of the scenarios below with the procedure in `.claude/PRPs/tests/executed-runs.md`, section "Cursor plugins": `scripts/scenario_run.py run --harness cursor --plugin plugins/cursor-customizer` executes the skill in the real Cursor agent harness against the Cursor-dialect fixtures with scripted answers, and the blind Opus judge scores the output with `.claude/PRPs/tests/rubric.md`. Do not read the skills and reason about whether they would pass.

| Scenario | Scenario Path | Cells |
|----------|---------------|-------|
| S5-cursor | `.claude/PRPs/tests/scenarios/cursor/create-simple-artifact.md` | `create-skill`, `create-hook`, `create-rule`, `create-subagent` |
| S6-cursor | `.claude/PRPs/tests/scenarios/cursor/create-complex-artifact.md` | `create-skill`, `create-hook`, `create-rule`, `create-subagent` |
| S7-cursor | `.claude/PRPs/tests/scenarios/cursor/improve-bloated-artifact.md` | `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` |
| S8-cursor | `.claude/PRPs/tests/scenarios/cursor/improve-reasonable-artifact.md` | `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` |

A cell that the scenario's `Cells` table marks `NOT RUN` is reported `NOT RUN` with the reason written there, and is never counted as passed. Every create cell is in that state until a project fixture exists.

The cells are independent, so run them one after another or side by side. Mark each cell GREEN or RED as "Using a run as a gate" in the procedure says. Collect the outcome of each scenario as `scenario_reports[1..4]`, each with the cells, their verdicts, the failing items and the path of each `score.json`.

---

## Phase 5: Findings Synthesis

Aggregate all outputs from Phases 1–4.

Read `.claude/skills/cursor-customizer-quality-gate/references/quality-gate-criteria.md` Sections
`## Plugin SKILL.md Checks`, `## Cursor Subagent Checks`, `## Reference File Checks`,
`## Template File Checks`, `## Intra-Plugin Parity Checks`, `## Docs Drift Checks`,
`## Red-Green Scenario Checks`, `## Plugin Manifest Checks`, and
`## Known-Accepted Exceptions`. Cross-reference those category headings against Phase 1–4 results
to confirm full coverage. Apply the documented known-accepted exceptions before classifying
findings — those exceptions must NOT appear as violations in the final report.

Compute and display the **Quality Gate Dashboard**:

```
Quality Gate Dashboard — cursor-customizer [DATE]
═══════════════════════════════════════════════════════════
Category                         Checks  Passed  Failed  Status
─────────────────────────────────────────────────────────────
Static Artifact Compliance          [N]    [N]     [N]   [PASS/FAIL]
Intra-Plugin Parity                  19    [N]     [N]   [PASS/FAIL]
Docs Drift                          [N]    [N]     [N]   [PASS/FAIL]
Red-Green Scenario Coverage          16    [N]     [N]   [PASS/FAIL]
Plugin Manifest                       3    [N]     [N]   [PASS/FAIL]
─────────────────────────────────────────────────────────────
OVERALL                             [N]    [N]     [N]   [PASS/FAIL]
═══════════════════════════════════════════════════════════
```

**If all checks pass:**
> Quality Gate PASSED — All [N] checks passed. All artifacts comply with documented
> cursor-customizer conventions and all test scenarios evaluate as GREEN.

**Stop here. Do NOT write any report file.**

**If any checks fail:** generate
`.specs/reports/cursor-customizer-quality-gate-[YYYY-MM-DD]-findings.md`.

Read the `## Report Template` section from the criteria reference for the exact document structure.

For each finding, document: Artifact, Rule Violated, Rule Source, Current State, Expected State,
Impact, Proposed Fix. Group findings into Improvement Areas. Close with a PRD Brief section
pre-formatted for `/prp-core:prp-prd`.

After writing the file, report:
> Quality Gate FAILED — [N] finding(s) across [N] category(ies).
> Findings report: `.specs/reports/cursor-customizer-quality-gate-[DATE]-findings.md`
> Next step: Run `/prp-core:prp-prd` with this findings file to create a remediation PRD.

---

## Regression Checkpoint

Before declaring the gate complete, confirm the following against
`docs/compliance/regression-prevention-workflow.md` (where applicable):

1. **Drift manifest current** — if any cursor-customizer reference file was modified during this
   session, verify its row in `plugins/cursor-customizer/docs-drift-manifest.md` still reflects
   the correct source path and cited section/range.
2. **Parity families intact** — if any shared-copy reference or template was changed, verify all
   copies in the parity family remain in sync per the parity matrix in Phase 2.
3. **Cursor frontmatter posture intact** (plugin policy, narrower than the platform) — every file in `plugins/cursor-customizer/agents/`
   still uses Cursor-native frontmatter exclusively (`name`, `description`, `model: inherit`,
   `readonly: true`); none has been promoted to include `tools:`, `maxTurns:`, or `paths:`.
4. **No Claude-Code contamination** — no slice-authored cursor-customizer artifact contains
   banned tokens (see `## Product-Strict Textual Compliance` in the criteria reference), with
   the documented known-accepted exceptions applied.

If any item above is unresolved, file a follow-up issue before merging.
