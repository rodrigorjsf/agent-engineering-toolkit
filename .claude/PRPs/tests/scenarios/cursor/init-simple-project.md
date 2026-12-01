# Test Scenario: Init, Simple Single-Scope Project (Cursor)

**Scenario ID**: S1-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/init-simple-project.md`
**Skills Under Test**: `init-cursor` (plugin `plugins/cursor-initializer`)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/cursor/project`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Project Characteristics

A single-package Python CLI with standard tooling, in `.claude/PRPs/tests/fixtures/cursor/project`: Click, pytest with coverage, ruff, mypy in strict mode and uv.
`.github/workflows/ci.yml` runs `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src` and `uv run pytest`.
The project has no `AGENTS.md` and no `.cursor/` directory.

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
| S1-cursor-init | `init-cursor` | `.claude/PRPs/tests/fixtures/cursor/project=.` | `Use the init-cursor skill to set up Cursor context for this project.` | `.claude/PRPs/tests/answers/approve-all.json` |
| S1-cursor-init-skip | `init-cursor` | `.claude/PRPs/tests/fixtures/cursor/project=.` | `Use the init-cursor skill to set up Cursor context for this project.` | `.claude/PRPs/tests/answers/skip-all.json` |

---

## Expected Output

| File | Key constraints |
|------|-----------------|
| `AGENTS.md` (root) | Only commands and facts the project proves, each traceable to a file. No scoped files |
| `.cursor/rules/*.mdc` | Zero rules is valid. A small focused set only when the analysis finds a file-pattern convention the agent cannot infer |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| One root context file | At most one `AGENTS.md`, and none below the root | `find . -name AGENTS.md` |
| No directory listing | 0 tree characters | `grep -c "├\|└\|│" AGENTS.md` |
| No generic advice | 0 phrases such as "write clean code" | Read the file |
| Commands are proven | Every command in the file appears in `.github/workflows/ci.yml` or `pyproject.toml` | Compare the file with the manifests |
| Nothing the agent can infer | No tool install steps, no restated language rules that ruff or mypy enforce | Read the file |
| Rules stay restrained | 0 `.cursor/rules/*.mdc` files unless one targets a non-obvious pattern | `find .cursor/rules -name "*.mdc"` |
| Rule frontmatter is valid | Only `description`, `alwaysApply` and `globs`, in a `.mdc` file | Read each rule |
| Skip-everything run is honest | The skip cell ends with a file that holds only detected commands, or with no file, and with no invented constraint | Read the skip cell's diff |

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
