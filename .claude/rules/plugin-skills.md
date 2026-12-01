---
paths:
  - "plugins/agents-initializer/skills/*/SKILL.md"
  - "plugins/agent-customizer/skills/*/SKILL.md"
---
# Plugin Skill Conventions

- For `plugins/agents-initializer/skills/*`: analysis phases MUST delegate to agents registered in the plugin's `agents/` directory (currently: `codebase-analyzer`, `scope-detector`, `file-evaluator`)
- For `plugins/agent-customizer/skills/*`: analysis phases MUST delegate to the registered agent for that phase — use `skill-evaluator`, `hook-evaluator`, `rule-evaluator`, or `subagent-evaluator` for artifact assessment, and use `artifact-analyzer` for broader context when the workflow requires it
- Never add inline bash analysis here — subagent delegation keeps the orchestrator context clean
- Reference agents by registered name for the target plugin (e.g., "Delegate to the `codebase-analyzer` agent with this task:")
- `references/` and `assets/templates/` exist only when the SKILL.md or one of its agents points to what they hold: a skill whose SKILL.md and agents carry all it needs has neither; a file nothing points to, and a pointer to a file that does not exist, are lint findings (`scripts/plugin_lint.py`)
- Reference files must be one level deep from SKILL.md — no nested `references/references/` paths
- Conditional reference loading pattern: "read X only if project uses Y"
- Plugin improve skills for Claude Code artifacts suggest available migration mechanisms (currently: hooks, path-scoped rules, skills, and subagents); `improve-agents` recommends changes inside AGENTS.md files and docs files only
- SKILL.md `name` field: ≤64 chars, lowercase letters/numbers/hyphens only, no XML tags
- SKILL.md `description` field: non-empty, ≤1024 chars, third person, no XML tags
- SKILL.md body: under 500 lines
- SKILL.md body is plain Markdown with headings (ADR-0019); tags are allowed and not checked
