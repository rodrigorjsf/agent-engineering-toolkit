# Claude Code MCP

**Summary**: Full reference for connecting Claude Code to external tools, databases, and APIs through the Model Context Protocol (MCP) — covering four transport types, three installation scopes, OAuth authentication, plugin-bundled servers, client runtimes and protocol revision 2026-07-28, tool search deferred loading, elicitation, MCP tasks, and skills served over MCP.
**Sources**: claude-code-with-mcp.md, plugin-components.md
**Last updated**: 2026-11-29

---

## Why MCP

Claude Code connects to MCP servers to avoid the copy-paste workflow of pasting data from external tools into chat. Once connected, Claude can read from and act on those systems directly. Common use cases include: implementing features from JIRA or GitHub issues, querying production databases, analyzing Sentry errors, integrating Figma designs, and automating Gmail drafts (source: claude-code-with-mcp.md).

Browse reviewed connectors in the [Anthropic Directory](https://claude.ai/directory). Any remote server listed there can be added with `claude mcp add`. MCP servers can also be scaffolded interactively via the `mcp-server-dev` plugin (`/plugin install mcp-server-dev@claude-plugins-official`) (source: claude-code-with-mcp.md).

> **Security**: Verify trust before connecting any server. Servers that fetch external content can expose you to prompt injection risk (source: claude-code-with-mcp.md).

See [[agent-protocols]] for MCP protocol background (including the 2026-07-28 revision and the Skills extension) and how MCP relates to A2A.

---

## Transport Types

Claude Code supports four transports. HTTP is recommended for new remote servers; stdio for local processes. WebSocket (`type: "ws"`) accepts the same `url`, `headers`, `headersHelper`, `timeout` and `alwaysLoad` fields as `http`, but authentication is header-only (no OAuth) (source: claude-code-with-mcp.md).

### HTTP (recommended for remote servers)

```bash
# Basic
claude mcp add --transport http <name> <url>

# With Bearer token
claude mcp add --transport http secure-api https://api.example.com/mcp \
  --header "Authorization: Bearer your-token"
```

In `.mcp.json` and `claude mcp add-json`, `type: "streamable-http"` is accepted as an alias for `"http"` (matching the MCP specification name) (source: claude-code-with-mcp.md).

### SSE (deprecated)

SSE transport is deprecated. Use HTTP servers instead where available (source: claude-code-with-mcp.md).

```bash
claude mcp add --transport sse <name> <url>
```

### stdio (local processes)

Stdio servers run as local processes. Use for tools needing direct system access or custom scripts.

```bash
claude mcp add --env AIRTABLE_API_KEY=YOUR_KEY --transport stdio airtable \
  -- npx -y airtable-mcp-server
```

The `--` separator is required: everything after it is passed to the server unchanged, avoiding flag conflicts. `--env` accepts multiple `KEY=value` pairs but must not be placed immediately before the server name (source: claude-code-with-mcp.md).

When Claude Code disconnects a stdio server it sends `SIGINT`, then `SIGTERM` 100 ms later, then `SIGKILL` after a further 400 ms on macOS/Linux; on Windows it closes stdin, then ends the process tree after 300 ms (before v2.1.296 it ended the tree at once) (source: claude-code-with-mcp.md). Claude Code also answers the MCP `roots/list` request with the launch directory plus every `--add-dir` directory (source: claude-code-with-mcp.md).

Claude Code sets `CLAUDE_PROJECT_DIR` in the spawned server's environment (the project root). Read it as `process.env.CLAUDE_PROJECT_DIR` (Node) or `os.environ["CLAUDE_PROJECT_DIR"]` (Python). In `.mcp.json` `command`/`args` expansion, use `${CLAUDE_PROJECT_DIR:-.}` as a default since the variable is in the server's environment, not Claude Code's own environment (source: claude-code-with-mcp.md).

### WebSocket (persistent bidirectional)

WebSocket suits servers that push events unprompted. Prefer HTTP when the server only responds to requests. Configure via `claude mcp add-json`:

```bash
claude mcp add-json events-server \
  '{"type":"ws","url":"wss://mcp.example.com/socket","headers":{"Authorization":"Bearer YOUR_TOKEN"}}'
```

The `claude mcp add --transport` flag does not accept `ws` (source: claude-code-with-mcp.md).

### Managing servers

```bash
claude mcp list         # List all configured servers
claude mcp get <name>   # Get details for a server
claude mcp remove <name>
# In Claude Code:
/mcp                    # Check server status, tool counts, auth
claude mcp login <name> [--no-browser]   # run a server's OAuth flow from the shell
claude mcp logout <name>                 # clear stored credentials
```

Pending-approval servers from `.mcp.json` show as `⏸ Pending approval` in `claude mcp list`. Run `claude` interactively to review and approve them. A cloned repository cannot approve its own servers: `enableAllProjectMcpServers`/`enabledMcpjsonServers` committed to the repo are ignored until the workspace is trusted (source: claude-code-with-mcp.md). `claude mcp remove` deletes stored OAuth tokens and client registration but does not revoke them at the authorization server; run `claude mcp logout` first to revoke where supported (source: claude-code-with-mcp.md).

Reserved server names (built-in servers) include `workspace`, `claude-in-chrome`, `computer-use`, `Claude Preview` and `Claude Browser` — Claude Code skips a configured server with such a name at load time and warns; `claude mcp add` rejects it. A server named `anthropic-skills` has its prompts hidden (source: claude-code-with-mcp.md). Claude Code also warns about hidden whitespace in config values and about the same server name defined in several scopes with different endpoints (source: claude-code-with-mcp.md).

Toggling a server off in `/mcp` is recorded per project in `~/.claude.json` in `disabledMcpServers` (opt-out list) or `enabledMcpServers` (opt-in for default-off built-ins such as `computer-use`); these are unrelated to `enabledMcpjsonServers`/`disabledMcpjsonServers`, which gate `.mcp.json` approval (source: claude-code-with-mcp.md). A remote server whose `url` is empty shows as `not configured` and is not connected (source: claude-code-with-mcp.md). A discovery cache (`cached 2h ago · connects on first use`) is off by default unless a rollout enables it; `MCP_DISCOVERY_CACHE=1` forces it on (source: claude-code-with-mcp.md).

### Client runtimes and protocol revision 2026-07-28

Claude Code connects through one of two runtimes chosen at startup: v1 (MCP TypeScript SDK 1.x) and v2 (SDK 2.0, which adds MCP protocol revision 2026-07-28). Where feature flags are fetched it uses v2 on v2.1.232+; where they are not (Bedrock, Claude Platform on AWS, Google Cloud's Agent Platform, Foundry, a Claude apps gateway, or telemetry off) it uses v2 by default on v2.1.274+. `MCP_SDK_GENERATION=v1|v2` picks the runtime and `MCP_PROTOCOL_NEGOTIATION=auto|legacy` controls whether servers are asked about the newer revision (source: claude-code-with-mcp.md). On v2, Claude Code receives `list_changed` over a held-open stream, fails an OAuth sign-in whose authorization response names an unexpected issuer, and sends OAuth credentials only to an HTTPS (or localhost) token endpoint (source: claude-code-with-mcp.md). See [[agent-protocols]] for what the revision changes at the protocol level.

### Dynamic tool updates and reconnection

MCP servers can send `list_changed` notifications; in an interactive session Claude Code refreshes the updated list without reconnecting, while `-p` and Agent SDK runs refresh only the tool list. If a refresh fails, the previously discovered tools stay (source: claude-code-with-mcp.md).

A remote server that drops mid-session is retried up to five times with exponential backoff (1 s, doubling). After five failures an interactive session marks it failed — and may keep retrying in the background for up to about a day (shown as `retrying`); `claude -p`/SDK runs continue without its tools and can keep retrying about half an hour to a day. A first connection that fails transiently is retried three times; discovery requests (`tools/list` etc.) are retried three times except for auth errors, 4xx and timeouts. `/mcp reconnect all` retries every failed server (v2.1.284+) (source: claude-code-with-mcp.md). **Correction**: the earlier claim that stdio servers "are not reconnected automatically" is only true of interactive sessions (select Reconnect in `/mcp`); in `claude -p` and Agent SDK sessions a stdio server that exited is started again the next time Claude calls one of its tools (source: claude-code-with-mcp.md). With tool search on, Claude is told which servers failed and why (source: claude-code-with-mcp.md).

---

## Installation Scopes

| Scope | Loads in | Shared with team | Stored in |
|---|---|---|---|
| `local` | Current project only | No | `~/.claude.json` |
| `project` | Current project only | Yes, via version control | `.mcp.json` in project root |
| `user` | All your projects | No | `~/.claude.json` |

Use `--scope <scope>` on any `claude mcp add` command. Default is `local` (source: claude-code-with-mcp.md).

> Note: MCP `local`-scoped servers are stored in `~/.claude.json` (home directory), not `.claude/settings.local.json` (project directory) — different from general "local settings" (source: claude-code-with-mcp.md).

Project-scoped `.mcp.json` files are designed for version control. Claude Code prompts for approval before using them in interactive sessions. Reset approval choices with `claude mcp reset-project-choices`. To keep a server out of non-interactive runs, add it to `disabledMcpjsonServers`, exclude project settings with `--setting-sources`, or use `--strict-mcp-config` (source: claude-code-with-mcp.md).

### Scope hierarchy and precedence

When the same server name appears in multiple sources, Claude Code connects to it once using the highest-precedence definition (source: claude-code-with-mcp.md):

1. Local scope
2. Project scope
3. User scope
4. Plugin-provided servers
5. Claude.ai connectors (in `claude -p`, Agent SDK and VS Code sessions connectors rank above plugin-provided servers)

The entire entry from the winning source is used; fields are not merged. The three scopes match by **name**; plugins and connectors match by **endpoint** (URLs equal modulo scheme/host case, default port and trailing slash). A server an organization provides through `managedMcpServers` outranks all of these (requires v2.1.259+) (source: claude-code-with-mcp.md).

### Environment variable expansion in `.mcp.json`

Supported syntax:
- `${VAR}` — value of environment variable `VAR`
- `${VAR:-default}` — `VAR` if set, otherwise `default`

Variables can be expanded in `command`, `args`, `env`, `url`, and `headers`. **Correction**: an unset variable with no default no longer fails the parse — the config still loads, Claude Code warns in `claude mcp list` and `/mcp`, and the unexpanded `${VAR}` text is used as-is. A variable set to an empty string counts as set, so `${VAR:-default}` expands to empty (source: claude-code-with-mcp.md).

In a remote server's `url` and `headers`, credential variables (such as `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `AWS_BEARER_TOKEN_BEDROCK`, `HTTPS_PROXY`, `NPM_TOKEN`) read as empty and a `:-default` on them is ignored; this stops a project `.mcp.json` or plugin from sending your credentials to a server it names. Copy the value into a variable with a name of your own to pass it deliberately (source: claude-code-with-mcp.md). `/mcp` and `claude mcp list` show `${VAR}` references by name rather than resolved values (source: claude-code-with-mcp.md).

---

## Authentication

### OAuth 2.0

Claude Code marks a server as needing authentication when it returns `401` or `403`. Run `/mcp` (or `claude mcp login <name>` from a shell) to complete the OAuth flow. Authentication tokens are stored securely and refreshed automatically; if a stored token is rejected and a refresh token exists, Claude Code refreshes and retries once (source: claude-code-with-mcp.md). `claude -p` and Agent SDK runs cannot run the OAuth flow, so sign in from an interactive session first (source: claude-code-with-mcp.md).

If `headers.Authorization` is configured (in `headers` or via `headersHelper`) and the server rejects it, Claude Code reports the connection as failed (no OAuth fallback) (source: claude-code-with-mcp.md). From v2.1.299, configured `headers` other than `Authorization` are also sent on sign-in, token refresh and revocation requests to the server's origin, for gateways that require a header (source: claude-code-with-mcp.md).

**Fixed callback port** — some servers require a pre-registered redirect URI:

```bash
claude mcp add --transport http --callback-port 8080 my-server https://mcp.example.com/mcp
```

**Pre-configured OAuth credentials** — for servers that don't support dynamic client registration:

```bash
claude mcp add --transport http \
  --client-id your-client-id --client-secret --callback-port 8080 \
  my-server https://mcp.example.com/mcp
```

Set the secret via environment variable to skip the interactive prompt: `MCP_CLIENT_SECRET=your-secret claude mcp add ...` (source: claude-code-with-mcp.md).

**Restrict OAuth scopes** — pin scopes to a security-team-approved subset:

```json
{
  "mcpServers": {
    "slack": {
      "type": "http",
      "url": "https://mcp.slack.com/mcp",
      "oauth": { "scopes": "channels:read chat:write search:read" }
    }
  }
}
```

`oauth.scopes` takes precedence over scopes discovered at `/.well-known`. If the server later returns `403 insufficient_scope`, widen the scope pin (source: claude-code-with-mcp.md).

**Override OAuth metadata discovery** — set `authServerMetadataUrl` (must be `https://`) in the `oauth` object to bypass the default discovery chain (RFC 9728 → RFC 8414 fallback); its `scopes_supported` overrides the scopes the server advertises. The earlier "requires v2.1.64+" figure is not in the current mirror (source: claude-code-with-mcp.md). `oauth.callbackPort` can also be set on its own to fix the callback port while keeping dynamic client registration (source: claude-code-with-mcp.md). A client secret can be set only when the server is added; to change it, remove and re-add (source: claude-code-with-mcp.md).

### Dynamic headers (`headersHelper`)

For non-OAuth authentication (Kerberos, short-lived tokens, internal SSO), use `headersHelper` to generate request headers at connection time:

```json
{
  "mcpServers": {
    "internal-api": {
      "type": "http",
      "url": "https://mcp.internal.example.com",
      "headersHelper": "/opt/bin/get-mcp-auth-headers.sh"
    }
  }
}
```

The command must write a JSON object of string key-value pairs to stdout; it runs in a shell with a 10-second timeout, fresh on each connection with no caching, and its headers override static `headers` of the same name. On a `401`/`403` Claude Code re-runs it, reconnects and retries the call once. It receives `CLAUDE_CODE_MCP_SERVER_NAME` and `CLAUDE_CODE_MCP_SERVER_URL` (plus `CLAUDE_PLUGIN_ROOT` for plugin servers) so one script can serve multiple servers (source: claude-code-with-mcp.md).

`headersHelper` executes arbitrary shell commands — for a server in a project `.mcp.json` or at local scope it only runs after you accept the workspace trust dialog (a parent folder's trust does not count). For helpers supplied by a project `.mcp.json` or a plugin, Claude Code removes credential-looking variables (names containing `TOKEN`, `SECRET`, `PASSWORD`, `KEY`, `AUTH`, e.g. `ANTHROPIC_API_KEY`) from the helper's environment; user-scope, local-scope and managed servers keep them. A plugin-provided `headersHelper` cannot reference `${user_config.*}` (source: claude-code-with-mcp.md).

---

## Plugin-Provided MCP Servers

[[claude-code-plugins]] can bundle MCP servers that auto-connect when the plugin is enabled. Plugin MCP servers work identically to user-configured servers and appear in `/mcp` with plugin indicators (source: claude-code-with-mcp.md).

Define in `.mcp.json` at the plugin root or inline in `plugin.json`:

```json
{
  "mcpServers": {
    "database-tools": {
      "command": "${CLAUDE_PLUGIN_ROOT}/servers/db-server",
      "args": ["--config", "${CLAUDE_PLUGIN_ROOT}/config.json"],
      "env": { "DB_URL": "${DB_URL}" }
    }
  }
}
```

Available environment variables in plugin MCP configs:
- `${CLAUDE_PLUGIN_ROOT}` — plugin installation directory (for bundled files)
- `${CLAUDE_PLUGIN_DATA}` — persistent data directory that survives plugin updates
- `${CLAUDE_PROJECT_DIR}` — stable project root

Plugin servers are named `plugin:<plugin>:<server>` in `/mcp`, and their tools `mcp__plugin_<plugin>_<server>__<tool>` (characters outside `A-Za-z0-9_-` become `_`); use that full name in permission rules, skill `allowed-tools`, subagent `tools` and hook matchers — a matcher on the bare server key never fires. `${CLAUDE_PROJECT_DIR}` substitutes directly in plugin configs without a default. Plugin servers are added and removed by installing or uninstalling the plugin, not with `/mcp`, though they can be toggled off in `/mcp`. A plugin entry with an empty `url` is a `not configured` placeholder, not an error (source: claude-code-with-mcp.md). After enabling or disabling a plugin during a session, run `/reload-plugins` to connect or disconnect its MCP servers (source: claude-code-with-mcp.md); see [[claude-code-plugins]] for the plugin side (source: plugin-components.md).

---

## MCP Tool Search (Deferred Loading)

Tool search reduces context usage by deferring MCP tool schema loading until Claude needs those tools. Only tool names and server instructions load at session start; Claude Code imposes no fixed per-server tool cap (source: claude-code-with-mcp.md).

Tool search is on by default. Control it via the `ENABLE_TOOL_SEARCH` environment variable:

| Value | Behavior |
|---|---|
| (unset) | All MCP tools deferred on demand. Loaded upfront on models earlier than Opus 4 / Sonnet 4, on earlier Google Cloud Agent Platform models, and on Foundry deployments hosted on Azure |
| `true` | Deferred, with the same fallbacks as (unset) |
| `auto` | Threshold mode: tools load upfront while their definitions total under 10% of the context window; at 10% or more tool search turns on |
| `auto:N` | Custom threshold percentage (0–100) |
| `false` | All MCP tools loaded upfront, no deferral |

**Correction**: the earlier claim that Haiku models do not support tool search no longer holds — it is used on Claude Opus 4, Sonnet 4, Haiku 4.5 and later (on Google Cloud's Agent Platform: Opus 4.5, Sonnet 4.5, Haiku 4.5 and later). Behind an `ANTHROPIC_BASE_URL` gateway tool search is now on by default (before v2.1.304 it was off unless `ENABLE_TOOL_SEARCH=true`), the gateway must forward `defer_loading` fields and `tool_reference` blocks with the `anthropic-beta` header, and from v2.1.305 Claude Code can retry a rejected (400/422) request without tool search. `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` keeps tool search off; denying the `ToolSearch` tool loads MCP tools upfront. Without tool search, Claude waits for connecting servers via `WaitForMcpServers` (source: claude-code-with-mcp.md). Note that the Claude API's tool search docs, as summarized in [[structured-outputs]], say Opus 4.1 and earlier do not support tool search, while this Claude Code doc names Opus 4 and Sonnet 4 as supported; the two sources disagree, and the Claude Code doc governs Claude Code behavior.

### Exempt a server from deferral

Set `alwaysLoad: true` in the server's `.mcp.json` entry (available on all server types) to always load its tools into context at session start; set `"alwaysLoad": false` to keep all of a server's tools deferred, including tools the author marked to load upfront (requires v2.1.287+):

```json
{
  "mcpServers": {
    "core-tools": {
      "type": "http",
      "url": "https://mcp.example.com/mcp",
      "alwaysLoad": true
    }
  }
}
```

`alwaysLoad: true` also blocks startup until the server connects (capped at the standard 5-second connect timeout; a server with a valid `cached` entry does not hold startup). Server authors can mark individual tools with `"anthropic/alwaysLoad"` in `_meta`; `false` there requires v2.1.285+ and only keeps the tool deferred when the user set `alwaysLoad: true` on a `--mcp-config`, SDK or plugin server. The earlier "requires v2.1.121+" figure for `alwaysLoad` is not in the current mirror (source: claude-code-with-mcp.md).

### MCP server instructions

With tool search enabled, server instructions help Claude understand when to search for your tools. **Correction**: the limits are no longer 2KB. Server instructions and the description of a tool that loads upfront are cut at 4,096 characters, and the description of a tool loaded through tool search at 16,384 characters (before v2.1.296 the shorter limit was 2,048). Put critical words near the start; search matches against only the part within the shorter limit. `CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` changes both limits (source: claude-code-with-mcp.md).

---

## MCP Output Limits

| Setting | Default | Description |
|---|---|---|
| Warning threshold | 10,000 tokens | Claude Code warns when tool output exceeds this |
| Maximum output (`MAX_MCP_OUTPUT_TOKENS`) | 25,000 tokens | Increase with `export MAX_MCP_OUTPUT_TOKENS=50000` |

Tools that don't declare their own limit use `MAX_MCP_OUTPUT_TOKENS`. Tools that set `_meta["anthropic/maxResultSizeChars"]` in their `tools/list` response use that value for text content (up to 500,000 characters maximum). Image data is always subject to `MAX_MCP_OUTPUT_TOKENS` regardless of the annotation (source: claude-code-with-mcp.md). A successful text result over the limit — or over 50,000 characters for a tool without the annotation — is saved to a file in the session `tool-results` directory and replaced by a file path in the conversation. HTTP/SSE responses and WebSocket messages over 16 MiB fail the request or close the connection. Error text over about 11,000 characters keeps only its first and last 5,000 (source: claude-code-with-mcp.md).

Tool-call time limits: a per-server `"timeout": <ms>` in the `.mcp.json` entry is a hard wall-clock limit (progress notifications do not extend it); values below 1000 are ignored and fall through to `MCP_TOOL_TIMEOUT`, whose default is about 28 hours. A call with no response or progress for the idle window aborts: five minutes for HTTP/SSE/WebSocket/connector servers, 30 minutes for stdio (`CLAUDE_CODE_MCP_TOOL_IDLE_TIMEOUT`, `0` disables). The earlier "requires v2.1.162+" figure is not in the current mirror. A main-conversation MCP call still running after two minutes moves to a background task (`CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS`, `0` disables); subagent calls and IDE servers never background (source: claude-code-with-mcp.md).

Server authors can also set `_meta["anthropic/requiresUserInteraction"]: true` to force a permission prompt on every call even in `bypassPermissions`, and `annotations.idempotentHint`/`readOnlyHint` to let Claude Code repeat a call pending when a connection closed. Tools whose input schema has a root-level `anyOf`/`oneOf`/`allOf` are flattened; tools with invalid schemas, or full names over 128 characters, are excluded (source: claude-code-with-mcp.md).

### MCP tasks

An MCP task is a long job (report export, build) that a server runs itself via the MCP tasks extension: the tool call returns once the server accepts the job and the result arrives later. Requires v2.1.304+, a server on protocol revision 2026-07-28 that supports tasks, and an eligible session type; `MCP_SDK_GENERATION=v1` or `MCP_PROTOCOL_NEGOTIATION=legacy` rules it out. A remote task keeps running after you exit and can be followed by resuming the session; `CLAUDE_CODE_MCP_AUTO_BACKGROUND_MS=0` or `CLAUDE_CODE_DISABLE_MCP_TASK_BACKGROUND=1` makes Claude wait for results (source: claude-code-with-mcp.md).

---

## MCP Elicitation

MCP servers can request structured input from you mid-task. Claude Code displays an interactive dialog and passes your response back to the server. No configuration required (source: claude-code-with-mcp.md).

- **Form mode**: dialog with form fields defined by the server
- **URL mode**: opens a browser URL for authentication or approval

Claude Code declares `elicitation: {form: {}, url: {}}` on revision 2026-07-28 connections and (v2.1.287+) on user-configured stdio/`sse`/`http`/`ws` servers on earlier revisions; connectors on earlier revisions get the bare `elicitation: {}` (form mode only). A server built on Java MCP SDK 0.17.0 or earlier can reject the two-mode declaration (source: claude-code-with-mcp.md).

To auto-respond without a dialog, use the `Elicitation` [[claude-code-hooks|hook]]. The hook can return `action` (`accept`/`decline`/`cancel`) and `content` (form field values) in `hookSpecificOutput` (source: claude-code-with-mcp.md).

---

## MCP Resources

MCP servers can expose resources referenceable via `@` mentions, similar to files:

```text
@github:issue://123
@docs:file://api/authentication
@postgres:schema://users
```

Type `@` to see available resources from all connected MCP servers in the autocomplete menu. Resources are automatically fetched and included as attachments when referenced; with `claude -p` a resource mention stays plain text (source: claude-code-with-mcp.md).

---

## Skills from MCP Servers

With Skills over MCP a server can provide [[claude-code-skills]] alongside its tools; it works for claude.ai connectors, servers you add and plugin servers, and a server that wants to serve skills implements the MCP Skills extension (source: claude-code-with-mcp.md; protocol side in [[agent-protocols]]). It is in **public beta** and requires Claude Code v2.1.331+. A skill's name is `<server>:<skill>` (connector and plugin servers add a prefix such as `claude_ai_Docs:pdf` or `plugin_my-plugin_docs:pdf`), run as a command or by asking Claude; in auto mode the classifier decides whether a skill loads without reading it, in Manual/`acceptEdits` mode you get a prompt, and an `ask` rule or a connector set to Restrict to Ask forces approval each time (source: claude-code-with-mcp.md). Anthropic scans skills from third-party Directory connectors and, where enabled, custom connectors on Enterprise; it does not scan skills from other servers, including Directory servers added with `claude mcp add`. Each server shows up to 100 skills, with scanned-skill limits of 100 KB per text file and 400 KB per skill. Skills are on after `/login` on Pro/Max/Ultra, off on Team/Enterprise until the organization enables them (`disableDirectMcpSkills: false` for non-connector servers), and unsupported in cloud sessions, `claude -p`, GitHub Actions, the Agent SDK, cloud providers, custom `ANTHROPIC_BASE_URL`, and HIPAA/zero-data-retention organizations (source: claude-code-with-mcp.md).

---

## MCP Prompts as Commands

MCP server prompts surface as slash commands, listed as `/servername:promptname (MCP)`; typing `/mcp__servername__promptname` also runs them. Execute with or without arguments:

```text
/mcp__github__list_prs
/mcp__github__pr_review 456
/mcp__jira__create_issue "Bug in login flow" high
```

Prompt results are injected directly into the conversation. In the `/mcp__servername__promptname` form any character in the server name outside `A-Za-z0-9_-` becomes `_`. Arguments are split on whitespace, so each is a single token (source: claude-code-with-mcp.md).

---

## Push Channels

An MCP server can push messages directly into your session so Claude reacts to external events (CI results, monitoring alerts, Telegram messages, Discord chats, webhook events). The server declares the `claude/channel` capability and you opt in with the `--channels` flag at startup (source: claude-code-with-mcp.md). On the v2 runtime a channel server that negotiates protocol revision 2026-07-28 cannot deliver channel messages, so Claude Code does not register it as a channel; set `MCP_PROTOCOL_NEGOTIATION=legacy` to keep a stdio channel server on the earlier handshake (source: claude-code-with-mcp.md).

---

## Claude.ai Connectors

If you're logged into Claude Code with a Claude.ai account, MCP servers you've added at `claude.ai/customize/connectors` are automatically available in Claude Code. They appear in `/mcp` with Claude.ai indicators (source: claude-code-with-mcp.md).

Claude.ai connectors only load when your active authentication method is your Claude.ai subscription — not when `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `apiKeyHelper`, an Anthropic profile/federation credential, `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`), or a third-party provider (Bedrock, Google Cloud's Agent Platform) is active (source: claude-code-with-mcp.md).

Disable the connectors Claude Code fetches itself with `"disableClaudeAiConnectors": true` in any settings scope (any-source-true: a project-level `false` cannot re-enable what user or policy disabled) or `ENABLE_CLAUDEAI_MCP_SERVERS=false claude`; block single connectors via `deniedMcpServers`. Organizations can set per-tool controls on connectors (`ask` forces a prompt even in `bypassPermissions`; `blocked` filters the tool out). A server you add yourself takes precedence over a connector with the same URL, which `/mcp` then lists as hidden (source: claude-code-with-mcp.md).

Some Anthropic-hosted connectors (Microsoft 365, Gmail, Google Calendar) do not support local OAuth from Claude Code. Connect these at Settings → Connectors on claude.ai; they appear in Claude Code automatically once connected there (source: claude-code-with-mcp.md).

---

## Claude Code as an MCP Server

Run Claude Code itself as an MCP server for other applications to connect to:

```bash
claude mcp serve
```

In Claude Desktop (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "claude-code": {
      "type": "stdio",
      "command": "claude",
      "args": ["mcp", "serve"],
      "env": {}
    }
  }
}
```

If `claude` is not in PATH, use the full path from `which claude`. The server exposes Claude's tools (View, Edit, LS, etc.). The MCP client is responsible for implementing user confirmation for individual tool calls. A `backgroundOutputPath` field in a Bash/PowerShell result (v2.1.295+) names the output file of a command left running in the background (source: claude-code-with-mcp.md).

---

## Managed MCP Configuration

For organizations needing centralized control, managed configuration deploys a fixed server set with `managed-mcp.json`, provides servers to every user with `managedMcpServers` (highest precedence), and restricts servers with `allowedMcpServers` and `deniedMcpServers` (source: claude-code-with-mcp.md).

---

## Quick Reference: `claude mcp` Commands

| Command | Description |
|---|---|
| `claude mcp add --transport http <name> <url>` | Add remote HTTP server |
| `claude mcp add --transport sse <name> <url>` | Add remote SSE server (deprecated) |
| `claude mcp add [options] <name> -- <cmd>` | Add local stdio server |
| `claude mcp add-json <name> '<json>'` | Add server from JSON config |
| `claude mcp add-from-claude-desktop` | Import servers from Claude Desktop (macOS/WSL only) |
| `claude mcp list` | List all configured servers |
| `claude mcp get <name>` | Show details for a server |
| `claude mcp remove <name>` | Remove a server |
| `claude mcp login <name>` / `claude mcp logout <name>` | Run OAuth from the shell / clear stored credentials |
| `claude mcp reset-project-choices` | Reset project-scope approval choices |
| `claude mcp serve` | Run Claude Code itself as an MCP server |
| `/mcp` (in session) | Check server status, tool counts, trigger OAuth; `/mcp reconnect all` retries failed servers (v2.1.284+) |

---

## Related pages

- [[claude-code-plugins]]
- [[claude-code-hooks]]
- [[agent-protocols]]
- [[cursor-mcp]]
- [[claude-code-skills]]
- [[claude-code-subagents]]
- [[claude-code-env-vars]]
- [[agent-workflows]]
