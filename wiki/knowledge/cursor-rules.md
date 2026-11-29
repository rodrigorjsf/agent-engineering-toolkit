# Cursor Rules

**Summary**: System-level instructions stored as `.mdc` files in `.cursor/rules/` (a plain `.md` file there is ignored) that guide Cursor's AI agent — supporting four activation modes (Always Apply, Apply Intelligently, Apply to Specific Files, Apply Manually) with YAML frontmatter-controlled scoping and a team/project/user precedence hierarchy.
**Sources**: rules.md, agent-best-practices.md, state-of-practice-2026-11.md, plugin-full-reference.md
**Last updated**: 2026-11-29

---

## File Format

Project rules live in `.cursor/rules/` as `.mdc` files and are version-controlled. Project rules must use the `.mdc` extension: a plain `.md` file in `.cursor/rules/` is ignored by the rules system because it has no frontmatter to specify `description`, `globs` and `alwaysApply`. For plain markdown, use `AGENTS.md` instead (source: rules.md). Scope note: this applies to project `.cursor/rules/`; for plugin `rules/` the source is inconsistent, since plugin-full-reference.md:161 lists `.md`, `.mdc` and `.markdown` as discovered while its Rules section (:172) says "Rules are `.mdc` files" (source: plugin-full-reference.md); see [[cursor-plugins]]. The `.mdc` frontmatter controls when a rule applies:

```yaml
---
description: "API endpoint conventions for Express routes"
alwaysApply: false
globs: ["src/api/**/*.ts"]
---
Use Zod for all API input validation.
Return standardized error responses.
```

Rules can be organized into folders inside `.cursor/rules/` (source: rules.md).

## Four Activation Modes

| Mode                           | Frontmatter                          | When Active                               |
| ------------------------------ | ------------------------------------ | ----------------------------------------- |
| **Always Apply**               | `alwaysApply: true`                  | Every chat session (globs/description ignored) |
| **Apply Intelligently**        | `alwaysApply: false` + `description` | Agent deems relevant based on description |
| **Apply to Specific Files**    | `alwaysApply: false` + `globs`       | A matching file is in context             |
| **Apply Manually** (@-mention) | Neither `description` nor `globs`    | Only when @-mentioned in chat             |

### Rules vs. Cursor Memories

The four modes map onto three frontmatter fields: `alwaysApply: true` always includes the rule (globs and description ignored); `false` with `globs` auto-attaches it when a matching file is in context; `false` with only `description` lets the agent pull it in when relevant; `false` with neither includes it only on an `@`-mention (source: rules.md).

Rules with `alwaysApply: true` are the **authoritative always-on behavioral surface** — per rules.md, an `alwaysApply: true` rule is applied "to every chat session" (source: rules.md); "reliably" and "authoritative" are this wiki's inference, not source wording. Cursor Memories (GA since Cursor 1.2; needs verification, not covered by the mirrored docs) are conversational captures loaded at session start, but they are user-approval gated and are **not** the authoritative surface for standing behavioral directives; prefer `alwaysApply` rules for instructions that must hold unconditionally. Note that no Cursor hook reliably injects per-turn guidance into the system prompt either (see [[cursor-hooks]]); `alwaysApply` rules remain the only guaranteed per-turn injection surface.

## Rule Anatomy

Each rule is a markdown file with frontmatter metadata and content. Only three frontmatter fields are valid in `.mdc` files (source: rules.md):

- `description` — When the rule is relevant
- `alwaysApply` — Boolean, always-on toggle
- `globs` — File patterns the rule applies to

> **Never** use `paths:` in `.mdc` files (that's Claude Code specific). Note that Cursor *skills* do use `paths` (see [[cursor-skills]]).

### Referencing files from a rule

A file mention such as `@migration-template.sql` only tells the agent where to look: the agent reads the file with its tools when it needs it, and the contents are **not** inlined into the prompt. This holds in the editor, the CLI and Cloud Agents. Anything that must always be in context goes directly in the rule body (source: rules.md).

### Glob Pattern Examples

Use `globs` to scope a rule to specific files or directories; separate multiple patterns with commas (source: rules.md).

| Pattern                       | Matches                                                |
| ----------------------------- | ------------------------------------------------------ |
| `*`                           | Any single file name segment                           |
| `**`                          | Any number of directories (recursive)                  |
| `*.ts`                        | All `.ts` files in the root                            |
| `**/*.ts`                     | All `.ts` files in any directory                       |
| `src/**`                      | All files anywhere under `src/`                        |
| `src/**/*.tsx`                | All `.tsx` files anywhere under `src/`                 |
| `docs/**/*.md, docs/**/*.mdx` | `.md` and `.mdx` files under `docs/` (comma-separated) |
| `tailwind.config.*`           | `tailwind.config` with any extension                   |

## Precedence Hierarchy

Rules apply in the order **Team Rules → Project Rules → User Rules**; all applicable rules are merged, and earlier sources take precedence when guidance conflicts (source: rules.md).

- **Team**: Managed from the dashboard (Team and Enterprise plans). Free-form text (no folder structure), support glob patterns for file-scoped application (without a glob they apply to every conversation), and can be marked **Enforced** so users cannot disable them in Customize. Non-enforced Team Rules can be toggled off by users. The source warns that AI guidance should not be the only security control (source: rules.md).
- **Project**: `.cursor/rules/` (checked into version control)
- **User**: Global preferences in **Customize → Rules**; used by Agent (Chat) (source: rules.md)

## Creating a Rule

Two ways to create rules (source: rules.md):

- **`/create-rule` in chat** — describe the rule; the agent generates the file with frontmatter and saves it to `.cursor/rules/`
- **From Customize** — open **Customize** in the sidebar, go to **Rules**, click **Add Rule**; this creates a rule file in `.cursor/rules` (source: rules.md)

## Importing Rules From a Repository

Rules are **not imported on their own**. The earlier "Remote Rule (GitHub)" import into `.cursor/rules/imported/<repoName>/` is gone from the source. To bring rules in from a GitHub repository, package them in a plugin and publish it through a marketplace: import the repository in **Customize** with **From GitHub Repository** (it needs a `.cursor-plugin/marketplace.json`), or add it as a team marketplace, then install the plugin; the rules then appear in Customize (source: rules.md). See [[cursor-plugins]].

## Nested AGENTS.md

`AGENTS.md` is a plain markdown alternative to `.cursor/rules/` with no metadata. Cursor supports `AGENTS.md` in the project root and in subdirectories; nested files are combined with parent directories, with more specific instructions taking precedence (source: rules.md).

## Key Practices

- Keep rules under **500 lines**; split large rules into multiple composable rules; write them like clear internal docs (source: rules.md; also state-of-practice-2026-11.md row 6)
- Add rules **only when the agent repeats the same mistake**
- Don't copy entire style guides — use a linter instead
- Don't document commands agents already know (npm, git, pytest)
- Reference files (`@filename.ts`) instead of copying their contents, so rules stay short and don't go stale
- Don't add instructions for rare edge cases or duplicate what the codebase already shows; point to canonical examples
- No verified quantitative guidance exists beyond the 500-line advice, and none on how many always-apply rules degrade adherence (source: state-of-practice-2026-11.md §6). See [[state-of-practice]]
- Rules do not affect Cursor Tab or other AI features (source: rules.md)

## Related pages

- [[agent-configuration-files]]
- [[progressive-disclosure]]
- [[claude-code-memory]]
- [[cursor-skills]]
- [[cursor-hooks]]
- [[cursor-plugins]]
- [[state-of-practice]]
