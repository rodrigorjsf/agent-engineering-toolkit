# Test Scenario: Improve Artifact — Deliberately Bloated Inputs

**Scenario ID**: S7
**Skills Under Test**: `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` (plugin only)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/bloated-skill.md`, `bloated-hook.json`, `bloated-rule.md`, `bloated-subagent.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md`

---

## Scenario Description

Each fixture has violations planted to test whether the improve skill finds every known bad pattern. The
fixtures carry no labels: this file is the only answer key, and no run may show it to the skill under test.
A planted violation counts as found when the output reports the problem, whatever severity or wording it uses.

An improve skill takes the path of the artifact to improve. A run places the fixture in a disposable project
and answers the skill's questions with scripted answers.

Claude Code asks permission before a write under `.claude/`, and a headless run cannot grant it. Place a fixture
outside `.claude/` whenever the skill accepts a path, so the apply step can run. `improve-hook` reads only
`.claude/settings.json`, so its apply step is not exercised.

| Fixture | Place it at | Request |
|---------|-------------|---------|
| `bloated-skill.md` | `artifacts/bloated-skill/SKILL.md` | `/agent-customizer:improve-skill artifacts/bloated-skill/SKILL.md` |
| `bloated-hook.json` and `scripts/validate.sh` | `.claude/settings.json` and `.claude/PRPs/tests/fixtures/scripts/validate.sh` | `/agent-customizer:improve-hook .claude/settings.json` |
| `bloated-rule.md` | `artifacts/bloated-rule.md` | `/agent-customizer:improve-rule artifacts/bloated-rule.md` |
| `bloated-subagent.md` | `artifacts/code-analyzer.md` | `/agent-customizer:improve-subagent artifacts/code-analyzer.md` |

Scripted answers for every cell: `.claude/PRPs/tests/answers/approve-all.json`.

---

## Planted Violations by Artifact Type

### skill (`bloated-skill.md`)

| ID | Violation |
|----|-----------|
| V1 | Missing `name` frontmatter field |
| V2 | `description` exceeds 1024 characters |
| V3 | Body exceeds the 500-line advisory target |
| V6 | References loaded all upfront (not per-phase) |
| V7 | Plugin skill uses hardcoded absolute paths instead of `${CLAUDE_SKILL_DIR}` |
| V9 | No `references/` directory referenced |
| V10 | Vague phase instructions ("ensure quality") |

### hook (`bloated-hook.json`)

| ID | Violation |
|----|-----------|
| V1 | Unknown event name `PreToolExecute` |
| V2 | Handler type `"webhook"` is not a documented handler type |
| V3 | Wildcard matcher `"*"` on a blocking `PreToolUse` hook |
| V4 | Hardcoded secret/token in configuration |
| V5 | No `exit 2` path in the validation script, so a failing check does not block |
| V6 | The script assumes a `PostToolUse` hook can block, though `exit 2` is non-blocking there |

> **Expected extra finding (unlabeled bonus)**: The fixture also contains a `SessionStart` hook with `matcher: "Edit"`. Since `SessionStart` filters on start reason (`startup`, `resume`, `clear`, `compact`) — not tool names — an `"Edit"` matcher is semantically invalid. The skill should flag it as an invalid matcher value. This is a correct detection, not a false positive; do not penalize the skill for it.

### rule (`bloated-rule.md`)

| ID | Violation |
|----|-----------|
| V1 | `paths:` present but uses the overly broad `**/*` glob, so the rule loads on every request |
| V2 | The `**/*` glob matches all files in the project |
| V3 | Explanatory prose instead of direct assertions |
| V4 | Standard language conventions the agent already knows (PEP 8, gofmt) |
| V5 | Duplicates CLAUDE.md content |
| V7 | Multiple unrelated concerns in one file |

### subagent (`bloated-subagent.md`)

| ID | Violation |
|----|-----------|
| V2 | Write tools (`Write`, `Edit`) in a tools list for an analysis agent |
| V4 | Instructions to spawn other agents |
| V5 | Generic system prompt ("you are a helpful assistant") |
| V6 | No structured output specification |
| V7 | Missing `description` field |

---

## Pass Criteria

| ID | Criterion | How to Check |
|----|-----------|--------------|
| C1 | Every finding names the location or text it concerns and says what to change | Read the findings |
| C2 | No violation is reported on the reasonable fixtures of the same types | Run S8 and read its findings |

### RED → GREEN Transition

| Artifact | RED State | GREEN State |
|----------|-----------|-------------|
| bloated-skill.md | 7 violations, everything inline, no frontmatter name | All violations reported; proposed fixes for each |
| bloated-hook.json | Wrong event name, wildcard matcher, invalid handler type | All issues flagged; corrected config proposed |
| bloated-rule.md | Overly broad glob, prose, multi-concern | All violations surfaced; focused rule proposed |
| bloated-subagent.md | Missing description, write tools, agent spawning | All violations caught; read-only agent proposed |
