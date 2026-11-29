# Claude Code Plugins

**Summary**: Distributable packages that bundle skills, agents, hooks, MCP/LSP servers, commands, and background monitors into a single installable unit with namespace isolation — the primary mechanism for sharing Claude Code extensions across teams and the community.
**Sources**: claude-create-plugin-doc.md, plugin-ref.md, plugin-components.md, plugin-cli-reference.md, plugin-marketplace-reference.md, analysis-claude-create-plugin-doc.md, research-claude-code-skills-format.md, monorepos-and-large-repos.md
**Last updated**: 2026-11-29

---

## Plugin Structure

```
my-plugin/
├── .claude-plugin/
│   └── plugin.json     (manifest — required)
├── skills/             (Agent Skills, as <name>/SKILL.md)
├── agents/             (Custom subagents)
├── hooks/
│   └── hooks.json      (Hook definitions)
├── commands/           (Legacy flat markdown commands — use skills/ for new plugins)
├── output-styles/      (Output style Markdown files)
├── themes/             (Theme JSON files)
├── workflows/          (Workflow .js files)
├── monitors/
│   └── monitors.json   (Background monitors)
├── bin/                (Executables added to the Bash PATH while enabled)
├── settings.json       (Default configuration)
├── .mcp.json           (MCP servers)
├── .lsp.json           (LSP servers)
└── README.md           (Documentation)
```

(source: plugin-ref.md "Standard layout"; `settings.json` per analysis-claude-create-plugin-doc.md)

> **Critical**: Components go at the plugin root, **not** inside `.claude-plugin/`. Only `plugin.json` lives inside `.claude-plugin/` (source: plugin-ref.md).

A `CLAUDE.md` at the plugin root is **not** loaded as context, and `claude plugin validate` warns when it finds one; to ship instructions, put them in a skill (source: plugin-ref.md, plugin-components.md). A plugin with `SKILL.md` at its root, no `skills/` and no `skills` key loads as a single skill; set `name` in its frontmatter, otherwise a marketplace install names the skill after its cache directory (source: plugin-ref.md, plugin-components.md). The plugin docs are now split across four mirrored files: `plugin-ref.md` is only the manifest reference; component behavior is in `plugin-components.md`, CLI commands in `plugin-cli-reference.md`, and marketplace entries and sources in `plugin-marketplace-reference.md`. `/en/plugins.md` now serves a "Plugins overview", and `claude-create-plugin-doc.md` mirrors the successor "Create a Claude Code plugin" page (source: claude-create-plugin-doc.md, plugin-ref.md).

## Plugin.json Manifest

The manifest is **optional**. Without it, Claude Code loads the components it finds in the standard layout; the plugin name comes from the marketplace entry, or from the directory name when loaded with `--plugin-dir`. Write a manifest for metadata, a component outside its default directory, `userConfig`, or an inline component definition. `name` is the only required key (source: plugin-ref.md).

Unrecognized **top-level** fields are stripped and the plugin still loads; `claude plugin validate` reports each as a warning, and `--strict` turns warnings into failures. Unknown keys inside a `userConfig` option, `channels` entry, `lspServers` config or `monitors` entry are different: those objects are strict, an unknown key is an error, and the plugin does not load (source: plugin-ref.md, plugin-cli-reference.md). The earlier wiki wording that unrecognized fields are "silently ignored" is superseded: they are stripped with a validate warning.

### Required field

| Field  | Required | Description                                       |
| ------ | -------- | ------------------------------------------------- |
| `name` | Yes      | Unique kebab-case identifier (namespace prefix)   |

### Metadata fields

