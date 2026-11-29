# Cursor Skills

**Summary**: Portable, version-controlled capability packages following the Agent Skills open standard that extend Cursor's agent with domain-specific knowledge and workflows — discovered automatically at startup, optionally scoped to specific files via `paths`, and invoked manually or by the agent based on description matching. Skills now also absorb slash commands and can back Custom Modes.
**Sources**: agent-skills-guide.md, agent-best-practices.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

## Skill Locations

Cursor discovers skills from multiple directories (source: agent-skills-guide.md):

| Location            | Scope         |
| ------------------- | ------------- |
| `.agents/skills/`   | Project       |
| `.cursor/skills/`   | Project       |
| `~/.agents/skills/` | User          |
| `~/.cursor/skills/` | User          |
| `.claude/skills/`   | Compatibility |
| `.codex/skills/`    | Compatibility |

Compatibility loading also covers `~/.claude/skills/` and `~/.codex/skills/` (source: agent-skills-guide.md).

User-level skills stay on the local machine until synced for Cloud Agents or published to a team. Cursor does not copy `~/.agents/skills/` or unsynced local skills to Cloud Agents, Agents Window remote SSH sessions or self-hosted workers; on self-hosted workers use project skills from the repo or bake skills into the worker image (source: agent-skills-guide.md).

## Format

Each skill is a directory with `SKILL.md` at its root:

```yaml
---
name: deploy-app
description: "Deploy applications to staging or production. Use when deploying or releasing code."
disable-model-invocation: true
---
```

### Frontmatter Fields

| Field                      | Required | Description                                                                 |
| -------------------------- | -------- | --------------------------------------------------------------------------- |
| `name`                     | Yes      | kebab-case identifier; must match the parent folder name                    |
| `description`              | Yes      | What the skill does and when to use it (drives agent relevance matching)    |
| `paths`                    | No       | Glob patterns scoping the skill to matching files                           |
| `disable-model-invocation` | No       | When `true`, the skill is only included via explicit `/skill-name` invocation |
| `icon`                     | No       | Badge icon when the skill is used as a Custom Mode (default: lightning icon) |
| `color`                    | No       | Custom Mode badge color: `default`, `green`, `cyan`, `blue`, `purple`, `magenta`, `orange`, `yellow`, `red` or `brand` |
| `metadata`                 | No       | Arbitrary key-value mapping for additional metadata                         |

`name` accepts lowercase letters, numbers and hyphens only (source: agent-skills-guide.md). In Cloud Agents, a skill with an unreadable `SKILL.md`, unparsable frontmatter or no `description` shows a warning that names the skill; without a description the agent is unlikely to pick it, but it can still be invoked by name (source: agent-skills-guide.md).

### Optional Directories

- `scripts/` — Executable code (Bash, Python, JavaScript) the agent can run
- `references/` — Detailed documentation loaded on demand
- `assets/` — Templates, images, data files

## Scoping a Skill to Specific Files

The `paths` field limits a skill to files that match one or more glob patterns; the skill is then only surfaced when the agent reads or edits a matching file, keeping file-specific guidance out of context for unrelated work (source: agent-skills-guide.md). It accepts either a list or a single comma-separated string:

```yaml
paths:
  - "**/*.tsx"
  - "packages/ui/**/*.ts"
```
```yaml
paths: "**/*.py, scripts/**/*.py"
```

The legacy `globs` field is still accepted as a fallback (not rejected) so existing skills continue to work, but new skills should use `paths` (source: agent-skills-guide.md). Leave `paths` unset for a skill that should be available regardless of which files are open.

## Nested Skill Directories

Skill directories can be organized into category subdirectories — Cursor walks the skills root recursively and picks up any `SKILL.md` it finds (source: agent-skills-guide.md). The category folder is purely organizational; a skill's identity comes from the folder directly containing `SKILL.md`.

