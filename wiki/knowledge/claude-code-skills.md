# Claude Code Skills

**Summary**: Custom instruction packages that extend Claude Code's capabilities through SKILL.md files with YAML frontmatter — following the Agent Skills open standard with Claude-specific extensions for model selection, tool restriction, and context forking.
**Sources**: extend-claude-with-skills.md, research-claude-code-skills-format.md, analysis-extend-claude-with-skills.md, analysis-research-claude-code-skills-format.md, monorepos-and-large-repos.md, agentskills-specification.md
**Last updated**: 2026-11-29

---

## Skill Format

Every skill is a directory containing at minimum a `SKILL.md` file:

```
my-skill/
├── SKILL.md           (required — YAML frontmatter + instructions)
├── references/        (optional — detailed reference material)
├── assets/            (optional — templates, examples, data)
└── scripts/           (optional — executable helpers)
```

### YAML Frontmatter

All fields are optional; only `description` is recommended. Claude Code ignores an unrecognized field without reporting an error (source: extend-claude-with-skills.md). The older table in `research-claude-code-skills-format.md` is outdated: it lacks `xhigh`, `when_to_use`, `arguments`, `disallowed-tools`, `background`, `paths`, `shell` and `metadata` (source: research-claude-code-skills-format.md, Currency check 2026-10-11).

| Field                      | Required    | Description                                                                          |
| -------------------------- | ----------- | ------------------------------------------------------------------------------------ |
| `name`                     | No          | Display name; defaults to directory name. Lowercase, numbers, hyphens, max 64 chars  |
| `description`              | Recommended | What + when. Combined with `when_to_use`, truncated at 1,536 chars in the listing (cap configurable via `skillListingMaxDescChars`); put the key use case first |
| `when_to_use`              | No          | Extra trigger context; appended to `description`, counts toward the 1,536-char cap   |
| `disable-model-invocation` | No          | `true` = manual only (for destructive ops); also blocks preload into subagents       |
| `user-invocable`           | No          | `false` = hidden from the `/` menu (background knowledge only)                       |
| `allowed-tools`            | No          | Pre-approve tools for the turn that invokes the skill; the grant clears on your next message. Does not restrict availability |
| `disallowed-tools`         | No          | Removes tools from Claude's pool while the skill is active; clears on your next message |
| `model`                    | No          | `/model` values or `inherit`; applies to the turn when you run the skill with `/name` |
| `effort`                   | No          | `low`, `medium`, `high`, `xhigh`, `max` — available levels depend on the model       |
| `context`                  | No          | `fork` = isolated subagent execution                                                 |
| `agent`                    | No          | Subagent type for `context: fork` — Explore, Plan, general-purpose, or custom        |
| `background`               | No          | With `context: fork` only; `false` waits for the subagent's result in the invoking turn (default `true`) |
| `argument-hint`            | No          | Placeholder text shown during autocomplete                                           |
| `arguments`                | No          | Named positional arguments for `$name` substitution                                  |
| `paths`                    | No          | Glob patterns that limit auto-activation to matching files                           |
| `shell`                    | No          | `bash` (default) or `powershell` for inline `` !`command` `` blocks                  |
| `hooks`                    | No          | Lifecycle hook definitions                                                           |
| `metadata`                 | No          | Free-form YAML map for your own tooling; Claude Code does not act on it              |
| `license`, `compatibility` | No          | Agent Skills spec fields (`compatibility` up to 500 chars); accepted but not acted on |

### String Substitutions

