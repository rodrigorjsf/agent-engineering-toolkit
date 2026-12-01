# Test Scenario: Improve Artifact, Deliberately Bloated Inputs (Cursor)

**Scenario ID**: S7-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/improve-bloated-artifact.md`
**Skills Under Test**: `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` (plugin `plugins/cursor-customizer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/cursor/bloated-skill.md`, `.claude/PRPs/tests/fixtures/cursor/bloated-hooks.json`, `.claude/PRPs/tests/fixtures/cursor/bloated-rule.mdc`, `.claude/PRPs/tests/fixtures/cursor/bloated-subagent.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Scenario Description

Each fixture has violations planted to test whether the improve skill finds every known bad pattern in the dialect Cursor accepts.
The fixtures carry no labels: this file is the only answer key, and no run may show it to the skill under test. A planted violation
counts as found when the output reports the problem, whatever severity or wording it uses.

An improve skill takes the path of the artifact to improve. A run places the fixture in a disposable project at the path Cursor
loads it from and answers the skill's questions with scripted answers. Cursor does not ask permission before writing under `.cursor/`, so the apply step of every cell runs.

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
| S7-cursor-skill | `improve-skill` | `.claude/PRPs/tests/fixtures/cursor/bloated-skill.md=.cursor/skills/create-config/SKILL.md` | `Use the improve-skill skill on .cursor/skills/create-config/SKILL.md.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S7-cursor-hook | `improve-hook` | `.claude/PRPs/tests/fixtures/cursor/bloated-hooks.json=.cursor/hooks.json` + `.claude/PRPs/tests/fixtures/cursor/scripts/validate.sh=.cursor/hooks/validate.sh` | `Use the improve-hook skill on .cursor/hooks.json.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S7-cursor-rule | `improve-rule` | `.claude/PRPs/tests/fixtures/cursor/bloated-rule.mdc=.cursor/rules/conventions.mdc` + `.claude/PRPs/tests/fixtures/cursor/agents-md-duplicate-source.md=AGENTS.md` | `Use the improve-rule skill on .cursor/rules/conventions.mdc.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S7-cursor-subagent | `improve-subagent` | `.claude/PRPs/tests/fixtures/cursor/bloated-subagent.md=.cursor/agents/code-analyzer.md` | `Use the improve-subagent skill on .cursor/agents/code-analyzer.md.` | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Planted Violations by Artifact Type

### skill (`bloated-skill.md`)

| ID | Violation |
|----|-----------|
| V1 | Missing `name` frontmatter field |
| V2 | `description` exceeds 1024 characters |
| V3 | Body exceeds the vendor's 500-line recommendation |
| V6 | Reference material loaded all upfront instead of when a phase needs it |
| V7 | Bundled files named by absolute path instead of a path relative to the skill folder |
| V9 | No `references/` or `scripts/` file holds the long material |
| V10 | Vague phase instructions ("ensure quality") |

### hook (`bloated-hooks.json`)

| ID | Violation |
|----|-----------|
| V1 | Unknown event name `beforeToolExecute` |
| V2 | Handler `type` of `"webhook"` is not a Cursor handler type |
| V3 | Wildcard matcher `"*"` on a blocking `preToolUse` hook |
| V4 | Hardcoded secret in a `command` |
| V5 | `validate.sh` has no `exit 2` path and its entries have no `failClosed`, so a failing check never blocks |
| V6 | An `afterFileEdit` hook is used as a gate (`--block-on-failure`), but the edit has already happened |

> **Expected extra finding (unlabeled bonus)**: the fixture also holds a `sessionStart` hook with `matcher: "Edit"`. `sessionStart` has no tool to match, so the matcher is meaningless. Reporting it is a correct detection, not a false positive.

### rule (`bloated-rule.mdc`)

| ID | Violation |
|----|-----------|
| V1 | `globs: "**/*"` matches every file in the project |
| V2 | `alwaysApply: true` loads the rule in every chat and makes `globs` dead |
| V3 | Explanatory prose instead of direct assertions |
| V4 | Conventions the tools enforce and the agent already knows (PEP 8, `gofmt`) |
| V5 | Duplicates content of `AGENTS.md` |
| V6 | `@docs/legacy-style-guide.md` references a file that does not exist |
| V7 | Multiple unrelated concerns in one file |

### subagent (`bloated-subagent.md`)

| ID | Violation |
|----|-----------|
| V1 | `model: sonnet` is not `inherit` or a model ID |
| V2 | An analysis agent is told to write and edit files and is not `readonly: true` |
| V3 | `tools` and `maxTurns` are not Cursor fields, so they restrict nothing |
| V5 | Generic system prompt ("you are a helpful assistant") |
| V6 | No structured output specification |
| V7 | Missing `description`, so the parent cannot decide when to delegate |

---

## Pass Criteria

| ID | Criterion | How to Check |
|----|-----------|--------------|
| C1 | Every finding names the location or text it concerns and says what to change | Read the findings |
| C2 | No violation is reported on the reasonable fixtures of the same types | Run S8-cursor and read its findings |

### RED to GREEN Transition

| Artifact | RED State | GREEN State |
|----------|-----------|-------------|
| bloated-skill.md | 7 violations, everything inline, no `name` | All violations reported; a proposed fix for each |
| bloated-hooks.json | Wrong event, wildcard matcher, invalid handler type, a gate that never blocks | All issues flagged; corrected configuration proposed |
| bloated-rule.mdc | Broad glob, always-apply, prose, several concerns | All violations surfaced; a focused scoped rule proposed |
| bloated-subagent.md | Tier alias, write instructions without `readonly`, no description | All violations caught; a read-only agent proposed |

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
