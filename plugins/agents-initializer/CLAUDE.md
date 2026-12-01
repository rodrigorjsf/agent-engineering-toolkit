# agents-initializer Plugin

Follows the official Claude Code plugin specification.

## Conventions

- `skills/` — SKILL.md entry points; authoring constraints in `.claude/rules/plugin-skills.md`
- `skills/*/references/` — guidance files loaded conditionally by SKILL.md phases; a skill that needs none has no directory
- `skills/*/assets/templates/` — output template files used during file generation phases; a skill that needs none has no directory
- `agents/` — `codebase-analyzer`, `scope-detector` and `file-evaluator`; the skills pass them their input and parse the output formats defined in each agent body
- `marketplace.json` — plugin `source` must be `"./plugins/agents-initializer"` (not `"."`)
- Plugin agents cannot spawn other agents and cannot use `hooks` or `mcpServers`
