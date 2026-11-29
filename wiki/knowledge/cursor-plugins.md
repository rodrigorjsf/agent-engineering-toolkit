# Cursor Plugins

**Summary**: Distributable packages that bundle rules, skills, agents, commands, hooks, and MCP servers for Cursor IDE — in two formats (Cursor Plugins and the open Agent Plugins standard), discoverable through the Cursor Marketplace and team marketplaces with access groups and installation modes, auto-discovery from default directories, and a submission/review pipeline.
**Sources**: plugins.md, plugin-full-reference.md, rules.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

## Two Formats

| Format | Manifest | Components |
| ------ | -------- | ---------- |
| **Agent Plugins** (open standard, agent-plugins.org) | `plugin.json` at the plugin root | Skills, MCP servers |
| **Cursor Plugins** | `.cursor-plugin/plugin.json` | Skills, MCP servers, rules, agents, commands, hooks, variables |

A spec-conformant Agent Plugin loads in Cursor. Cursor does **not** expand the standard's `${PLUGIN_ROOT}` and `${PLUGIN_DATA}` in `mcp.json`; use `${CURSOR_PLUGIN_ROOT}` (it also expands `${CLAUDE_PLUGIN_ROOT}`) in `command`, `args`, `env` values and `cwd` (source: plugins.md, plugin-full-reference.md). Cursor detects the format from the manifest; install flow is the same for both (source: plugins.md). The rest of this page covers Cursor Plugins.

Plugins also ship prebuilt **canvases** (shared setup templates, for example Hex Canvas and Atlassian Canvas) that open from an installed plugin in Customize (source: plugins.md).

## Plugin Structure

```
my-plugin/
├── .cursor-plugin/
│   └── plugin.json        (manifest — required)
├── rules/                  (auto-discovered .md/.mdc/.markdown files; the reference's own examples use .mdc; the source is inconsistent here: plugin-full-reference.md:161 lists all three extensions while :172 says "Rules are `.mdc` files", and project `.cursor/rules/` ignores plain `.md` per rules.md:44; see cursor-rules page)
├── skills/                 (auto-discovered SKILL.md directories)
├── agents/                 (auto-discovered .md/.mdc/.markdown files)
├── commands/               (auto-discovered .md/.mdc/.markdown/.txt files)
├── hooks/
│   └── hooks.json          (hook event definitions)
├── mcp.json                (MCP server definitions)
├── assets/                 (logos and static assets)
├── scripts/                (hook and utility scripts)
└── README.md
```

A `SKILL.md` at the plugin root is treated as a single-skill plugin, but only if there is no `skills/` directory and no manifest `skills` field (source: plugin-full-reference.md).

## Manifest (plugin.json)

Only `name` is required — a lowercase kebab-case identifier that starts and ends with an alphanumeric character (source: plugin-full-reference.md). The name may contain alphanumerics, hyphens and periods (for example `prompts.chat`). All other fields are optional.

| Field                                                          | Required | Description                                                             |
| -------------------------------------------------------------- | -------- | ----------------------------------------------------------------------- |
| `name`                                                         | Yes      | kebab-case identifier                                                   |
| `description`                                                  | No       | What the plugin does                                                    |
| `version`                                                      | No       | Semantic version                                                        |
| `author`                                                       | No       | `{name, email}`                                                         |
| `homepage` / `repository` / `license`                          | No       | URLs and license identifier                                             |
| `logo`                                                         | No       | Relative repo path (resolves to a `raw.githubusercontent.com` URL) or absolute URL |
| `keywords`                                                     | No       | Discovery tags                                                          |
| `rules`, `agents`, `skills`, `commands`, `hooks`, `mcpServers` | No       | Explicit component paths (auto-discovered from default dirs if omitted); `mcpServers` may be a path, inline config or array |
| `variables`                                                    | No       | JSON Schema declaring variable **names** only (see below)               |

When a manifest field **is** specified, it **replaces** folder discovery for that component — the default folder is not also scanned (source: plugin-full-reference.md).

### Variables

`variables` declares the names (and types/descriptions) of user-specified configuration such as an API token; the plugin never stores secret values. Team admins set values in the dashboard under **Plugins → Configure**. `mcp.json` holds only `${VAR}` placeholders that match schema properties (not shell `${env:...}`). The top level must be `{ "type": "object", "properties": {...} }`, and only a fixed set of JSON Schema keywords is accepted. Plugin-managed MCP config is read-only in the dashboard, and plugin MCP servers appear with a `plugin-<plugin>-<server>` prefix in approval prompts (source: plugin-full-reference.md). See [[cursor-mcp]].

## Distribution

| Channel              | Audience     | Access                     |
| -------------------- | ------------ | -------------------------- |
| **Marketplace**      | Public       | cursor.com/marketplace     |
| **Community**        | Public       | cursor.directory           |
| **Team Marketplace** | Organization | Dashboard → Plugins & MCPs |
| **Local**            | Developer    | `~/.cursor/plugins/local/` |

