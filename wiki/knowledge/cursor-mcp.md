# Cursor MCP

**Summary**: Model Context Protocol integration in Cursor IDE enabling connections to external tools and data sources through three transport methods (stdio, SSE, Streamable HTTP) — supporting tool approval via Run Modes, OAuth authentication (dynamic or static), MCP Apps for interactive UI extensions, and Enterprise allowlists and network controls.
**Sources**: mcp-guide.md, plugins.md, typescript.md, plugin-full-reference.md
**Last updated**: 2026-11-29

---

## Transport Methods

| Method              | Location     | Users    | Configuration                                                                       |
| ------------------- | ------------ | -------- | ----------------------------------------------------------------------------------- |
| **STDIO**           | Local        | Single   | Shell command (`npx`, `python`), Cursor manages it; auth is manual. Supports `envFile` (STDIO only) |
| **SSE**             | Local/Remote | Multiple | URL endpoint; OAuth                                                                 |
| **Streamable HTTP** | Local/Remote | Multiple | URL endpoint; OAuth                                                                 |

(source: mcp-guide.md). STDIO entries take `type`, `command`, `args`, `env` and `envFile`; remote servers use `url` plus `headers` and do not support `envFile` (use interpolation instead) (source: mcp-guide.md).

## Protocol Capabilities

| Capability      | Description                                                                                  | Direction          |
| --------------- | -------------------------------------------------------------------------------------------- | ------------------ |
| **Tools**       | Custom functions the AI model can execute (e.g., search, deploy, query)                      | Server → Agent     |
| **Prompts**     | Pre-built templated messages and workflows that users can invoke                             | Server → User      |
| **Resources**   | Structured data sources (files, databases, APIs) the agent can read and reference            | Server → Agent     |
| **Roots**       | Server-initiated inquiries into URI or filesystem boundaries the client operates in          | Server → Client    |
| **Elicitation** | Server-initiated requests for additional information from users during tool execution        | Server → User      |
| **Apps**        | Interactive UI views returned by MCP tools — progressive enhancement over standard responses | Server → Client UI |

## Configuration

```json
// .cursor/mcp.json (project) or ~/.cursor/mcp.json (global)
{
  "mcpServers": {
    "my-server": {
      "command": "npx",
      "args": ["-y", "my-mcp-server"],
      "env": {
        "API_KEY": "${env:MY_API_KEY}"
      }
    }
  }
}
```

### Interpolation Variables

Cursor resolves them in `command`, `args`, `env`, `url` and `headers` (source: mcp-guide.md).

