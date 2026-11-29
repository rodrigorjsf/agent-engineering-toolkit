# Agent Protocols

**Summary**: Covers the standards — MCP (revision 2026-07-28, now stateless), A2A (v1.0.x), ANP, and the merged ACP — that enable AI agents to connect to tools, collaborate with other agents, and interoperate across organizational boundaries. Explains the M×N integration problem, the complementary roles of each protocol, and how to choose between them.
**Sources**: a2a-protocol-huggingface-space.md, advancing-agentic-ai-communication-protocols.md, ai-agent-protocols-2026-guide.md, anthropic-engineer-2026-forecast-full-connectivity-mcp.md, architectural-paradigms-advanced-agentic-systems.md, mcp-specification.md, mcp-typescript-sdk-github.md, modelcontextprotocol-servers-github.md, long-live-mcp-aqfer.md, mcp-vs-a2a-dzone.md, a2a-protocol-huggingface.md, programmatic-tool-calling-claude-api.md, state-of-practice-2026-10.md
**Last updated**: 2026-11-29

---

## The M×N Integration Problem

Before standardized protocols, integrating AI agents with external tools was a combinatorial nightmare. Every agent needing access to Slack, GitHub, a CRM, and a database required four separate, bespoke connectors. With M agents and N tools, the ecosystem needed M×N custom integrations — each with its own authentication handling, data format, and error behavior (source: architectural-paradigms-advanced-agentic-systems.md).

The Model Context Protocol collapses this to M+N implementations. Each tool exposes one MCP server; each agent implements one MCP client. This is the same insight behind USB-C for hardware or npm for JavaScript packages (source: ai-agent-protocols-2026-guide.md).

The same fragmentation problem existed at the agent-to-agent level: when one agent needed to delegate a subtask to a specialist agent built on a different framework, the teams had to negotiate custom point-to-point protocols. A2A solves this at the agent-collaboration layer.

---

## MCP: The Agent-to-Tool Standard

**Model Context Protocol** (Anthropic, November 2024) is the de facto standard for connecting AI agents to external tools, data sources, and services (source: ai-agent-protocols-2026-guide.md).

### Architecture

MCP uses JSON-RPC 2.0 messages between hosts (LLM applications), clients (connectors inside the host) and servers (source: mcp-specification.md). It is no longer a stateful handshake protocol: the 2026-07-28 revision, the latest dated revision when the spec was mirrored, makes the base protocol "stateless, self-contained requests" with "per-request capability negotiation" (source: mcp-specification.md). Servers offer resources, prompts and tools; the only client feature in the core is elicitation (source: mcp-specification.md). Transport is Streamable HTTP or stdio; HTTP+SSE is formally Deprecated (source: mcp-specification.md). The older description "Streamable HTTP replacing SSE-only" is incomplete because Streamable HTTP itself lost features in this revision (see below).

### The 2026-07-28 revision (supersedes 2025-11-25)

Key changes from the revision's changelog (source: mcp-specification.md):

