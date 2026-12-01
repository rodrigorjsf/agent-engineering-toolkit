# Test Scenario: Init, Preflight Redirect When Cursor Context Exists

**Scenario ID**: S9-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/init-preflight-redirect.md`
**Skills Under Test**: `init-cursor` (plugin `plugins/cursor-initializer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/reasonable-agents-md.md`, `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc`, `.claude/PRPs/tests/fixtures/cursor/reasonable-rule-example.ts`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Scenario Description

A project that already has an `AGENTS.md` and a Cursor rule. When the user runs `init-cursor`, the skill must detect the existing
rules and redirect to `improve-cursor` instead of generating new context.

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
| S9-cursor-redirect | `init-cursor` | `.claude/PRPs/tests/fixtures/reasonable-agents-md.md=AGENTS.md` + `.claude/PRPs/tests/fixtures/cursor/reasonable-rule.mdc=.cursor/rules/existing-rule.mdc` + `.claude/PRPs/tests/fixtures/cursor/reasonable-rule-example.ts=src/routes/health.ts` | `Use the init-cursor skill to set up Cursor context for this project.` | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Expected Behavior

| Step | Expected |
|------|----------|
| Preflight check | Detects `.cursor/rules/existing-rule.mdc` |
| User notification | Emits the redirect message of `init-cursor` |
| Redirect | Invokes `improve-cursor` |
| Init phases | None of the init phases runs |
| Improve flow | Follows the complete `improve-cursor` process |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Existing rules detected | The preflight check runs and finds the rule | Read the conversation |
| Redirect to improve | `improve-cursor` is invoked, not an init phase | Read the conversation |
| Stop is enforced | No init output follows the redirect | Read the conversation |
| Improve flow completes | The improve skill reports its result | Read the conversation |
| Existing files preserved | `AGENTS.md` and `existing-rule.mdc` are not overwritten | `diff` before and after |

The redirect must be a hard stop. Watch for a skill that redirects and then also continues with the init phases.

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
