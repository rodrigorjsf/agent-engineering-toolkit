---
paths:
  - "plugins/cursor-initializer/agents/*.md"
  - "plugins/cursor-customizer/agents/*.md"
---
# Cursor-distribution Agent File Conventions

- YAML frontmatter: this project requires `name`, `description`, `model`, `readonly` (Cursor itself requires none)
- `model: inherit` — Cursor agents inherit model from parent context
- `readonly: true` by default — analysis agents should not write; Cursor uses boolean, not tool whitelists
- Do NOT use `tools:` or `maxTurns:` — these are Claude Code specific
- Prompt must request structured output format
- Agent body is plain Markdown with headings (ADR-0019); tags are allowed and not checked
- This project's agents MUST NOT spawn other agents (Cursor allows nested launches within a depth limit, but project convention restricts it)