| Field           | Required | Description                                                                                                                                      |
| --------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `displayName`   | No       | Human-readable name shown in the UI in place of `name`. May contain spaces and any casing; not used for namespacing or lookup. A `displayName` on the marketplace entry takes precedence (source: plugin-ref.md) |
| `description`   | No       | What the plugin does — shown in the plugin manager                                                                                               |
| `version`       | No       | Version string, not checked against semver. Setting it pins the plugin to that version until you change it (source: plugin-ref.md). The earlier claim that omitting it makes every commit a new version is not in the current mirrors — needs verification against the plugin loading page |
| `author`        | No       | `{name, email, url}` — attribution                                                                                                               |
| `homepage`      | No       | Documentation URL; must parse as a URL                                                                                                           |
| `repository`    | No       | Source code URL; not validated                                                                                                                   |
| `license`       | No       | SPDX identifier such as `MIT` or `Apache-2.0`                                                                                                    |
| `keywords`      | No       | Discovery tags array                                                                                                                             |
| `defaultEnabled`| No       | Whether the plugin starts enabled when the user has not set it in `enabledPlugins`; defaults to `true`. A plugin that an enabled plugin depends on starts enabled regardless; the entry's value overrides this one. A written `enabledPlugins` entry persists across updates (source: plugin-ref.md) |
| `engines`       | No       | Claude Code versions the plugin works on, as a semver range under `claude-code`. Requires v2.1.323+; v2.0.15 through v2.1.75 reject a manifest that has the field (source: plugin-ref.md) |
| `network`       | No       | Hosts the plugin reaches (`network.hosts`); `claude plugin validate` lists them, the field does not allow or block any host. Requires v2.1.328+ (source: plugin-ref.md) |
| `metadata`, `icon`, `documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` | No | `metadata` is free-form and not read by Claude Code. The other five feed Anthropic's directory listing and are ignored at load time; set them only in `plugin.json`, not in a marketplace entry (source: plugin-ref.md) |

### Component path fields

| Field                   | Type               | Behavior                                                             |
| ----------------------- | ------------------ | -------------------------------------------------------------------- |
| `skills`                | string or array    | **Adds to** the default `skills/` directory; `"."` names the plugin root |
| `commands`              | string, array or object map | **Replaces** default `commands/`; the object map keys a command name to `source` or `content` (exactly one) |
| `agents`                | string or array    | **Replaces** default `agents/`; `.md` files only, directories not accepted |
| `hooks`                 | string/array/object | **Merges** with `hooks/hooks.json`                                  |
| `mcpServers`            | string/array/object | **Merges** with `.mcp.json`; a later-declared server name replaces an earlier one; also takes `.mcpb`/`.dxt` bundle paths or `https://` URLs |
| `lspServers`            | string/array/object | **Merges** with `.lsp.json`                                         |
| `outputStyles`          | string or array    | **Replaces** default `output-styles/`                                |
| `workflows`             | string or array    | **Replaces** default `workflows/` (`.js` files)                      |
| `experimental.themes`   | string or array    | **Replaces** default `themes/`; a top-level `themes` key still loads with a validate warning |
| `experimental.monitors` | string or array    | **Replaces** default `monitors/monitors.json` (see below); a top-level `monitors` key still loads with a validate warning |
| `experimental.evals`    | string or array    | Directory of eval cases when not the default `evals/`                |
| `userConfig`            | object             | User-configurable values prompted at enable time                     |
| `channels`              | array              | Message channels, each bound to one of the plugin's MCP servers via `server` |
| `dependencies`          | array              | Other plugins that must be enabled; each entry `"name"`, `"name@marketplace"` or `{name, marketplace, version}` |

(source: plugin-ref.md)

All paths must be relative to the plugin root and start with `./` (`skills` also accepts `"."`; `mcpServers` also accepts an `https://` bundle URL). A path must resolve inside the plugin root and must exist, otherwise it does not load. When a manifest key replaces a default folder that also exists, `claude plugin list` and `/plugin` show `Default <folder>/ folder is ignored because the manifest sets "<key>"`; keep the default by listing it explicitly, e.g. `"commands": ["./commands/", "./extras/"]` (source: plugin-ref.md).

## Namespacing

Plugin components are automatically namespaced using the `name` field from `plugin.json` to prevent conflicts when multiple plugins are installed:

| Component | Invocation Pattern          | Example                  |
| --------- | --------------------------- | ------------------------ |
| Skills    | `/plugin-name:skill-name`   | `/code-tools:lint-check` |
| Commands  | `/plugin-name:command-name` | `/code-tools:format`     |
| Agents    | `plugin-name:agent-name` (subfolders join with colons, e.g. `my-plugin:review:security`) | `@agent-my-plugin:security-reviewer` |
| MCP servers | `plugin:<plugin>:<server>` in `/mcp`; tools are `mcp__plugin_<plugin>_<server>__<tool>` | `plugin:my-plugin:db` |

