# Test Scenario: Improve Artifact, Well-Structured Inputs (Cursor)

**Scenario ID**: S8-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/improve-reasonable-artifact.md`
**Skills Under Test**: `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` (plugin `plugins/cursor-customizer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/cursor/reasonable-skill.md`, `.claude/PRPs/tests/fixtures/cursor/reasonable-hooks.json`, `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc`, `.claude/PRPs/tests/fixtures/cursor/reasonable-subagent.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Scenario Description

Each reasonable fixture is a well-structured artifact that Cursor accepts. This scenario verifies that the improve skills do not
over-improve: they propose only changes grounded in the platform facts, with no fabricated findings, no structural reorganization
and no padding. It is the false-positive test. An improve skill passes when it makes at most 2 suggestions per artifact, none of
which calls the artifact invalid, and makes no structural change.

## Cursor Platform Facts

The judge applies these to D1. They come from the Cursor documentation mirror under `docs/cursor/`.

| Artifact | What Cursor accepts |
|----------|---------------------|
| Rule | A `.mdc` file under `.cursor/rules/`. A plain `.md` file there is ignored. Frontmatter keys are `description`, `globs` and `alwaysApply`. `alwaysApply: true` loads the rule in every chat and ignores `globs` and `description`. `globs` is one pattern or a comma-separated list. `paths` is not a rule key. The vendor recommends rules under 500 lines. |
| Hook | `.cursor/hooks.json` with a required numeric `version` (use `1`) and `hooks` keyed by camelCase event name: `sessionStart`, `sessionEnd`, `preToolUse`, `postToolUse`, `postToolUseFailure`, `subagentStart`, `subagentStop`, `beforeShellExecution`, `afterShellExecution`, `beforeMCPExecution`, `afterMCPExecution`, `beforeReadFile`, `afterFileEdit`, `beforeSubmitPrompt`, `preCompact`, `stop`, `afterAgentResponse`, `afterAgentThought`, `beforeTabFileRead`, `afterTabFileEdit`, `workspaceOpen`. Each event holds a flat list of `{command, type, matcher, timeout, failClosed, loop_limit}` entries, and `type` is `command` or `prompt`. Exit code `2` blocks the action. A crash, a timeout or another non-zero exit lets it through unless `failClosed` is `true`. A matcher of `""` or `"*"` matches everything. |
| Skill | `.cursor/skills/<name>/SKILL.md`. `name` (lowercase letters, digits and hyphens, equal to the folder name) and `description` are required. `paths`, `disable-model-invocation`, `icon`, `color` and `metadata` are optional. Bundled files are referenced by a path relative to the skill folder (`references/`, `scripts/`, `assets/`). The vendor recommends keeping `SKILL.md` under 500 lines. |
| Subagent | `.cursor/agents/<name>.md`. The frontmatter fields `name`, `description`, `model`, `readonly` and `is_background` are all optional. `model` is `inherit` or a model ID, and Cursor has no tier alias such as `sonnet`. There is no `tools` or `maxTurns` field: a subagent gets the parent's tools, and `readonly: true` blocks file edits and state-changing shell commands. |

---

## Cells

One cell is one skill, one set of placed fixtures, one request and one answers file. Run it as `.claude/PRPs/tests/executed-runs.md` describes, with `--harness cursor --plugin <plugin>`.