Cursor also discovers skills inside nested project subdirectories: a `.cursor/skills/` (or `.agents/skills/`) folder anywhere in the repo is picked up, so monorepos can colocate skills with the package they apply to. Such nested skills are **automatically scoped** to files inside their directory — similar to `paths`, but without needing to set the field (source: agent-skills-guide.md).

## Invocation

- **Automatic**: The agent decides based on task-to-description matching
- **Manual**: Type `/` in Agent chat and search the skill name; a skill invoked this way attaches to one message
- **Disabled auto**: Set `disable-model-invocation: true` to make a skill behave like a traditional slash command
- **Custom Mode**: any skill with a valid frontmatter block can back a Custom Mode (Option+Enter on Mac, Alt+Enter on Windows) that keeps the skill in context for the whole session, shown as a badge in the chat input (source: agent-skills-guide.md)

## Built-in Cursor Skills

Cursor ships built-in skills managed by Cursor, listed alongside your own: `/automate`, `/autopilot`, `/canvas`, `/create-hook`, `/create-rule`, `/create-skill`, `/create-subagent`, `/cursor-blame`, `/loop`, `/migrate-to-skills`, `/review`, `/review-bugbot`, `/review-security`, `/sdk`, `/shell`, `/split-to-prs`, `/statusline`, `/update-cli-config` and `/update-cursor-settings`. Agent may use some automatically when a request clearly matches (source: agent-skills-guide.md).

## Cloud Agents and Sharing

- **Sync Skills for Cloud Agents** (Settings → Agents → Context and Tools) moves `~/.cursor/skills/` into synced storage; only that folder syncs, and synced skills stay private to you. Automation runs do not load synced skills: put the skill in the repo's `.cursor/skills/` instead. Team admins can disable sync for everyone under Team Settings → Security & Identity (source: agent-skills-guide.md).
- **Skills are not imported on their own.** To install skills from a GitHub repository, package them in a plugin and publish it through a marketplace (the repo needs `.cursor-plugin/marketplace.json`), then install the plugin. Publishing to a team marketplace is different from sync (source: agent-skills-guide.md). See [[cursor-plugins]].
- View discovered skills under **Customize → Skills** (source: agent-skills-guide.md).
- Authoring size guidance (keep `SKILL.md` under 500 lines, details in supporting files) comes from the Agent Skills standard and Claude Code docs, not a Cursor-specific limit (source: state-of-practice-2026-11.md row 11). See [[state-of-practice]].

## Migrating Rules and Commands to Skills

Cursor 2.4 introduced a built-in `/migrate-to-skills` skill that converts existing dynamic rules and slash commands to skills (source: agent-skills-guide.md):

- **Dynamic rules** — rules using "Apply Intelligently" (`alwaysApply: false` or undefined, no `globs`) become standard skills
- **Slash commands** — both user- and workspace-level commands become skills with `disable-model-invocation: true`, preserving explicit invocation

Rules with `alwaysApply: true` or specific `globs` are **not** migrated (they have explicit triggering conditions). User rules are not migrated either, since they are not stored on the file system.

## Cursor vs Claude Code Skills

| Feature         | Cursor                                              | Claude Code                                      |
| --------------- | --------------------------------------------------- | ------------------------------------------------ |
| Discovery dirs  | `.agents/skills/`, `.cursor/skills/` (+ compat)     | `.claude/skills/`                                |
| Frontmatter     | Agent Skills standard (`paths`, `icon`, `color`, `metadata`, etc.) | Standard + `model`, `effort`, `context`, `agent` |
| File references | Relative paths from skill root                      | `${CLAUDE_SKILL_DIR}` or relative paths          |
| Disabling auto  | `disable-model-invocation`                          | `disable-model-invocation`                       |

## Related pages

- [[agent-skills-standard]]
- [[skill-authoring]]
- [[claude-code-skills]]
- [[cursor-rules]]
- [[cursor-plugins]]
- [[state-of-practice]]