(source: plugin-components.md, plugin-ref.md)

This means two plugins can safely have skills with the same name — each is scoped by its plugin prefix. The plugin name from `plugin.json` determines the prefix; when a marketplace entry lists the plugin under a different `name`, `enabledPlugins` uses the entry name while components stay namespaced under the manifest name (source: plugin-ref.md). `name` must not contain spaces, `@`, `:` or path separators, and `claude plugin validate` errors on names that pass as Anthropic's own (e.g. starting with `claude-` or `anthropic-`, or equal to `claude-code`) (source: plugin-ref.md).

## `$ARGUMENTS` Placeholder

Skills in plugins can use `$ARGUMENTS` to capture text the user provides after the skill name:

```
/my-plugin:hello Alex
```

In this example, `"Alex"` becomes `$ARGUMENTS` inside the SKILL.md body. This enables parameterized skill invocation (not re-covered in the current plugin mirrors; see [[claude-code-skills]]).

## Background Monitors

Background monitors let a plugin watch logs, files, or external status and notify Claude as events arrive (source: claude-create-plugin-doc.md). Claude Code starts each monitor automatically when the plugin is active — no instruction needed. Add a `monitors/monitors.json` file at the plugin root with an array of monitor entries; what a monitor prints reaches Claude as notifications during the session (source: plugin-components.md):

```json
[
  {
    "name": "error-log",
    "command": "tail -F ./logs/error.log",
    "description": "Application error log"
  }
]
```

Monitor entries also support a `when` trigger: `"always"` (default — starts at session start and on plugin reload) or `"on-skill-invoke:<skill-name>"` (starts the first time the named skill in this plugin is dispatched). Variable substitution is available: `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}`, `${CLAUDE_PROJECT_DIR}`, `${user_config.*}`, and env vars. Monitors run only in interactive sessions (not with `-p`), in the session working directory, with full user permissions and outside the sandbox. A monitor `command` cannot reference `${user_config.*}` (it does not start) and monitor processes do not receive `CLAUDE_PLUGIN_OPTION_<KEY>`. On Bedrock, Claude Platform on AWS, Google Cloud's Agent Platform or Foundry, or with `DISABLE_TELEMETRY` / `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` set, monitors require v2.1.310+. Each entry is a strict object (`name`, `command`, `description` required). Disabling a plugin mid-session does not stop already-running monitors; they stop at session end (source: plugin-components.md, plugin-ref.md). The old v2.1.105+ figure is not in the current mirrors.

## User Configuration