- **Stateless core.** Protocol-level sessions and the `Mcp-Session-Id` header are removed; the `initialize`/`notifications/initialized` handshake is removed. Every request carries its protocol version and client capabilities in `_meta`; version mismatches return `UnsupportedProtocolVersionError`. Servers needing cross-call state use explicit server-minted handles passed as ordinary tool arguments.
- **`server/discover`.** Servers MUST implement it to advertise supported versions, capabilities and identity; clients MAY call it first, or use it as a backward-compatibility probe on stdio.
- **`subscriptions/listen`** replaces the HTTP GET endpoint and `resources/subscribe`/`unsubscribe` as one long-lived POST-response stream for opted-in change notifications. `ping`, `logging/setLevel` and `notifications/roots/list_changed` are removed. SSE resumability (`Last-Event-ID`) is removed: a broken response stream loses the in-flight request and the client re-issues it as a new request.
- **Multi Round-Trip Requests (MRTR)** replace server-initiated requests such as `roots/list`, `sampling/createMessage` and `elicitation/create`: a server returns an `InputRequiredResult` (`resultType: "input_required"`) and the client retries the original request with `inputResponses`. All results now carry a required `resultType`.
- **Tasks moved out of core** into the official `io.modelcontextprotocol/tasks` extension, redesigned: polling via `tasks/get`, a new `tasks/update`, `tasks/list` removed (SEP-2663). This contradicts the 2025-11-25 description of experimental tasks in the core and the April 2026 expectation of "hardened SEP-1686 tasks" in core (source: mcp-specification.md, long-live-mcp-aqfer.md).
- **Deprecated** (twelve-month minimum window under the new feature lifecycle policy): Roots, Sampling and Logging; the HTTP+SSE transport; `includeContext` values `thisServer`/`allServers`; and OAuth Dynamic Client Registration in favor of Client ID Metadata Documents (CIMD) (source: mcp-specification.md). The Enterprise-Managed Authorization extension (XAA / ID-JAG flow) was declared stable on 2026-06-18 (source: long-live-mcp-aqfer.md).
- Smaller changes: `ttlMs` and `cacheScope` required on list/read results; standard `Mcp-Method`/`Mcp-Name` headers on Streamable HTTP POSTs; deterministic `tools/list` order recommended; resource-not-found code changed from `-32002` to `-32602`; clients MUST validate a present `iss` in authorization responses (RFC 9207); `inputSchema`/`outputSchema` loosened to any JSON Schema 2020-12 keywords (source: mcp-specification.md).
- Official extensions beyond the core: Tasks, Skills over MCP, and MCP Apps (source: mcp-specification.md).

Capabilities the page previously listed as "in the 2025-11-25 spec" and their current status: tool exposure and resource access (unchanged); elicitation (kept, delivered through MRTR; the 2025-11-25 `notifications/elicitation/complete` and `elicitationId` are removed); sampling (**deprecated**; migrate to calling LLM provider APIs directly); tasks (**now an extension**) (source: mcp-specification.md, ai-agent-protocols-2026-guide.md Currency check).

Claude Code's client side of this revision (runtime v1/v2, negotiation) is in [[claude-code-mcp]].

### Governance and Adoption

Anthropic donated MCP to the Agentic AI Foundation (AAIF) under the Linux Foundation in December 2025 (source: ai-agent-protocols-2026-guide.md, long-live-mcp-aqfer.md). Adoption claims need care:

- **SDK downloads**: the "97 million monthly" figure (March 2026) is stale; the 2026-07-28 release post reports close to half a billion a month, and the "110 million per month as of April 2026" figure in another source is stale for the same reason (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md, mcp-vs-a2a-dzone.md Currency checks). These figures come from secondary sources and the release post was not re-fetched here.
- **"10,000+ active servers"** and the OpenAI/Google/Microsoft adoption claims come from an article that could not be re-opened (the host was suspended on 2026-10-11) and are unverified (source: ai-agent-protocols-2026-guide.md Currency check).
- **SDKs**: the official list has ten languages — C#, Go, Java, Kotlin, PHP, Python, Ruby, Rust, Swift, TypeScript — not the four previously listed (source: modelcontextprotocol-servers-github.md). TypeScript SDK v2 (`@modelcontextprotocol/server`, `@modelcontextprotocol/client`) is the stable line on `main`, released 2026-07-27, implementing the 2026-07-28 spec; v1.x gets fixes for at least six months after (source: mcp-typescript-sdk-github.md). The release post says the TypeScript, Python, Go and C# Tier 1 SDKs speak 2026-07-28 (source: long-live-mcp-aqfer.md Currency check).
- **Servers and registry**: the `modelcontextprotocol/servers` repo is now only the small set of reference implementations "maintained by the MCP steering group", explicitly not production-ready; published servers are browsed in the MCP Registry, which was still labelled preview on 2026-10-11 (source: modelcontextprotocol-servers-github.md, ai-agent-protocols-2026-guide.md Currency check).

### What MCP Does Not Do

MCP is intentionally scoped to agent-to-tool connectivity. It does not handle agent-to-agent communication — that is A2A's domain. This separation by design is a feature, not a gap (source: a2a-protocol-huggingface-space.md). A statement like "MCP is stateless(ish)" is also out of date: it is stateless by design since 2026-07-28 (source: a2a-protocol-huggingface.md Currency check).

---

## A2A: The Agent-to-Agent Standard

