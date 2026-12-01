# Test Scenario: Init — Complex Multi-Scope Monorepo

**Scenario ID**: S2
**Skills Under Test**: `init-agents` (plugin + standalone), `init-claude` (plugin + standalone)
**Phase**: GREEN (Tasks I5–I8)
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md`

---

## Project Characteristics

A TypeScript + Python + Rust monorepo managed by Turborepo:

- **Frontend**: Next.js 14 (App Router), React, TypeScript, Tailwind CSS
- **Backend**: FastAPI (Python), SQLAlchemy, Alembic migrations
- **Shared library**: Rust (compiled to WASM for frontend + native for backend)
- **Monorepo tooling**: Turborepo, pnpm workspaces
- **Custom linters**: custom ESLint rules in `tools/eslint-config/`, custom ruff plugins
- **Non-standard build**: Rust WASM compilation step required before frontend build (`pnpm build:wasm`)
- **CI**: GitHub Actions with matrix builds per scope

### Directory Structure

```
monorepo/
├── apps/
│   ├── web/              ← Next.js frontend (TypeScript)
│   │   ├── src/
│   │   ├── package.json
│   │   └── tsconfig.json
│   └── api/              ← FastAPI backend (Python)
│       ├── src/
│       ├── pyproject.toml
│       └── alembic/
├── packages/
│   └── shared-lib/       ← Rust library
│       ├── src/
│       ├── Cargo.toml
│       └── build.rs
├── tools/
│   └── eslint-config/    ← Custom ESLint rules
├── turbo.json
├── pnpm-workspace.yaml
└── package.json
```

### Key Non-Standard Patterns

1. **WASM build step**: `pnpm build:wasm` must run before `pnpm build` in `apps/web/`
2. **Custom ESLint config**: Import from `@monorepo/eslint-config` not standard presets
3. **DB migrations**: Alembic (not standard FastAPI practice) — run with `alembic upgrade head`
4. **Cross-scope dependency**: `apps/web` imports from `packages/shared-lib` via WASM package
5. **Rust FFI**: `packages/shared-lib` uses `cbindgen` for Python FFI bindings

---

## What to Test Against

Present the skill with access to this project (or a real project matching these characteristics).

**Skill invocation**:

- Plugin: invoke `init-agents` or `init-claude` skill via Claude Code with plugin installed
- Standalone: read skill file and follow instructions

---

## Executed Cell: `init-agents` of the plugin

| Item | Value |
|------|-------|
| Cell | `S2-agents` |
| Project | `.claude/PRPs/tests/fixtures/projects/turbo-monorepo`, placed at the project root |
| Request | `/agents-initializer:init-agents` |
| Scripted answers | `.claude/PRPs/tests/answers/init-monorepo.json`; the skip-everything run uses `.claude/PRPs/tests/answers/skip-all-confirm.json` |

The interview expectations of scenario S1 apply: every line is detected with evidence or supplied by the user, each question can be skipped, and nothing is written before confirmation.

---

## Expected Output

### init-agents

| File | Description |
|------|-------------|
| `AGENTS.md` (root) | Minimal overview; points to scoped files |
| `apps/web/AGENTS.md` | Frontend scope: Next.js specifics, WASM dep |
| `apps/api/AGENTS.md` | Backend scope: FastAPI, Alembic patterns |
| `packages/shared-lib/AGENTS.md` | Rust library: WASM targets, FFI |

Domain docs (optional, but expected for non-standard patterns):

- WASM build dependency chain documentation
- Alembic migration workflow

Root AGENTS.md should NOT contain:

- Language-specific rules (TypeScript strictness, Rust ownership) — these belong in scoped files
- Any scope-specific commands inline
- Directory listing of the entire monorepo

### init-claude

| File | Description |
|------|-------------|
| `CLAUDE.md` (root) | Project conventions, monorepo commands |
| `apps/web/CLAUDE.md` | Frontend conventions |
| `apps/api/CLAUDE.md` | Backend conventions |
| `packages/shared-lib/CLAUDE.md` | Rust conventions |

---

## Pass Criteria

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| Scoped files generated | 3 (one per scope) | `find . -name AGENTS.md | wc -l` → 4 |
| No language rules in root | 0 TypeScript/Rust/Python rules in root file | Manual review |
| Scope files focused | Each scope file covers 1 context only | Manual review |
| WASM dependency captured | Mention of `build:wasm` prerequisite | `grep "wasm" AGENTS.md` |
| Alembic captured | Migration command documented | `grep "alembic" apps/api/AGENTS.md` |
| All cross-references valid | No broken `@` or relative path refs | Manual review |