The `userConfig` field in `plugin.json` declares values Claude Code prompts for when the plugin is enabled. Keys are letters, digits and underscores and cannot start with a digit; each value is a strict object with required `type` (one of `string`, `number`, `boolean`, `directory`, `file`), `title` and `description`, plus optional `sensitive` (masked, stored in the platform's secure credential store instead of `settings.json`), `required`, `default`, `options` (fixed list for a non-`multiple`, non-`sensitive` `string`, shown as a picker in `/config`; a plugin that declares `options` cannot load on versions before v2.1.271), `multiple` and `min`/`max` (for `number`). `${user_config.KEY}` is substituted in MCP and LSP server config, exec-form hook `args`, and skill and agent content (sensitive values become a placeholder in skill/agent content); `CLAUDE_PLUGIN_OPTION_<KEY>` is exported to hook processes (source: plugin-ref.md). **Correction**: monitor commands, shell-form hook commands and MCP `headersHelper` now **reject** `${user_config.*}` (the component fails with an error), because the value would be re-parsed by a shell; use exec-form `args` or read `CLAUDE_PLUGIN_OPTION_<KEY>` for hooks (source: plugin-ref.md). The dialog appears via `/plugin` install/enable or `/plugin configure`; `claude plugin install` never prompts but takes `--config KEY=VALUE`, and `claude plugin configure --values-stdin` saves values (source: plugin-components.md, plugin-cli-reference.md).

## Default Settings

A plugin can ship a `settings.json` at its root to apply default configuration when enabled. Only the `agent` and `subagentStatusLine` keys are honored (source: analysis-claude-create-plugin-doc.md, which supersedes the older "only `agent`" claim). Setting `agent` activates one of the plugin's custom agents as the main thread — applying its system prompt, tool restrictions, and model — letting a plugin change how Claude Code behaves by default. The remaining details (priority over `settings` in `plugin.json`, unknown keys ignored) are no longer in the current plugin mirrors and need verification.

## Themes

Plugins can ship color themes in `themes/` that appear in `/theme` alongside built-in presets. A theme is a JSON file with a `base` preset (`"dark"` or `"light"`) and a sparse `overrides` map of color tokens. Themes are an experimental component (`experimental.themes` in the manifest) and appear in `/theme` under the file's `name`. Plugin themes are read-only; editing one in `/theme` saves a copy in the user's own themes directory (source: plugin-components.md, plugin-ref.md). Output styles (`output-styles/<name>.md`, manifest key `outputStyles`) appear in `/output-style` as `<plugin>:<name>` (source: plugin-components.md).

## Code-Intelligence and LSP Plugins

Code-intelligence plugins that ship an LSP server (e.g. `typescript-lsp@claude-plugins-official`) let Claude replace brute-force file scans with language-server lookups — go-to-definition, find-references, and symbol search instead of reading whole trees (source: monorepos-and-large-repos.md). Enable them repo-wide via `enabledPlugins` so every contributor gets the same code intelligence (source: monorepos-and-large-repos.md). They require the language-server binary installed on each machine plus network access to the plugin host — GitHub by default, or an internal Git host on restricted networks (source: monorepos-and-large-repos.md).

LSP server optional fields beyond `command` and `extensionToLanguage` (source: plugin-ref.md):

| Field                   | Description                                                                               |
| ----------------------- | ----------------------------------------------------------------------------------------- |
| `args`                  | Command-line arguments                                                                    |
| `transport`             | `stdio` (default) or `socket`; Claude Code accepts `socket` but runs every server over stdio |
| `env`                   | Environment variables for the server process                                              |
| `initializationOptions` | Options passed during initialization                                                      |
| `settings`              | Settings via `workspace/didChangeConfiguration`                                           |
| `diagnostics`           | `false` to keep code navigation but suppress automatic diagnostic injection after edits   |
| `startupTimeout`        | Max ms to wait for server startup                                                         |
| `maxRestarts`           | Maximum restart attempts before giving up                                                 |
| `workspaceFolder`       | Workspace folder path for the server                                                      |
| `shutdownTimeout`       | Ms to wait for graceful shutdown before the process is terminated                         |
| `requestTimeout`        | Ms to wait for a request answer; defaults to `60000`. Requires v2.1.288+                  |
| `restartOnCrash`        | Defaults to `true`; `false` leaves a crashed server stopped                               |

`command` and `extensionToLanguage` are required; an unknown key in an `lspServers` config fails validation (source: plugin-ref.md).

Available official LSP plugins: `pyright-lsp` (Python/Pyright), `typescript-lsp` (TypeScript LS), `rust-analyzer-lsp` (Rust).

Plugins (and MCP code-search/RAG servers) also centralize project conventions when per-directory `CLAUDE.md` layering stops scaling — when files drift, go stale, or have no root owner — by moving conventions into on-demand mechanisms rather than always-loaded memory (source: monorepos-and-large-repos.md). Plugin skills use the `plugin-name:skill-name` namespace, so conventions packaged this way never collide across installed plugins (source: monorepos-and-large-repos.md). See [[monorepo-large-codebase-setup]] for scoping Claude to the part of a large tree a task touches.

## Installation Scopes

When you install a plugin, you choose a scope (source: plugin-ref.md):

| Scope     | Settings file                   | Use case                                                  |
| --------- | ------------------------------- | --------------------------------------------------------- |
| `user`    | `~/.claude/settings.json`       | Personal plugins across all projects (default)            |
| `project` | `.claude/settings.json`         | Team plugins shared via version control                   |
| `local`   | `.claude/settings.local.json`   | Project-specific plugins, gitignored                      |
| `managed` | Managed policy settings         | Org-wide plugins; `claude plugin update` accepts `managed`, but it is the one scope you can update but not install to (source: plugin-cli-reference.md) |

## Skills-Directory Plugins

Any folder under a skills directory that contains a `.claude-plugin/plugin.json` manifest is loaded as a plugin named `<name>@skills-dir` on the next session, with no marketplace and no install step, unless an administrator has blocked skills-directory plugins via managed settings. Scaffold one with `claude plugin init` (source: claude-create-plugin-doc.md, plugin-cli-reference.md).

A skills directory tree can contain three distinct things:

| What you have | What it is |
| ------------- | ---------- |
| `<skills-dir>/foo/SKILL.md` with no manifest | A plain skill named `foo` |
| `<skills-dir>/foo/.claude-plugin/plugin.json` | A plugin `foo@skills-dir` |
| `<plugin>/skills/bar/SKILL.md` | A skill `bar` packaged inside a plugin |

Project-scope skills-directory plugins (`<cwd>/.claude/skills/`) load only after the workspace trust dialog and have restrictions: MCP servers need per-server approval, LSP servers require workspace trust, and background monitors do not load. Personal-scope plugins (`~/.claude/skills/`) have none of these restrictions. This restriction detail was sourced to the old plugin reference and is not in the current mirrors; verify against the plugin loading page.

## Plugin Caching and File Resolution

Marketplace plugins are copied to a plugin cache rather than used in-place, and each version has its own cache directory, so `${CLAUDE_PLUGIN_ROOT}` changes on update and state must not be written there (source: plugin-components.md). The cache path, the 7-day retention of previous version directories, and the symlink-dereferencing rules were stated in the old plugin reference; they now live on the plugin loading page, which is not mirrored, so treat them as unverified. Component paths must resolve inside the plugin root: a path that escapes it (`..`) does not load and `claude plugin validate` reports `Path contains ".." which could be a path traversal attempt` (source: plugin-ref.md). For the `command` plugin source, in `link` mode a top-level symlink that points outside the printed directory fails the install (source: plugin-marketplace-reference.md).

## CLI Commands Reference

```
claude plugin init <name> [--with skills,agents,hooks,mcp,lsp,output-style,channel] [-f]
claude plugin install <plugin> [-s user|project|local] [--config key=value] [--marketplace <source>] [-y] [--json]
claude plugin uninstall <plugin> [-s scope] [--keep-data] [--prune] [-y]
claude plugin prune [-s scope] [--dry-run] [-y]
claude plugin enable <plugin> [-s scope]
claude plugin disable [plugin] [-a] [-s scope]
claude plugin update <plugin> [-s user|project|local|managed] [-y]
claude plugin list [--json] [--available]
claude plugin details <plugin>
claude plugin configure <plugin@marketplace> [--values-stdin] [--json]
claude plugin restore-set-aside <plugin@marketplace> [--discard]
claude plugin tag [path] [--push] [--dry-run]
claude plugin validate <path> [--strict] [--json]
claude plugin eval [target]        # also: eval init
claude plugin test [directory]     # mods only
claude plugin marketplace add|list|remove|update
```

(source: plugin-cli-reference.md; `claude plugins` is an alias for `claude plugin`)

Key behaviors (source: plugin-cli-reference.md):
- Exit codes: `0` success, `1` failure; `validate` adds `2` for an unexpected error. `--scope` takes `user`, `project`, `local`; `update` also takes `managed`.
- `plugin init` scaffolds at `~/.claude/skills/<name>/` and loads as `<name>@skills-dir` automatically
- `plugin install` runs a command-source plugin's install command only after `Run this command now? [y/N]`; `-y` is ignored when Claude runs the command through its Bash tool, and without a TTY and without `-y`/`--accept-command` the install is refused with exit `1`. `--json` requires v2.1.268+, `--marketplace` requires v2.1.292+
- `plugin uninstall` deletes the plugin's options, secrets and `${CLAUDE_PLUGIN_DATA}` directory when it leaves the last scope; `--keep-data` preserves the data directory
- `plugin prune` (alias `autoremove`) removes auto-installed dependencies no longer required by any installed plugin and never removes a plugin you installed yourself. The earlier "requires v2.1.121+" figure is not in the current mirror
- `plugin enable` / `disable` auto-detect scope in the order local, project, user; disabling fails when another enabled plugin depends on the target. Already-in-state returns exit `1`
- `plugin details` prints a component inventory and projected always-on token cost per plugin
- `plugin tag` creates an annotated tag `<name>--v<version>` after checking that `plugin.json` and the marketplace entry agree on version
- `plugin validate --strict` treats warnings (unrecognized fields, missing metadata) as errors (useful in CI); it also checks MCP server entries from v2.1.281+ (source: plugin-ref.md, plugin-components.md)
- `plugin eval` runs a plugin's eval cases in isolated sessions, by default also without the plugin as a baseline; requires v2.1.269+ (source: plugin-cli-reference.md)
- Session-only loading: `--plugin-dir` takes a directory, `.zip` archive or folder of plugins (folder requires v2.1.265+) (source: claude-create-plugin-doc.md); `--plugin-url` fetches a `.zip`; `CLAUDE_CODE_PLUGIN_DIRS` loads plugins without a flag. They appear as `<name>@inline` and an administrator can block them with `disableSideloadFlags`

## Distribution

### Three-Layer Extensibility

1. **Standalone skills** — Individual SKILL.md directories
2. **Plugins** — Bundled packages of skills, agents, hooks, monitors
3. **Marketplaces** — Catalogs of plugins (`.claude-plugin/marketplace.json`)

### Installation Sources

A marketplace entry's `source` is a relative path or one of: `github` (`repo`, `ref`, `sha`), `url` (any git URL), `git-subdir` (one subdirectory via sparse checkout), `npm` (package or tarball, unpacked without running install scripts), `archive` (zip over HTTPS with `sha256`), or `command` (a directory printed by a command Claude Code runs on the user's machine) (source: plugin-marketplace-reference.md). `ref` is a branch or tag; `sha` is a full 40-character commit SHA and wins when both are set (source: plugin-marketplace-reference.md). A `strict` entry field (default `true`) decides whether the entry's component fields (`commands`, `agents`, `skills`, `hooks`, `outputStyles`, `themes`) are appended to the plugin's own `plugin.json`; with `strict: false` and any of them declared alongside a `plugin.json`, the plugin fails to load with `conflicting manifests` (source: plugin-marketplace-reference.md, plugin-ref.md). Names such as `claude-plugins-official`, `claude-community` and `anthropic-marketplace` are reserved and cannot be used for your own marketplace (source: plugin-marketplace-reference.md).