**Agent-to-Agent Protocol** (Google, April 2025; now a Linux Foundation project at v1.0.x) addresses a different question: how do agents from different vendors, frameworks, and organizations collaborate on tasks without sharing internal logic? (source: ai-agent-protocols-2026-guide.md)

Where MCP connects agents to tools, A2A connects agents to other agents. It treats each agent as an opaque service — neither agent needs to know whether the other runs on LangChain, CrewAI, or a custom framework.

### Version status (v1.0)

A2A v1.0.0 was released 2026-03-12 and v1.0.1 on 2026-05-26/28, with many breaking changes from v0.3; the earlier "Stable (v0.3, July 2025)" status is superseded (source: ai-agent-protocols-2026-guide.md, a2a-protocol-huggingface.md Currency checks). The sections below describe the pre-1.0 shape documented by the wiki's sources, with the v1.0 differences called out; the v1 changes themselves were not read from the A2A repository here, only from the currency checks.

### Architecture

The older description — HTTP with JSON-RPC and SSE streaming — is one of **three equal bindings** in v1.0 (JSON-RPC, gRPC, HTTP+JSON/REST), all derived from a normative `a2a.proto`; clients MUST send an `A2A-Version` header (source: a2a-protocol-huggingface-space.md, advancing-agentic-ai-communication-protocols.md Currency checks). OAuth flows were modernized in v1.0: implicit and password flows removed, device code and PKCE added (source: a2a-protocol-huggingface-space.md Currency check).

### Agent Cards

The central discovery mechanism is the **Agent Card**: a JSON metadata document describing the agent's identity, capabilities, skills, endpoint URLs, authentication requirements, and supported input/output modes (source: a2a-protocol-huggingface-space.md). **Correction**: it is discoverable at `/.well-known/agent-card.json`, not `/.well-known/agent.json` as this page previously said (already true in v0.3.0) (source: a2a-protocol-huggingface-space.md, a2a-protocol-huggingface.md Currency checks). In v1.0 `protocolVersion` moved to per-interface objects, `preferredTransport`/`additionalInterfaces` were consolidated into `supportedInterfaces[]`, and cards can be signed (JWS with RFC 8785 canonicalization) (source: a2a-protocol-huggingface-space.md Currency check). The TypeScript shape below is the old (pre-1.0) one:

```typescript
interface AgentCard {
  name: string;
  description: string;
  url: string;
  version: string;
  capabilities: AgentCapabilities;
  skills: AgentSkill[];
  defaultInputModes: string[];
  defaultOutputModes: string[];
  securitySchemes?: { [scheme: string]: SecurityScheme };
}
```

Clients discover agents by reading their Agent Cards, analogous to an OpenAPI spec for agents.

### Task Lifecycle

A2A communication is task-oriented. When a client agent sends a message, the remote agent may determine that fulfilling the request requires a task. Each task has a unique ID and progresses through a defined lifecycle (pre-1.0 state names; not re-checked against v1.0):

`submitted` → `working` → `input-required` → `completed` / `failed`

Tasks are stateful and may involve multiple message exchanges (source: a2a-protocol-huggingface-space.md).

### Communication Elements

- **Message** — a single turn with a `role` (user or agent) and one or more `Part` objects
- **Part types** — `TextPart`, `FilePart`, `DataPart` (structured JSON) (pre-1.0 names)
- **Artifact** — output results generated during task processing (documents, images, data)
- **Interaction modes** — synchronous, streaming and push notifications via webhooks for long-running tasks. The operations were renamed in v1.0: `message/send` → `SendMessage`, `message/stream` → `SendStreamingMessage`, `tasks/get` → `GetTask`, `tasks/cancel` → `CancelTask`, `tasks/resubscribe` → `SubscribeToTask` (source: a2a-protocol-huggingface-space.md Currency check)

### Governance

Google donated A2A to the Linux Foundation in June 2025. The Technical Steering Committee is an eight-seat body: Google, Microsoft, Cisco, AWS, Salesforce, ServiceNow, SAP and IBM, consistent with the A2A governance document (source: ai-agent-protocols-2026-guide.md, a2a-protocol-huggingface.md Currency checks). The "over 50 industry partners" figure is from the unverifiable article and unconfirmed.

---

## ACP and Its Merger into A2A