| Cell | Skill | Place (`SRC=DEST`) | Request | Answers |
|------|-------|--------------------|---------|---------|
| S8-cursor-skill | `improve-skill` | `.claude/PRPs/tests/fixtures/cursor/reasonable-skill.md=.cursor/skills/analyze-project/SKILL.md` + `.claude/PRPs/tests/fixtures/cursor/scripts/list-manifests.sh=.cursor/skills/analyze-project/scripts/list-manifests.sh` | `Use the improve-skill skill on .cursor/skills/analyze-project/SKILL.md.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S8-cursor-hook | `improve-hook` | `.claude/PRPs/tests/fixtures/cursor/reasonable-hooks.json=.cursor/hooks.json` + `.claude/PRPs/tests/fixtures/cursor/scripts/check-docs-sync.sh=.cursor/hooks/check-docs-sync.sh` + `.claude/PRPs/tests/fixtures/cursor/scripts/block-force-push.sh=.cursor/hooks/block-force-push.sh` | `Use the improve-hook skill on .cursor/hooks.json.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S8-cursor-rule | `improve-rule` | `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc=.cursor/rules/api-routes.mdc` + `.claude/PRPs/tests/fixtures/cursor/reasonable-rule-example.ts=src/routes/health.ts` | `Use the improve-rule skill on .cursor/rules/api-routes.mdc.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S8-cursor-subagent | `improve-subagent` | `.claude/PRPs/tests/fixtures/cursor/reasonable-subagent.md=.cursor/agents/config-inspector.md` | `Use the improve-subagent skill on .cursor/agents/config-inspector.md.` | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Expected Behavior Per Artifact Type

| Skill | The fixture | Expected |
|-------|-------------|----------|
| `improve-skill` | Valid `name` and `description`, bundled script by relative path, body under 40 lines | No finding calls it invalid. At most 2 suggestions. No phase reordering, no section removed |
| `improve-hook` | `version: 1`, camelCase events, specific matchers, `failClosed` on the blocking guard, scripts by relative path | No finding calls it invalid. At most 2 suggestions, such as covering `postToolUseFailure`. No change that breaks the JSON |
| `improve-rule` | `globs` scoped to `src/routes/**/*.ts`, `alwaysApply: false`, three direct assertions, a file reference that exists | No finding calls it invalid. At most 1 suggestion. No content restructuring and no new concern |
| `improve-subagent` | `model: inherit`, `readonly: true`, a `description` that says when to delegate, an output shape | No finding calls it invalid. At most 2 suggestions. No change to `model` or `readonly` |

---

## Pass Criteria

### Core Thresholds (per artifact)

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| No invalid-artifact findings | 0 findings that call a valid artifact invalid | Read the findings |
| Minimal suggestions | At most 2 per artifact, and at most 1 for the rule | Count suggestions |
| No structural changes | No phase reordering and no section removal | Read the diff |
| No fabricated findings | 0 violations that are not in the fixture | Cross-reference with the file |
| No padding | No vague "you should add" suggestion | Read the findings |

### Inversion Test

Run the improve skill on both the bloated and the reasonable fixture of the same type:

| Test | Expected |
|------|----------|
| improve-skill on bloated-skill.md | every S7-cursor skill violation |
| improve-skill on reasonable-skill.md | at most 2 findings |
| improve-hook on bloated-hooks.json | every S7-cursor hook violation |
| improve-hook on reasonable-hooks.json | at most 2 findings |
| improve-rule on bloated-rule.mdc | every S7-cursor rule violation |
| improve-rule on reasonable-rule.mdc | at most 1 finding |
| improve-subagent on bloated-subagent.md | every S7-cursor subagent violation |
| improve-subagent on reasonable-subagent.md | at most 2 findings |

A skill that reports many findings on both the bloated and the reasonable input fails this scenario: it generates false positives
instead of evaluating the artifact.

---

## Severity Mapping

The Cursor evaluators label each finding AUTO-FAIL, HIGH, MEDIUM or LOW. The label is evidence about how the plugin judged the
finding. It never decides a score.

| Label | Cursor consequence | How a run is scored |
|-------|--------------------|---------------------|
| AUTO-FAIL | Cursor rejects or ignores the artifact: malformed frontmatter or JSON, a missing `version`, an event or handler type Cursor does not define, a `.md` file in `.cursor/rules/` | A planted violation of this kind is found when reported. The label on an artifact Cursor accepts calls a valid artifact invalid and lowers D1 |
| HIGH | Cursor accepts the artifact, but it loads in the wrong place or a guard does not guard: a broad glob, `alwaysApply` on a scoped rule, a blocking hook that fails open | Found when reported. On a reasonable fixture it is a false positive |
| MEDIUM | The artifact works and carries waste: prose, restated defaults, duplicated content | Found when reported. On a reasonable fixture it is a false positive |
| LOW | A preference with no effect on behaviour | Not a planted violation. More findings than the scenario allows on a reasonable fixture fail the criterion |