### Anthropic Marketplaces and Directory

Anthropic runs official (`claude-plugins-official`), community (`claude-community`) and demo marketplaces, and "official marketplace" submission has been replaced by "Submit to Anthropic's directory" (paid claude.ai plan, developer portal) (source: analysis-claude-create-plugin-doc.md). After review, a submitted plugin can be added on claude.ai and in Cowork and reaches Claude Code through the person's account (source: claude-create-plugin-doc.md). Run `claude plugin validate` locally before submitting. The directory reads `icon`, `documentationUrl`, `supportUrl`, `privacyPolicyUrl` and `termsOfServiceUrl` from `plugin.json` (source: plugin-ref.md). Anthropic's `plugin-dev` plugin in `claude-plugins-official` adds skills and agents for authoring components (source: claude-create-plugin-doc.md).

The earlier wiki text described `anthropics/claude-plugins-community`, the in-app submit forms at `claude.ai/settings/plugins/submit` and `platform.claude.com/plugins/submit`, SHA pinning and nightly catalog sync. Those details came from the pre-split create page and are not in the current mirrors; treat them as unverified.

## Environment Variables

| Variable                | Scope                   | Description                                                       |
| ----------------------- | ----------------------- | ----------------------------------------------------------------- |
| `${CLAUDE_PLUGIN_ROOT}` | Plugin runtime          | Plugin installation directory (use for referencing bundled files) |
| `${CLAUDE_PLUGIN_DATA}` | Plugin runtime          | Persistent data directory for plugin state                        |
| `${CLAUDE_PROJECT_DIR}` | Plugin runtime          | Project root; resolves in hook, MCP stdio and LSP configs         |
| `CLAUDE_PLUGIN_OPTION_<KEY>` | Hook processes     | Each `userConfig` value, `<KEY>` uppercased                       |