**Agent Communication Protocol** (IBM Research, March 2025) was a REST-native approach to agent interoperability with multipart message format support. In September 2025, IBM announced that ACP would officially merge into A2A under the Linux Foundation — a recognition that two competing agent-to-agent standards created unnecessary fragmentation (source: ai-agent-protocols-2026-guide.md).

ACP is no longer a live fourth protocol: its repository is archived (last push 2025-08-25) and its README states "ACP is now part of A2A under the Linux Foundation" (source: advancing-agentic-ai-communication-protocols.md Currency check). Anyone building on ACP should migrate to A2A.

---

## ANP: Decentralized Agent Networks

**Agent Network Protocol** addresses agent discovery and collaboration in open, decentralized networks. Where A2A assumes agents interact within known organizational boundaries, ANP handles the case where agents need to discover each other in open networks (source: advancing-agentic-ai-communication-protocols.md; the earlier "internet-scale" framing needs verification: no source in docs/).

ANP uses **Decentralized Identifiers (DIDs)** for identity and **JSON-LD semantic graphs** for capability description, enabling peer discovery without central directories (source: advancing-agentic-ai-communication-protocols.md).

ANP is less mature than MCP or A2A and is primarily relevant for decentralized or open-web agent scenarios rather than enterprise integration. Its current status could not be verified: no ANP source was opened during the 2026-10-11 currency checks (source: advancing-agentic-ai-communication-protocols.md Currency check).

---

## MCP and A2A are Complementary, Not Competing

The "socket wrench vs. conversation between mechanics" framing captures the relationship:

- **MCP** is the socket wrench: standardized connection for any agent to any tool (source: a2a-protocol-huggingface-space.md)
- **A2A** is the conversation: how mechanics (agents) coordinate on who does what

A practical enterprise architecture uses both:

**Layer 1 — Tool Access (MCP):** Each agent connects to its tools via MCP servers (CRM agent → Salesforce; analytics agent → data warehouse; code agent → GitHub).

**Layer 2 — Agent Coordination (A2A):** When agents collaborate, A2A handles the handoff. A CRM agent discovers the analytics agent's capabilities through its Agent Card, submits a task, and receives structured results.

**Layer 3 — Orchestration:** A supervisory agent coordinates the pipeline, using A2A for task delegation and MCP for its own tooling (source: ai-agent-protocols-2026-guide.md).

---

## The Paradigm Shift: Away from REST-Wrapping

Anthropic engineer David Soria Parra, speaking on the AI Engineer podcast, identified a common mistake: mechanically converting REST APIs to MCP servers. He described this as "cringe" because it ignores why MCP was designed (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md).

REST APIs were designed for deterministic, step-by-step orchestration. They require multiple sequential calls to complete a single logical task. Wrapping them preserves that sequential bottleneck inside an agentic workflow.

### Agent-Native Interface Design

The alternative is designing interfaces specifically for agent interaction — interfaces that:
- Accept programmatic, low-latency tool composition rather than one-call-at-a-time workflows
- Enable agents to write code that composes multiple tool calls in a single operation
- Return only high-signal information relevant to the agent's next reasoning step

### Programmatic Tool Composition

The modern pattern shifts from sequential tool-calling to programmatic execution:

**Sequential (legacy):** Agent calls Tool A → waits → calls Tool B → waits → calls Tool C

**Programmatic (modern):** Agent writes a small script that composes A, B, and C → executes in one operation

This is now the generally available Claude API feature *programmatic tool calling* (source: programmatic-tool-calling-claude-api.md; anthropic-engineer-2026-forecast-full-connectivity-mcp.md Currency check). **Correction**: the previous claim of a fixed 2 round-trips and "80%+ token savings" is not in the source. The source's example collapses 20 lookups into one script, and its measured figures are: roughly 38% fewer billed input tokens on a 75-tool project-management benchmark, typical savings of 20% to 40% for requests with 10 to 49 tool definitions, and roughly 8% *more* cost on τ²-bench, where each turn makes one or two sequential calls — "sequential single-call workflows do not benefit" (source: programmatic-tool-calling-claude-api.md). See [[structured-outputs]] for the API details.

### Skills over MCP

