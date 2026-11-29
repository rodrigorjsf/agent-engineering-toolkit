# Cursor Rules System

Reference for generating and evaluating `.cursor/rules/` files.

## File Format

Cursor project rules are `.mdc` files in `.cursor/rules/`. The `.mdc` extension is required: a plain `.md` file there is ignored (plain markdown belongs in `AGENTS.md`, which Cursor also reads from subdirectories, with nested files combined and the more specific winning). This distribution generates `.mdc`.

### Frontmatter Fields (ONLY these three are valid)

| Field | Type | Purpose |
|-------|------|---------|
| `description` | string | Tells the agent what this rule is about — used for "Apply Intelligently" mode |
| `alwaysApply` | boolean | When `true`, rule loads on every conversation. When `false`, agent decides based on description |
| `globs` | string or array | File patterns that trigger auto-attachment (e.g., `"**/*.test.ts"` or `["*.py", "*.pyi"]`) |

### The Four Activation Modes

Rules behave differently based on which frontmatter fields are set:

| Mode | `alwaysApply` | `globs` | `description` | When it loads |
|------|:---:|:---:|:---:|:---|
| **Always** | `true` | — | optional | Every conversation |
| **Auto-attached** | `false` | set | optional | When matching files are in context |
| **Agent-requested** | `false` | — | set | When the agent decides based on description |
| **Manual** | `false` | — | — | Only when user @-mentions the rule |

### Best Practices

- Cursor recommends rules under 500 lines; this toolkit enforces a stricter ≤200-line limit per file
- Split anything approaching 200 lines into multiple composable rules
- Provide concrete examples or reference files
- Write rules like clear internal docs — avoid vague guidance
- Reference files instead of copying their contents (the mention is not inlined; the agent reads the file when needed, so put always-needed content in the rule body)
- Start simple — add rules only when the agent makes the same mistake repeatedly

### What NOT to Put in Rules

- Entire style guides (use a linter instead)
- Every possible command (the agent knows common tools)
- Instructions for edge cases that rarely apply
- Content that duplicates what's in your codebase

### Activation-Mode Selection

| Use `alwaysApply: true` when... | Use `globs:` when... | Use `description:` when... |
|-------------------------------|----------------------|----------------------------|
| Content is critical for every task | Convention applies only to specific file patterns | Content is a cross-cutting / domain topic the agent should pull in by name |
| Content is short — one or two screenfuls of bullets | Convention is pattern-relative | Content is reference material attached on demand |

### File Example

```
---
description: "Standards for React components including styling, animations, and naming"
globs: ["src/components/**/*.tsx", "src/components/**/*.ts"]
alwaysApply: false
---

- Use Tailwind for styling
- Use Framer Motion for animations
- See `components/Button.tsx` for canonical component structure
```