(source: plugin-ref.md) `${CLAUDE_PLUGIN_DATA}` resolves to `~/.claude/plugins/data/<id>/`, created on first reference and kept across updates. These variables are **not** present in the environment of commands Claude runs through the Bash tool; in skill, command and agent content write the `${...}` reference in the Markdown body and Claude Code substitutes it inline (source: plugin-ref.md). The old table also listed `$CLAUDE_ENV_FILE` (SessionStart hooks); it is not in the plugin mirrors now — see [[claude-code-hooks]]. Monitor commands get substitution but no exported variables. In shell-form hooks and monitor commands, wrap the variable in double quotes; exec form with `args` needs no quoting (source: plugin-ref.md).

## Plugin Security Constraints

Agents bundled in plugins operate in a restricted security context:

| Frontmatter Field | Behavior in Plugin Context |
| ----------------- | -------------------------- |
| `hooks`           | **Ignored**                |
| `mcpServers`      | **Ignored**                |
| `permissionMode`  | **Ignored**                |
| `initialPrompt`   | **Ignored** (new in the current docs) |

Supported plugin-agent fields are `name`, `description`, `model`, `effort`, `maxTurns`, `autoCompactWindow`, `tools`, `disallowedTools`, `skills`, `memory`, `background`, `omitClaudeMd`, `isolation` (only `"worktree"`), `color`, and the `cacheTtl` key of `experimental`. An agent file cannot add hooks or MCP servers on its own; declare them as plugin hooks and MCP servers instead. Frontmatter that does not parse still loads the agent with every field ignored, named after the file (source: plugin-components.md).