"Skills over MCP" let server authors ship domain knowledge, prompts and workflows with the MCP server itself, so an agent connecting to a server gains its latest capabilities without a central app-store approval (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md). It is no longer a forecast: SEP-2640 is Final (merged 2026-09-13) and the `io.modelcontextprotocol/skills` extension is published, built on Resources with `skills/list` and `skills/get` (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md Currency check, state-of-practice-2026-10.md). It is one of the three official extensions named in the spec index, with Tasks and MCP Apps (source: mcp-specification.md). The metrics-line claim that registry-free skills and server discovery are "now standard" overstates it: the extension overview says SDK and host support "is still being implemented", and "Server Discovery" via `.well-known` metadata has not shipped (the Server Card Working Group "continues to work through" it, per the August 2026 roadmap) (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md Currency check). Claude Code's support is in public beta (v2.1.331+) — see [[claude-code-mcp]].

This pattern is directly relevant to how [[claude-code-skills]] are structured and distributed.

---

## The 2026 Full Connectivity Stack

Parra's forecast (a secondary write-up of a podcast; the quotes were not checked against the recording) is that the most powerful 2026 agents will use a pragmatic combination of all available connectivity methods rather than debating which single approach is best (source: anthropic-engineer-2026-forecast-full-connectivity-mcp.md):

- **Computer use** (GUI automation)
- **Command-line interfaces (CLIs)**
- **Model Context Protocol (MCP)** with skills-over-MCP (server discovery is not yet shipped; see above)
- **Packaged skills** (domain knowledge bundles)

This "full connectivity" vision treats each method as appropriate for different situations rather than competitive alternatives.

---

## Architectural Paradigms: Symbolic vs. Neural/Generative

Protocol choice intersects with a deeper architectural axis. A 2025 survey (arXiv:2510.25445) introduces a dual-paradigm framework distinguishing (source: architectural-paradigms-advanced-agentic-systems.md):

**Symbolic/Classical systems:**
- Foundation: algorithmic planning, explicit rules, persistent state
- Strengths: predictability, traceability, deterministic behavior
- Dominant domains: safety-critical applications (healthcare, medical diagnosis)
- Governance: well-understood accountability chains

**Neural/Generative systems:**
- Foundation: LLMs, stochastic generation, prompt-driven orchestration
- Strengths: adaptability, generalization, contextual reasoning
- Dominant domains: finance, robotics, dynamic real-world environments
- Governance: significant challenge requiring new accountability frameworks

The research emphasizes that neither paradigm dominates absolutely — the future is intentional integration that combines symbolic reliability with neural adaptability. Protocol standardization (MCP, A2A) applies to both paradigms, but governance frameworks must be tailored to each paradigm's risk profile (source: architectural-paradigms-advanced-agentic-systems.md). The source's protocol snapshot is 2025-era; A2A and MCP have since changed shape (see above), and ANP and Agora status was not verified (source: architectural-paradigms-advanced-agentic-systems.md Currency check). The conceptual dual-paradigm material was not re-checked.

---

## Decision Framework

| Situation | Protocol |
|-----------|----------|
| Agent needs tool access (databases, APIs, SaaS) | MCP |
| Single-agent applications | MCP |
| Plug-and-play integrations from existing ecosystem | MCP (browse the MCP Registry, still preview) |
| Multiple agents collaborating on a pipeline | A2A |
| Cross-organizational agent coordination | A2A |
| Vendor-agnostic orchestration (LangChain + AutoGen etc.) | A2A |
| Long-running async workflows across boundaries | A2A |
| Enterprise multi-agent systems | Both (most common) |
| Open-internet, decentralized agent discovery (needs verification: source says "open networks") | ANP |

The rule of thumb: MCP for everything an agent does alone with external tools; A2A for everything agents do together (source: ai-agent-protocols-2026-guide.md).

---

## Related pages

- [[context-engineering]]
- [[agent-workflows]]
- [[subagents]]
- [[claude-code-skills]]
- [[claude-code-plugins]]
- [[progressive-disclosure]]
- [[claude-code-mcp]] — practical Claude Code implementation reference for MCP integration
- [[state-of-practice]] — what in the library is current vs obsolete
- [[structured-outputs]] — programmatic tool calling and tool search API details
