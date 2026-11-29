# cursor-customizer Plugin

Follows the official Cursor plugin specification, in the Cursor Plugin format (manifest at `.cursor-plugin/plugin.json`). Cursor also loads Agent Plugins (root `plugin.json`), but that format carries only skills and MCP servers, so it cannot ship the rules, agents, and hooks this distribution needs. Customizer of the Cursor distribution: creates and improves individual Cursor artifacts (rules, hooks, skills, subagents) inside an already-initialized project. Sibling of `cursor-initializer`.

## Conventions

- `skills/` — `SKILL.md` entry points; per-skill `references/` and `assets/templates/` directories land with each artifact-type slice.
- `agents/` — Cursor-native subagent format: frontmatter exposes exactly the four Cursor-native fields (`name`, `description`, `model`, `readonly`) and nothing else, with `model: inherit`. This is plugin policy, narrower than the platform: Cursor also accepts `is_background`, no longer requires `name`/`description`, and `model` takes `inherit` or a model ID (`fast` is gone). This plugin still writes `name` and `description` because they drive delegation.
- Plugin agents MUST NOT spawn other agents (plugin policy; Cursor lets a direct subagent launch a child subagent, but not a grandchild) and cannot perform writes when `readonly: true`.
- Generated artifacts target Cursor-native locations only: rules under `.cursor/rules/*.mdc`, skills under `.cursor/skills/` by default (`.agents/skills/` for portable workflows), subagents under `.cursor/agents/`, hooks per the project's Cursor hook configuration.
- Generated rule files use `.mdc` format with frontmatter limited to `description`, `alwaysApply`, `globs`. Cursor ignores a plain `.md` file in `.cursor/rules/`.
- Plugin component discovery: the plugin reference lists plugin `rules/` discovery as `.md`, `.mdc`, or `.markdown` files, yet its Rules section says "Rules are `.mdc` files"; the source is inconsistent, so this plugin ships `.mdc` only.
- Plugin MCP config references the install path as `${CURSOR_PLUGIN_ROOT}`; the Agent Plugins `${PLUGIN_ROOT}` and `${PLUGIN_DATA}` are not expanded. A marketplace manifest must be 10 MB or smaller.
- Shared references are copied into each skill (not symlinked) — there is no plugin-root `references/` directory.
- `agents/` will grow as artifact-type slices land: per-type evaluators alongside `artifact-analyzer`.

## Boundary with cursor-initializer

- `cursor-initializer` bootstraps the platform-wide configuration of a new project (one-shot setup of `.cursor/rules/*.mdc` + legacy AGENTS.md migration).
- `cursor-customizer` operates on a project that is already initialized: single-artifact CRUD for rules, hooks, skills, and subagents. Never bootstraps the project; never touches platform-wide configuration outside the artifact under work.
