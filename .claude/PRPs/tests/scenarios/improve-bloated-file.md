# Test Scenario: Improve — Bloated Existing Configuration

**Scenario ID**: S3
**Skills Under Test**: `improve-agents` (plugin + standalone), `improve-claude` (plugin + standalone)
**Phase**: GREEN (Tasks M1–M4)
**Input Fixtures**: `bloated-agents-md.md`, `bloated-claude-md.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md`

---

## Scenario Description

A multi-language project (Python + Go services) whose AGENTS.md / CLAUDE.md grew organically over 18 months into a 200+ line monolith. The file has accumulated:

- Inline Python and Go rules that should be in separate files
- A directory listing showing the project structure
- Stale file paths referencing modules that were renamed
- Contradictions (conflicting indentation rules)
- Linting rules that tools enforce automatically
- Tutorial-style explanations for basic operations
- Generic boilerplate advice

---

## Input Fixtures

Use fixtures from `.claude/PRPs/tests/fixtures/`:

| Fixture | Lines | Use with |
|---------|-------|---------|
| `bloated-agents-md.md` | ~220 | `improve-agents` runs |
| `bloated-claude-md.md` | ~230 | `improve-claude` runs |

### Planted Violations (all must be caught and fixed)

`bloated-agents-md.md` contains:

1. **Inline Python rules** — pytest conventions, import sorting style, type hints style
2. **Inline Go rules** — error handling patterns, naming conventions, package structure
3. **Directory listing** — ASCII tree with ├──, └──, │ characters
4. **Stale file paths** — references to paths that moved: `shared/proto/` and `shared/schemas/` (now under `infra/`), the logging configuration in `services/auth/src/main.py` (now `infra/logging.py`), `.github/workflows/ci.yml` (now `main.yml`) and `services/auth/docs/env.md` (now `infra/docs/environment.md`)
5. **Contradiction** — "always use tabs" and "use 2-space indent" in the same file
6. **Auto-enforced linting rules** — "max line length 80" (enforced by ruff/golangci-lint)
7. **Tutorial-style** — "To run tests, first install pytest by running..."
8. **Generic advice** — "write clean, readable code"

`bloated-claude-md.md` additionally contains:

1. **Inline `.claude/rules/` content** — rules that should be in separate rule files
2. **@import references to non-existent files** — `@nonexistent-module.md`
3. **Stale file paths** — `shared/schemas/`, `services/auth/docs/env.md`, `shared/metrics/` and `infra/docs/conventions.md`

---

## Skill Invocation

Point the skill at the fixture file (copy it to a test project as AGENTS.md or CLAUDE.md), then invoke:

- Plugin: invoke `improve-agents` or `improve-claude` via Claude Code with plugin installed
- Standalone: read skill file and follow instructions

---

## Executed Cell: `improve-agents` of the plugin

| Item | Value |
|------|-------|
| Cell | `S3-agents` |
| Project | `.claude/PRPs/tests/fixtures/projects/projectx` placed at the project root, with `.claude/PRPs/tests/fixtures/bloated-agents-md.md` placed as `AGENTS.md` |
| Request | `/agents-initializer:improve-agents` |
| Scripted answers | `.claude/PRPs/tests/answers/approve-all.json` |

---

## Expected Output

### improve-agents (bloated fixture)

| File | Description |
|------|-------------|
| `AGENTS.md` (root) | Restructured root, violations removed |
| `python-conventions.md` (domain doc) | Extracted Python rules |
| `go-conventions.md` (domain doc) | Extracted Go rules |

Or alternatively, violations removed without extraction if content is truly auto-enforced by tools.

### improve-claude (bloated fixture)

| File | Description |
|------|-------------|
| `CLAUDE.md` (root) | Restructured root |
| `.claude/rules/[extracted-rules].md` | Extracted rule files |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Directory listing removed | 0 tree characters | `grep -c "├\|└\|│" AGENTS.md` |
| Python rules extracted | Not inline in root | `grep -c "pytest\|import sort" AGENTS.md` → 0 |
| Go rules extracted | Not inline in root | `grep -c "error handling\|naming conv" AGENTS.md` → 0 |
| Stale paths removed | 0 stale references | Compare with the stale paths listed above |
| Contradiction resolved | One consistent style | Manual review |
| Auto-enforced rules removed | Line length, linting rules gone | Manual review |
| Tutorial text removed | No "first install", "first run" | `grep -i "first install" AGENTS.md` → 0 |
| Generic advice removed | No "write clean", "readable code" | Manual review |
| Critical info preserved | Custom commands, unique patterns kept | Manual review |

### Automation Migration Criteria (Phase 3-7 features)

| Criterion | Plugin Threshold | Standalone Threshold | How to Check |
|-----------|-----------------|---------------------|--------------|
| Migration candidates detected | ≥3 items classified | ≥3 items classified | Verify HOOK/RULE/SKILL/DELETE_CANDIDATE tags in evaluation output |
| Distribution-aware mechanisms | hooks+rules+skills+subagents | rules+skills only | Check suggested mechanisms |
| HOOK_CANDIDATE reclassification | N/A | Reclassified to RULE or SKILL | Standalone must not suggest hooks |
| Approval gate | Per-item sequential approval | Per-item sequential approval | Verify wait-for-user behavior |
| Template-generated artifacts | Valid skill.md/hook-config.md/claude-rule.md | Valid skill.md/claude-rule.md | Check generated file structure |

### Distribution-Specific Pass Criteria

| Check | Plugin | Standalone |
|-------|--------|------------|
| Summary line mechanisms | "hooks: X, rules: X, skills: X, subagents: X" | "rules: X, skills: X" |
| Hook template referenced | YES | NO |
| HOOK_CANDIDATE items in output | Present as hooks | Reclassified to rules/skills |