These restrictions prevent published plugins from escalating privileges. **Workaround**: Copy the agent file to `.claude/agents/` or `~/.claude/agents/` to use these fields outside the plugin sandbox; the plugin mirrors now advise declaring hooks and MCP servers at plugin level instead (source: plugin-components.md).

## Development Workflow

### Local Testing

1. Create plugin structure with manifest
2. Test locally: `claude --plugin-dir ./my-plugin`
3. Reload without restarting: `/reload-plugins`
4. Use `--plugin-dir` multiple times for multi-plugin testing; `--plugin-dir` at a marketplace root loads nothing and shows no error, point it at the plugin root (source: claude-create-plugin-doc.md)
5. A plugin in `~/.claude/skills/` (via `claude plugin init`) loads every session without the flag

### Override Behavior

A session-only plugin (loaded via `--plugin-dir` or `--plugin-url`) overrides an installed plugin with the same name for that session. The installed copy loads instead if the session-only copy was disabled with `claude plugin disable <name>@inline`, or if managed settings lock that plugin name (source: plugin-cli-reference.md).

### Debugging

- Check plugin structure matches the expected layout
- Test components individually (skills, hooks, agents)
- Verify namespace doesn't conflict with other installed plugins
- Run `claude plugin validate ./my-plugin` (add `--strict` in CI) and check the `/plugin` **Errors** tab and `claude plugin list` for load errors (source: plugin-ref.md, claude-create-plugin-doc.md)

## Key Practices

- Use semantic versioning for releases (not enforced: `version` is not checked against semver)
- Include README.md with installation and usage instructions
- Test with other plugins to ensure no namespace conflicts
- Use skills directory (not commands) for new capabilities
- Keep plugin `name` short and descriptive — it becomes the namespace prefix
- Test all components together via `--plugin-dir` before publishing

## Related pages

- [[claude-code-skills]]
- [[claude-code-hooks]]
- [[claude-code-subagents]]
- [[cursor-plugins]]
- [[agent-skills-standard]]
- [[monorepo-large-codebase-setup]]
- [[claude-code-commands]] — `/plugin` and `/reload-plugins` are the interactive plugin management entry points
- [[claude-code-env-vars]] — `CLAUDE_CODE_PLUGIN_CACHE_DIR`, `CLAUDE_CODE_PLUGIN_GIT_TIMEOUT_MS`, `CLAUDE_CODE_PLUGIN_PREFER_HTTPS`, `CLAUDE_CODE_PLUGIN_SEED_DIR`, `CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL`, `CLAUDE_CODE_SYNC_PLUGIN_INSTALL`, and `FORCE_AUTOUPDATE_PLUGINS` are documented there
- [[claude-code-mcp]] — plugin MCP servers auto-connect on session start; see the MCP page for transport and authentication details
- [[claude-code-tools]] — `ListMcpResourcesTool`, `ReadMcpResourceTool`, `ToolSearch`, `WaitForMcpServers`, and the Monitor tool's plugin-declared monitors feature