| Variable                     | Resolves To                    |
| ---------------------------- | ------------------------------ |
| `${env:NAME}`                | Environment variable           |
| `${userHome}`                | Home directory                 |
| `${workspaceFolder}`         | Workspace root                 |
| `${workspaceFolderBasename}` | Workspace folder name          |
| `${pathSeparator}` / `${/}`  | OS path separator (`/` or `\`) |

### Additional Registration Methods

- **Customize**: install and manage servers from **Customize** in the sidebar, including one-click marketplace installs and team-distributed servers (source: mcp-guide.md)
- **Extension API**: `vscode.cursor.mcp.registerServer()` for programmatic registration from VS Code extensions
- **Deeplinks**: `cursor://anysphere.cursor-deeplink/mcp/install?name=$NAME&config=$BASE64` for one-click installation (source: plugins.md)

## Tool Approval

Cursor asks for approval before using MCP tools by default; click the arrow next to the tool name to see arguments. MCP **follows the same Run Modes as terminal commands**: for example in **Auto-review** mode allowlisted MCP tools run immediately and everything else is routed through the classifier (source: mcp-guide.md). The earlier three-tier description (Manual / Allow-listed / Auto-run toggle) is no longer how the source frames it. Headless runs have no interactive approval: a call the classifier blocks is denied, and `permissions.json` `autoRun` steers the classifier (source: typescript.md). Cloud Agents keep their own MCP sign-ins on Cursor's servers, separate from local ones (source: mcp-guide.md).

## OAuth Authentication

### Dynamic Client Registration (Default)

Cursor handles OAuth automatically for servers that support dynamic client registration; it registers as a public client with no secret. Sign-in uses the authorization code flow with PKCE, reads the server's protected resource metadata (RFC 9728) and resource indicator (RFC 8707), and renews expired tokens with the refresh token. If the server returns an expiry but no refresh token you sign in again; if the provider issues refresh tokens only for a scope such as `offline_access`, add it to `auth.scopes` (source: mcp-guide.md).

### Static OAuth Configuration

For providers that give you fixed credentials or require a whitelisted redirect URL, configure static OAuth in `mcp.json`:

```json
{
  "mcpServers": {
    "my-oauth-server": {
      "url": "https://api.example.com/mcp",
      "auth": {
        "CLIENT_ID": "your-client-id",
        "CLIENT_SECRET": "your-secret",
        "scopes": ["read", "write"]
      }
    }
  }
}
```

| Field              | Required | Description                             |
| ------------------ | -------- | --------------------------------------- |
| `CLIENT_ID`        | Yes      | OAuth client identifier                 |
| `CLIENT_SECRET`    | No       | Client secret (omit for public clients) |
| `scopes`           | No       | Requested scopes; if omitted Cursor discovers `scopes_supported` via `/.well-known/oauth-authorization-server` |

The earlier `authorizationUrl` and `tokenUrl` fields are not in the current source table (source: mcp-guide.md).

- Fixed redirect URLs (the older `cursor://anysphere.cursor-mcp/oauth/callback` is no longer documented): web and Cursor Agents use `https://www.cursor.com/agents/mcp/oauth/callback`, the desktop app uses `http://localhost:8787/callback`; register both when users sign in from both surfaces. To keep an OAuth app that allows only the desktop URL, set a static `CLIENT_ID` (source: mcp-guide.md)
- Server identified via OAuth `state` parameter during callback
- Auth values support config interpolation (e.g., `"CLIENT_ID": "${env:MCP_CLIENT_ID}"`)

Use static OAuth when: provider gives you a fixed Client ID, requires a whitelisted redirect URL, or doesn't support dynamic client registration.

## MCP Apps

MCP Apps extend standard tool responses with interactive UI rendered in Cursor:

- **Progressive enhancement** — if the host can't render the app UI, the tool still works through normal MCP text responses. This means servers with apps remain compatible with non-app-aware clients
- **Install via deeplinks**: `cursor://anysphere.cursor-deeplink/mcp/install?name=$NAME&config=$BASE64`
- **Images as context** — MCP servers can return base64-encoded images that Cursor displays inline and passes to the model as visual context

### Debugging MCP Servers

- View logs: open the Output panel (`Cmd+Shift+U`) → select "MCP Logs" from the dropdown (source: mcp-guide.md)
- Logs show connection status, tool calls, errors, and transport details
- If a server isn't responding, check: command path exists, required env vars are set, port isn't already in use
- Disable a server temporarily from **Customize** with the per-server toggle; disabled servers do not load or appear in chat (source: mcp-guide.md)

## Enterprise and Team Controls

- **Team MCP distribution**: shared servers live under Dashboard → Plugins & MCPs and are available to Cloud Agents; only team admins edit them, and edits change the value for every teammate and automation. **Add to Team Marketplace** links a server to the Default team marketplace so teammates can install it locally; linking does not install or enable it for everyone (source: mcp-guide.md). See [[cursor-plugins]].
- **MCP Allowlist** (Enterprise, Team Settings → MCP Configuration): command entries approve local `stdio` servers by command pattern, URL entries approve remote servers by URL pattern, and tool allowlists restrict which tools run automatically (empty = all). Allowlisting approves a configuration; it does not install it (source: mcp-guide.md).
- **Network controls**: remote URLs are restricted to the configured pattern; local servers use a per-server mode (Allow all, Allowlist, Deny all, No sandbox). Admins may let users add MCPs outside admin patterns, subject to a User MCP Network Denylist (source: mcp-guide.md).
- Plugin-supplied servers appear as `plugin-<plugin>-<server>` (source: plugin-full-reference.md).

## Security Practices

- Verify server source before installing; the source says to install only from trusted developers and repositories (source: mcp-guide.md). The "maintainer reputation" wording is an extension (needs verification: no source in docs/)
- Use restricted API keys with minimal permissions (principle of least privilege) (source: mcp-guide.md: "Limit API keys")
- Store secrets in environment variables, never in config files directly (source: mcp-guide.md)
- Run sensitive servers locally with stdio transport (avoids network exposure) (source: mcp-guide.md recommends local `stdio` for sensitive servers; the "avoids network exposure" rationale is not stated there, needs verification)
- Audit server code for critical integrations — MCP servers execute with your OS-level permissions (source for auditing: mcp-guide.md; the OS-level-permissions claim has no source in docs/, needs verification)
- Use `envFile` for STDIO servers (source: mcp-guide.md documents `envFile` as STDIO-only; the "isolate secrets from the shell environment" purpose is not stated there, needs verification)

## Related pages

- [[cursor-plugins]]
- [[cursor-tools]]
- [[cursor-subagents]]
- [[cursor-cli-sdk]]
- [[state-of-practice]]
- [[claude-code-plugins]]
- [[agent-workflows]]
