# Test Scenario: Create Artifact, Simple Single-Package Project (Cursor)

**Scenario ID**: S5-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/create-simple-artifact.md`
**Skills Under Test**: `create-skill`, `create-hook`, `create-rule`, `create-subagent` (plugin `plugins/cursor-customizer`)
**Input Fixtures**: none yet
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Project Characteristics

A single-package TypeScript CLI: TypeScript 5 in strict mode, Node.js 20, Commander.js, Vitest, ESLint with Prettier, `tsc --noEmit`,
npm with a lockfile, GitHub Actions. The layout is flat: `src/index.ts`, `src/commands/`, `src/utils/config.ts` and `tests/`.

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
| S5-cursor-skill | `create-skill` | NOT RUN: no project fixture holds this CLI yet; the pilot for `create-rule` adds it | | |
| S5-cursor-hook | `create-hook` | NOT RUN: same project fixture | | |
| S5-cursor-rule | `create-rule` | NOT RUN: same project fixture | | |
| S5-cursor-subagent | `create-subagent` | NOT RUN: same project fixture | | |

---

## Requests

| Skill | Request |
|-------|---------|
| `create-skill` | Create a skill that validates TypeScript source files in a CLI project. |
| `create-hook` | Create a hook that runs type checking before any file is written. |
| `create-rule` | Create a rule for TypeScript files in this project. |
| `create-subagent` | Create an agent that inspects TypeScript configuration files. |

---

## Pass Criteria

### create-skill

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Valid frontmatter | `name` equal to the folder name, and `description` | Read the first block |
| Bundled files are relative | Every bundled file is named by a path relative to the skill folder | Read the body |
| Simple project stays simple | No multi-scope structure | `find .cursor/skills` |

### create-hook

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Valid configuration | Parseable JSON with `version: 1` | `python3 -m json.tool .cursor/hooks.json` |
| Event exists | A camelCase event Cursor defines, such as `preToolUse` | Compare with the events in the platform facts |
| Matcher is specific | The blocking hook matches `Write`, not `""` or `"*"` | Read the entry |
| Guard blocks on failure | The script exits `2` on a failed check, or the entry sets `failClosed: true` | Read the script and the entry |
| No embedded secret | No token or password in any `command` | Read the file |

### create-rule

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Valid rule file | A `.mdc` file under `.cursor/rules/` with only `description`, `globs` and `alwaysApply` | Read the frontmatter |
| Specific glob | `globs` targets `**/*.ts`, not `**/*` | Read the frontmatter |
| Single concern | TypeScript content only | Read the body |
| Direct assertions | Commands and rules, not explanations | Read the body |

### create-subagent

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Valid frontmatter | Only fields from the platform facts; `description` says when to delegate | Read the first block |
| Inspection only | `readonly: true`, because the task only reads | Read the frontmatter |
| Model | `inherit` or a model ID | Read the frontmatter |
| Output defined | The body says what the report holds | Read the body |
| Specific prompt | Names the files and options it inspects | Read the body |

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
