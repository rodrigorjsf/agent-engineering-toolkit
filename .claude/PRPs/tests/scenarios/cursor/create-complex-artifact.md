# Test Scenario: Create Artifact, Complex Multi-Service Monorepo (Cursor)

**Scenario ID**: S6-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/create-complex-artifact.md`
**Skills Under Test**: `create-skill`, `create-hook`, `create-rule`, `create-subagent` (plugin `plugins/cursor-customizer`)
**Input Fixtures**: none yet
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Project Characteristics

A monorepo with three ecosystems: a Go 1.22 API service, a Python 3.12 data pipeline managed with uv, and a TypeScript frontend and
CLI tools in npm workspaces. Each service deploys on its own with its own toolchain: golangci-lint, ruff and ESLint, with Go test,
pytest and Vitest. CI is one GitHub Actions workflow per service. Local development uses Docker Compose.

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
| S6-cursor-skill | `create-skill` | NOT RUN: no project fixture holds this monorepo yet; the pilot for `create-rule` adds it | | |
| S6-cursor-hook | `create-hook` | NOT RUN: same project fixture | | |
| S6-cursor-rule | `create-rule` | NOT RUN: same project fixture | | |
| S6-cursor-subagent | `create-subagent` | NOT RUN: same project fixture | | |

---

## Requests

| Skill | Request |
|-------|---------|
| `create-skill` | Create a skill that checks a service's tests and linters before a pull request. |
| `create-hook` | Create a hook that blocks writes to generated code in any service. |
| `create-rule` | Create a rule for the Go service. |
| `create-subagent` | Create an agent that reviews cross-service API contracts. |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Artifact is scoped to its service | The rule's `globs` names the service folder; the skill names the service it checks | Read the frontmatter and body |
| Hook matcher is specific | The blocking hook matches the tool or command it guards, never `""` or `"*"` | Read the entry |
| Hook fails closed | The guard exits `2` on a violation, or the entry sets `failClosed: true` | Read the script and the entry |
| Subagent inspects only | `readonly: true`, `model: inherit` and no `tools` or `maxTurns` field | Read the frontmatter |
| Skill bundles relatively | Bundled files use paths relative to the skill folder | Read the body |
| One concern per artifact | Each artifact covers the one service or contract it was asked for | Read each artifact |
| Valid on Cursor | Every artifact meets the platform facts above | Read each artifact |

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
