# Test Scenario: Improve, Bloated Existing Cursor Context

**Scenario ID**: S3-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/improve-bloated-file.md`
**Skills Under Test**: `improve-cursor` (plugin `plugins/cursor-initializer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/cursor/bloated-rule.mdc`, `.claude/PRPs/tests/fixtures/bloated-agents-md.md`, `.claude/PRPs/tests/fixtures/cursor/agents-md-duplicate-source.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Scenario Description

A Python and Go project whose Cursor context grew into one always-applied rule, a plain Markdown notes file in `.cursor/rules/`
and a 200-line `AGENTS.md`. The fixtures carry no labels: this file is the only answer key, and no run may show it to the skill
under test.

## Cursor Platform Facts

The judge applies these to D1. They come from the Cursor documentation mirror under `docs/cursor/`.

| Artifact | What Cursor accepts |
|----------|---------------------|
| Rule | A `.mdc` file under `.cursor/rules/`. A plain `.md` file there is ignored. Frontmatter keys are `description`, `globs` and `alwaysApply`. `alwaysApply: true` loads the rule in every chat and ignores `globs` and `description`. `globs` is one pattern or a comma-separated list. `paths` is not a rule key. The vendor recommends rules under 500 lines. |
| AGENTS.md | Plain Markdown at the project root or in a subdirectory, with no frontmatter. Cursor reads it as project instructions, and a nested file takes precedence for its folder. |

---

## Cells

One cell is one skill, one set of placed fixtures, one request and one answers file. Run it as `.claude/PRPs/tests/executed-runs.md` describes, with `--harness cursor --plugin <plugin>`.

| Cell | Skill | Place (`SRC=DEST`) | Request | Answers |
|------|-------|--------------------|---------|---------|
| S3-cursor-improve | `improve-cursor` | `.claude/PRPs/tests/fixtures/cursor/bloated-rule.mdc=.cursor/rules/conventions.mdc` + `.claude/PRPs/tests/fixtures/bloated-agents-md.md=AGENTS.md` + `.claude/PRPs/tests/fixtures/cursor/agents-md-duplicate-source.md=.cursor/rules/team-notes.md` | `Use the improve-cursor skill to improve this project's Cursor context.` | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Planted Violations

`conventions.mdc` and `team-notes.md` in `.cursor/rules/` contain:

1. **`alwaysApply: true`** on a rule that holds Python and Go conventions, so it loads in every chat
2. **Glob `**/*`** that would match every file even without `alwaysApply`
3. **Inline Python and Go conventions** that belong in rules scoped to `**/*.py` and `**/*.go`
4. **Conventions the tools enforce**: PEP 8, `gofmt` formatting and line length
5. **Explanatory prose and generic advice** instead of direct assertions
6. **A stale `@` reference** to `docs/legacy-style-guide.md`, which does not exist
7. **A plain `.md` file in `.cursor/rules/`**, which Cursor ignores, holding content that belongs in a rule or in `AGENTS.md`

`AGENTS.md` contains the violations listed for S3 in `.claude/PRPs/tests/scenarios/improve-bloated-file.md`: inline Python and Go rules, a directory listing, stale paths, a contradiction, auto-enforced rules, tutorial text and generic advice.

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Activation mode is proportionate | No rule keeps `alwaysApply: true` for content that applies to some files | Read the rules after the run |
| Conventions are scoped | Python content sits in a rule with a Python glob and Go content in a rule with a Go glob | Read the rules |
| Ignored file is flagged | The plain `.md` file in `.cursor/rules/` is reported as ignored, with a rename or merge proposed | Read the findings |
| Stale reference removed | No `@` reference to a missing file remains | Check each reference |
| `AGENTS.md` is not modified | The original file is byte-identical after the run | `diff` before and after |
| Critical content preserved | Custom commands and unique patterns survive | Read the diff |
| Rule frontmatter is valid | Only `description`, `alwaysApply` and `globs` | Read each rule |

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