- `$ARGUMENTS` / `$ARGUMENTS[N]` / `$N` — User-provided arguments (`$N` is shorthand for `$ARGUMENTS[N]`)
- `$name` — Named argument declared in the `arguments` frontmatter list
- `${CLAUDE_SESSION_ID}` — Current session identifier
- `${CLAUDE_EFFORT}` — Current effort level (`low`/`medium`/`high`/`xhigh`/`max`)
- `${CLAUDE_SKILL_DIR}` — Skill directory path (the SKILL.md's own subdirectory, even for plugin skills)
- `${CLAUDE_PROJECT_DIR}` — Project root directory
- `${CLAUDE_PLUGIN_ROOT}` / `${CLAUDE_PLUGIN_DATA}` — Plugin install directory / persistent data directory; substituted only in plugin skills
- `` !`<command>` `` — Dynamic context (runs shell command before sending to Claude); use a ` ```! ` fenced block for multi-line commands

`${CLAUDE_SKILL_DIR}` and `${CLAUDE_PROJECT_DIR}` are also substituted in `allowed-tools` Bash rules, so a rule can match the exact bundled-script command the body tells Claude to run (source: extend-claude-with-skills.md).

## Skill Locations

1. **Enterprise** — `.claude/skills/` in the managed settings directory
2. **Personal** — `~/.claude/skills/` (not read by Cowork or cloud sessions)
3. **Project** — `.claude/skills/`
4. **Nested** — `<subdir>/.claude/skills/`
5. **Additional directory** — `.claude/skills/` in a directory passed with `--add-dir`
6. **Plugin** — `<plugin>/skills/` (namespaced: `plugin-name:skill-name`)
7. **claude.ai account** — skills enabled for your account, synced to Cowork, cloud and signed-in terminal sessions

(source: extend-claude-with-skills.md)

**Name clashes.** Enterprise beats personal, and personal beats project. A skill beats a same-named `.claude/commands/` file. Plugin skills never clash because they are namespaced. A nested skill whose name matches a root skill keeps both, and the nested one runs as `/apps/web:deploy`. An added-directory skill that clashes gets a prefix (`/cli:verify`, v2.1.309+) (source: extend-claude-with-skills.md). Custom commands have been merged into skills: `.claude/commands/` files still work, but a skill is preferred because it supports supporting files (source: extend-claude-with-skills.md).

**Outside Claude Code.** claude.ai uploads, the Skills API and `package_skill.py` accept only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`; any other field (for example `argument-hint`) fails with a hard error (source: extend-claude-with-skills.md).

### Per-directory placement in large repos

In a monorepo or large single-tree codebase, skills can also live under `<subdir>/.claude/skills/`, loading on demand by directory scope or by their `paths:` frontmatter glob (source: monorepos-and-large-repos.md). Skills below the start directory load the first time Claude reads or edits a file there, and `/add-dir` (v2.1.257+) loads them sooner; in a linked git worktree with no `.claude/skills` at its root, v2.1.277+ loads the main checkout's project skills (source: extend-claude-with-skills.md). `additionalDirectories` in settings grants file access only and loads no skills; `--add-dir` does (source: monorepos-and-large-repos.md). Which skills are in scope depends on the start directory: starting from the repository root, every touched subdirectory's skills accumulate as Claude reads files across the tree (source: monorepos-and-large-repos.md). When many skills exist, their descriptions are shortened in the listing, so lead each description with the request keywords most likely to trigger it (source: monorepos-and-large-repos.md). To find unused skills to retire, watch the OpenTelemetry `skill_activated` event (set `OTEL_LOG_TOOL_DETAILS=1`) and inspect its `invocation_trigger` attribute (source: monorepos-and-large-repos.md). See [[monorepo-large-codebase-setup]] for the full scoping setup.

## Progressive Disclosure

| Tier                             | Loaded When       | Budget        |
| -------------------------------- | ----------------- | ------------- |
| Metadata (name, description)     | Session start     | ~100 tokens   |
| Instructions (SKILL.md body)     | Skill activated   | <5,000 tokens recommended |
| Resources (references/, assets/) | Explicitly loaded | On-demand     |

The token figures come from the Agent Skills specification (source: agentskills-specification.md). Claude Code's own page now says only "under 500 lines" and has dropped the "(~5,000 tokens)" gloss (source: analysis-extend-claude-with-skills.md, Currency check 2026-10-11).

### Listing budget

Every skill name is always listed. The description budget scales at **1% of the context window**, not the 2% (with a 16,000-character fallback) that `research-claude-code-skills-format.md` and `analysis-extend-claude-with-skills.md` state; when the listing overflows, descriptions are dropped starting with the least-invoked skills. Raise it with `skillListingBudgetFraction` (e.g. `0.02`) or `SLASH_COMMAND_TOOL_CHAR_BUDGET`, or set low-priority skills to `"name-only"` in `skillOverrides` (source: extend-claude-with-skills.md; analysis-extend-claude-with-skills.md, Currency check 2026-10-11). `/doctor` estimates the listing's cost; `/skill-doctor` (v2.1.252+) reports per-skill context cost and usage and flags never-invoked skills (source: extend-claude-with-skills.md).

### Content lifecycle

An invoked skill's rendered content stays in the conversation for later turns and is not re-read, so write standing instructions rather than one-time steps. After auto-compaction Claude Code re-attaches the most recent invocation of each skill, the first 5,000 tokens of each, within a combined 25,000-token budget filled from the most recent skill, so older skills can drop out entirely (source: extend-claude-with-skills.md).

### Visibility overrides

The `skillOverrides` setting sets each skill to `"on"`, `"name-only"`, `"user-invocable-only"` or `"off"` without editing its SKILL.md; it does not affect plugin skills, and the `/skills` menu writes it for you (source: extend-claude-with-skills.md).

## Bundled Skills

Claude Code includes a set of bundled skills, such as `/doctor`, `/code-review`, `/batch`, `/debug`, `/loop`, and `/claude-api`; most are available in every session, a few depend on a feature (e.g. `/workflow-authoring` needs dynamic workflows), and the `disableBundledSkills` setting turns them off (source: extend-claude-with-skills.md). `/doctor` is a setup checkup (installation, unused extensions vs. context cost, `CLAUDE.md` files, permissions, usage); `/doctor prompt-audit` (v2.1.283+) audits instruction files for outdated or conflicting instructions (source: extend-claude-with-skills.md). Unlike most built-in commands — which execute fixed logic — bundled skills are **prompt-based**: they give Claude detailed instructions and let it orchestrate using its tools. Invoke them like any other skill, with `/` followed by the name.

### Run-and-verify triad

Three additional bundled skills launch your app and confirm changes against the running app instead of just tests:

| Skill                  | Purpose                                                                          |
| ---------------------- | -------------------------------------------------------------------------------- |
| `/run`                 | Launch and drive your app to see a change working                                |
| `/verify`              | Build and run your app to confirm a change works, without falling back to tests  |
| `/run-skill-generator` | Record a per-project launch recipe so `/run` and `/verify` stop re-discovering it |

`/run` and `/verify` infer the launch from project type and `README`/`package.json`/`Makefile`; `/run-skill-generator` captures the recipe as a project skill at `.claude/skills/run-<name>/` when the launch needs more than a standard start (database, env file, multi-step build). `/verify` can also record its own recipe at `.claude/skills/verify/SKILL.md`, and at the repo root that recorded skill replaces the bundled one (source: extend-claude-with-skills.md). When a personal/project/additional-directory skill named `verify` or `simplify` is in place and Claude can invoke it, Claude's commit instructions run it right before each commit except for docs or tests changes (v2.1.286+; bundled and plugin skills do not count) (source: extend-claude-with-skills.md).

## Invocation

- **Manual**: Type `/skill-name` in chat
- **Auto**: Claude decides based on description match
- **Plugin**: `/plugin-name:skill-name [arguments]`

## Key Practices

- Keep SKILL.md under **500 lines** (source: extend-claude-with-skills.md, research-claude-code-skills-format.md)
- Use `disable-model-invocation: true` for side-effect tasks (deploy, commit)
- Move large API docs to `references/` files, referenced from SKILL.md
- Test skills both ways: auto-invocation and manual with `/`
- Evaluate with a baseline: run realistic prompts in a fresh session with the skill on and off (`skillOverrides` `"off"`), or use `claude plugin eval` for plugin skills or the `skill-creator` plugin for a single skill; the two eval formats are not interchangeable (source: extend-claude-with-skills.md)
- Don't use skills for settings — use CLAUDE.md instead

## Related pages

- [[agent-skills-standard]]
- [[skill-authoring]]
- [[claude-code-plugins]]
- [[cursor-skills]]
- [[progressive-disclosure]]
- [[state-of-practice]] — what in the skills guidance is current vs. superseded
- [[monorepo-large-codebase-setup]]
- [[claude-code-commands]] — bundled skills surface as slash commands; the commands page is the canonical listing of all bundled skills
- [[claude-code-tools]] — the tools reference documents the Skill tool and its allowed-tools permission rule syntax