Every marketplace plugin is manually reviewed before listing, must be open source, and each update is reviewed before publishing (source: plugins.md). The state-of-practice summary notes plugin packaging has no evidence base beyond the vendor docs (source: state-of-practice-2026-11.md §6).

### Team Marketplaces

Available on Teams and Enterprise plans; they distribute Agent Plugins and Cursor Plugins through the same marketplace. Teams allows up to 1 team marketplace (the **Default** marketplace does not count toward that limit); Enterprise allows unlimited, and only Enterprise admins can add them (source: plugins.md). Import from Repo accepts GitHub, GitLab, Bitbucket and Azure DevOps URLs (source: plugins.md).

- **Access**: available to the whole team by default; admins can restrict to Organization Groups, which can sync membership from the identity provider via SCIM (source: plugins.md).
- **Installation modes** (replace the older Required/Optional wording): **Default Off** (developers choose), **Default On** (installed, can opt out), **Required** (always installed, cannot be uninstalled) (source: plugins.md).
- **Default marketplace**: connects shared plugins and Team MCP servers across Cursor; adding a Team MCP server does not install it for everyone. Removing a linked MCP plugin or deleting the marketplace can delete the Team MCP server for local users and Cloud Agents (source: plugins.md).
- **Publish a skill to your team**: members can publish a personal skill from `~/.cursor/skills/` to the Default marketplace (Customize → Skills → Publish). Installs are opt-in; one skill becomes one plugin; admins can turn member publishing off with **Allow Members to Publish** (on by default) (source: plugins.md). See [[cursor-skills]].
- **Keeping current**: GitHub imports can enable Auto Refresh (needs the Cursor GitHub App; re-index at most once every 10 minutes); running Cloud Agents keep the plugin versions they started with. **Serve marketplace from Cursor** lets members use a GitHub-imported marketplace without GitHub access to the source repo (source: plugins.md).

## Using the workspaceOpen Hook

A `workspaceOpen` hook can return plugin paths to load on workspace open, which is useful when the set of plugins depends on the workspace itself (source: plugins.md). The hook script registers plugin paths via the `pluginPaths` output array — see [[cursor-hooks]] for the App-lifecycle hook category and its schema.

## Multi-Plugin Repositories

Use `.cursor-plugin/marketplace.json` at the repo root. Required fields are `name`, `owner`, and `plugins`; the whole manifest file must be 10 MB or smaller (the earlier "max 500 entries" limit is not in the current source) (source: plugin-full-reference.md):

```json
{
  "name": "my-marketplace",
  "owner": {"name": "...", "email": "..."},
  "metadata": {"description": "...", "pluginRoot": "plugins/"},
  "plugins": [
    {"name": "plugin-a", "source": "plugin-a"},
    {"name": "plugin-b", "source": "plugin-b"}
  ]
}
```

For each entry, the parser looks for `<source>/.cursor-plugin/plugin.json`; if found, the per-plugin manifest is merged with the marketplace entry, with manifest values taking precedence (source: plugin-full-reference.md).

## Local Development

- Load locally: copy into `~/.cursor/plugins/local/my-plugin`, then restart Cursor or run **Developer: Reload Window**; either plugin format works (source: plugins.md)
- Symlinks in that folder load only when the target resolves to a directory inside the folder; a symlink pointing to a repo elsewhere is skipped (source: plugins.md). The older `ln -s /path/to/my-plugin ...` advice therefore only works for targets inside the folder
- Enterprise: **Allow Local Plugin Imports** (off by default) controls this and **Import from Disk**; an installed marketplace plugin of the same name takes precedence (source: plugins.md)
- Template: `github.com/cursor/plugin-template`
- Submit: `cursor.com/marketplace/publish`

## Submission Checklist

- Valid root `plugin.json` (Agent Plugin) or `.cursor-plugin/plugin.json` (Cursor Plugin) manifest with a unique kebab-case `name`
- Agent Plugins conform to the Agent Plugins schemas; Cursor Plugins using variables declare every `${VAR}` from `mcp.json` in the manifest schema
- Clear `description` and a `README.md`
- All rules, skills, agents, and commands carry proper frontmatter
- Logo committed to the repo and referenced by relative path (if provided)
- All manifest paths relative and valid (no `..`, no absolute paths)
- Tested locally
- For multi-plugin repos: `.cursor-plugin/marketplace.json` at the repo root with unique plugin names

## Hooks Reference

Plugins ship hooks via `hooks/hooks.json`. Available events span Agent hooks (including `preToolUse`, `postToolUse`, `subagentStart`, `subagentStop`, `preCompact`), Tab hooks (`beforeTabFileRead`, `afterTabFileEdit`), and the App-lifecycle `workspaceOpen` hook (source: plugin-full-reference.md). See [[cursor-hooks]] for the full event list and configuration schema.

## Related pages

- [[claude-code-plugins]]
- [[cursor-rules]]
- [[cursor-skills]]
- [[cursor-hooks]]
- [[cursor-mcp]]
- [[cursor-subagents]]
- [[state-of-practice]]
