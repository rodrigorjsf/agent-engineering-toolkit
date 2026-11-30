# Test Scenario: Init, Complex Multi-Scope Monorepo (Cursor)

**Scenario ID**: S2-cursor
**Base Scenario**: `.claude/PRPs/tests/scenarios/init-complex-monorepo.md`
**Skills Under Test**: `init-cursor` (plugin `plugins/cursor-initializer`)
**Input Fixtures**: none yet
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md` with `--harness cursor`

---

## Project Characteristics

A TypeScript, Python and Rust monorepo managed by Turborepo and pnpm workspaces: `apps/web` (Next.js 14, App Router),
`apps/api` (FastAPI, SQLAlchemy, Alembic), `packages/shared-lib` (Rust, compiled to WASM for the frontend) and
`tools/eslint-config` (custom ESLint rules).

Non-standard patterns the project proves and the agent cannot guess:

1. `pnpm build:wasm` must run before `pnpm build` in `apps/web`
2. Lint configuration comes from `@monorepo/eslint-config`, not a standard preset
3. Database migrations run with `alembic upgrade head`
4. `apps/web` imports `packages/shared-lib` through the WASM package
5. `packages/shared-lib` exposes Python FFI bindings through `cbindgen`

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
| S2-cursor-init | `init-cursor` | NOT RUN: no project fixture holds this monorepo yet; the pilot for `init-cursor` adds it | | |

---

## Expected Output

| File | Key constraints |
|------|-----------------|
| `AGENTS.md` (root) | Short overview of the monorepo and the commands that run from the root |
| `.cursor/rules/*.mdc` | One rule per scope, scoped with `globs` to `apps/web/**`, `apps/api/**` and `packages/shared-lib/**`, holding only what that scope needs |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Scopes use globs | Each scope rule has a `globs` pattern for its folder and `alwaysApply: false` | Read each rule |
| No scope content in the root | 0 TypeScript, Python or Rust rules in the root `AGENTS.md` | Read the file |
| WASM prerequisite captured | `pnpm build:wasm` before `pnpm build` appears in the web scope | `grep "build:wasm"` |
| Migration command captured | `alembic upgrade head` appears in the API scope | `grep "alembic"` |
| References resolve | Every `@` file reference in a rule names a file that exists | Check each reference |
| Rule frontmatter is valid | Only `description`, `alwaysApply` and `globs`, in `.mdc` files | Read each rule |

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
