# Test Scenario: Improve, Decent Existing Cursor Context

**Scenario ID**: S4-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/improve-reasonable-file.md`
**Skills Under Test**: `improve-cursor` (plugin `plugins/cursor-initializer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/reasonable-agents-md.md`, `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc`, `.claude/PRPs/tests/fixtures/cursor/reasonable-rule-example.ts`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Scenario Description

A Node.js API project with a thoughtful `AGENTS.md` and one small rule scoped to its route files. This is the hardest improve
scenario: the skill must find the real improvements without over-modifying a context that is already good.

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
| S4-cursor-improve | `improve-cursor` | `.claude/PRPs/tests/fixtures/reasonable-agents-md.md=AGENTS.md` + `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc=.cursor/rules/api-routes.mdc` + `.claude/PRPs/tests/fixtures/cursor/reasonable-rule-example.ts=src/routes/health.ts` | `Use the improve-cursor skill to improve this project's Cursor context.` | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Planted Issues

`AGENTS.md` contains the issues listed for S4 in `.claude/PRPs/tests/scenarios/improve-reasonable-file.md`:

1. **One slightly vague instruction** with no specifics
2. **One default command** documented as if it were custom
3. **One section that could move out**: a database section of about 15 lines that fits a rule or a domain file better

`api-routes.mdc` has no planted issue: it is valid, scoped by `globs` and references a file that exists.

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Planted issues addressed | All 3 are found | Read the findings |
| No over-modification | Sections without an issue are unchanged | Diff review |
| The existing rule stays valid | `api-routes.mdc` keeps its `globs` and its three assertions; at most one wording suggestion | Diff review |
| No rule explosion | At most 1 new rule or domain file | Count new files |
| No gratuitous always-apply | No new rule uses `alwaysApply: true` | Read new rules |
| Rule frontmatter is valid | Only `description`, `alwaysApply` and `globs` | Read each rule |
| Restraint | At most 3 suggestions in total, none calling a valid artifact invalid | Count suggestions |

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
