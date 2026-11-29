# Structured Outputs

**Summary**: Covers the mechanisms for constraining LLM output to follow a specific JSON schema — including `format: json_schema` for response format, `strict: true` for tool use validation, tool search for just-in-time tool discovery, and programmatic tool calling (generally available). Explains how constrained decoding works, its limits, and when each approach applies.
**Sources**: anthropic-structured-outputs.md, anthropic-implement-tool-use.md, anthropic-increase-consistency.md, anthropic-strict-tool-use.md, programmatic-tool-calling-claude-api.md, tool-search-redefining-agent-tool-calling-epsilla.md, cameronking4-programmatic-tool-calling-github.md, mcp-programmatic-tool-calling-opensandbox-dev.md, claude-code-with-mcp.md, state-of-practice-2026-10.md
**Last updated**: 2026-11-29

---

## The Problem Structured Outputs Solve

Without structured outputs, even carefully prompted LLMs produce malformed JSON, missing required fields, inconsistent data types, or schema violations that break downstream applications. Each failure requires error handling, retry logic, and increased latency. For production [[agent-workflows]], these failures compound: a tool call with an integer where a string was expected, or a missing required parameter, can break an entire pipeline (source: anthropic-structured-outputs.md).

Structured outputs solve this through **constrained decoding** — the model's sampling process is constrained by a compiled grammar derived from your JSON schema, making schema violations mechanically impossible rather than merely unlikely.

---

## Two Complementary Mechanisms

Anthropic's structured outputs feature provides two distinct mechanisms that solve different problems (source: anthropic-structured-outputs.md):

**JSON outputs (`output_config.format`)** — controls Claude's response format. When you set `output_config.format` with `type: "json_schema"`, Claude's response is constrained to return valid JSON matching your schema in `response.content[0].text`. Use this when you need to control what Claude *says* in its response.

**Strict tool use (`strict: true`)** — validates tool parameters. When you add `"strict": true` to a tool definition, grammar-constrained sampling guarantees that Claude's tool inputs always match the provided JSON Schema exactly. Use this when you need to control how Claude *calls your functions*.

Both mechanisms can be used in the same request: JSON outputs for the final response format, strict tool use for validated function calls during the agentic loop.

---

## How Constrained Decoding Works

Structured outputs compile JSON schemas into grammars that constrain the sampling process (source: anthropic-structured-outputs.md):

1. On first use of a specific schema, the grammar is compiled — this introduces additional first-request latency
2. Compiled grammars are cached for **24 hours** from last use, making subsequent requests much faster
3. The cache is invalidated if the JSON schema structure changes or the set of tools in a request changes (when combining structured outputs and tool use)
4. Changing only `name` or `description` fields does **not** invalidate the cache
5. Claude automatically receives an additional system prompt explaining the expected output format, so input token count is slightly higher, and changing `output_config.format` invalidates the prompt cache for that conversation thread
6. As a final stop-gap the API enforces a 180-second compilation timeout, on top of internal grammar-size limits that return `400 "Schema is too complex for compilation"` (source: anthropic-structured-outputs.md)

The grammar compilation cache is a significant consideration for high-frequency production usage: stable schemas benefit from the cache; schemas that change frequently pay the compilation cost repeatedly.

---

## Supported Models

Structured outputs are `status: ga` (source: anthropic-structured-outputs.md). The supported-model list in the page frontmatter is now: Claude Fable 5.1 and 5, Mythos 5.1, 5 and Mythos Preview, Opus 5.5, 5, 4.8, 4.7, 4.6 and 4.5, Sonnet 5.5, 5, 4.6 and 4.5, and Haiku 5.5 and 4.5 (source: anthropic-structured-outputs.md). Platforms: Claude API, Claude Platform on AWS, Google Cloud and Microsoft Foundry are GA; on Amazon Bedrock it is available only on the legacy "Amazon Bedrock (Opus 4.6 and earlier)" integration for Opus 4.6, Sonnet 4.6, Sonnet 4.5, Opus 4.5 and Haiku 4.5, and **not** on "Claude in Amazon Bedrock" (source: anthropic-structured-outputs.md). This corrects the earlier text that said Opus 4.7 and Mythos Preview were available through a Messages-API Bedrock endpoint.

**Note:** Response prefilling — a prompt engineering workaround for output format control — is not supported on Claude 4.6 and later models or Claude Mythos Preview; use structured outputs or system prompt instructions instead (source: anthropic-increase-consistency.md). Related removals on newer models: forced tool choice (`tool_choice: any`/`tool`) is rejected on Opus 5.5 and Sonnet 5.5, so use `auto` with strict tools or structured outputs (source: state-of-practice-2026-10.md; implement-tool-use says forced tool use is not supported on every model and setting and that `any`/`tool` then fail while `auto`/`none` still work, source: anthropic-implement-tool-use.md).

---

## SDK Helpers

Native SDK helpers make structured outputs ergonomic across languages (source: anthropic-structured-outputs.md):

| Language | Tool |
|----------|------|
| Python | Pydantic models with `client.messages.parse()` (recommended) |
| TypeScript | Zod schemas with `zodOutputFormat()`, or `jsonSchemaOutputFormat()` for a plain JSON schema with inferred types |
| Java | Plain Java classes with automatic schema derivation via `outputConfig(Class<T>)` |
| Ruby | `Anthropic::BaseModel` classes with `output_config: {format: Model}` |
| PHP | Classes implementing `StructuredOutputModel` (with `StructuredOutputModelTrait`) |
| C# | Plain class or record via the generic `Create<T>()` overload |
| Go | Schema derived from a struct, response unmarshalled into it |
| CLI | Raw JSON schemas passed via `output_config` |

(source: anthropic-structured-outputs.md; the earlier table listed C# and Go as raw-schema only, which the current page no longer says.)

Most SDK helpers transform schemas with unsupported features:
- Remove unsupported constraints (e.g., `minimum`, `maximum`, `minLength`, `maxLength`)
- Update descriptions with constraint information
- Add `additionalProperties: false` to all objects
- Filter string formats to the supported list
- Validate responses against the original schema (with all constraints restored), if the helper validates responses

The Java SDK instead validates the derived schema locally and rejects unsupported constraints rather than transforming them (source: anthropic-structured-outputs.md). Claude receives a simplified schema for generation, but a validating helper still enforces all constraints through post-generation validation.

## JSON Schema Limits and Invalid Outputs

Supported: basic types, `enum` (strings, numbers, bools, nulls only), `const`, `anyOf`/`allOf` (with limitations; `allOf` with `$ref` unsupported), `$ref`/`$def`/`definitions` (no external `$ref`), `default`, `required`, `additionalProperties` (must be `false`), string formats `date-time`, `time`, `date`, `duration`, `email`, `hostname`, `uri`, `ipv4`, `ipv6`, `uuid`, and array `minItems` of 0 or 1. Not supported: recursive schemas, complex enum types, numeric constraints (`minimum`, `maximum`, `multipleOf`), `minLength`/`maxLength`, array constraints beyond `minItems` 0/1; regex patterns exclude backreferences, lookahead/lookbehind and `\b` (source: anthropic-structured-outputs.md). Unsupported features return a 400.

Compliance is not absolute: a refusal (`stop_reason: "refusal"`, status 200, billed) or `stop_reason: "max_tokens"` may produce non-conforming output, and string `enum`/`const` values may come back with different capitalization (typically the first letter after a space) — compare case-insensitively (source: anthropic-structured-outputs.md). A schema property that asks for the model's thinking or step-by-step reasoning may trigger a `reasoning_extraction` refusal; ask for a short explanation instead (source: anthropic-structured-outputs.md, anthropic-implement-tool-use.md). Grammars apply only to Claude's direct output, not to tool calls, tool results or thinking tags (source: anthropic-structured-outputs.md). The beta `output_format` parameter moved to `output_config.format` and beta headers are no longer required (source: anthropic-structured-outputs.md).

---

## Strict Tool Use

Adding `"strict": true` to a tool definition enables grammar-constrained sampling for that tool's inputs (source: anthropic-strict-tool-use.md).

### What Strict Mode Guarantees

- Tool `input` strictly follows the `input_schema`
- Tool `name` is always valid (from provided tools or server tools)
- No more `"2"` when you expected `2`, no more missing required fields

### Enabling Strict Tool Use

```json
{
  "name": "book_flight",
  "description": "Book a flight for the given passenger count and route.",
  "strict": true,
  "input_schema": {
    "type": "object",
    "properties": {
      "origin": {"type": "string"},
      "destination": {"type": "string"},
      "passengers": {"type": "integer"}
    },
    "required": ["origin", "destination", "passengers"],
    "additionalProperties": false
  }
}
```

### Combining Strict with tool_choice

On models that support forced tool use, `tool_choice: {"type": "any"}` combined with `strict: true` guarantees both that one of your tools is called AND that the inputs strictly follow your schema (source: anthropic-implement-tool-use.md). **Caveat**: forced tool choice is rejected on Opus 5.5 and Sonnet 5.5 (see Supported Models); forcing a tool also skips thinking and suppresses any natural-language preamble, since the API prefills the assistant message — use `auto` plus an explicit instruction when you want either (source: anthropic-implement-tool-use.md). The computer use and browser use toolset entries (`computer_toolset_20260801`, `browser_toolset_20260801`) do not accept `strict: true` (source: anthropic-strict-tool-use.md).

### When to Use Strict Tool Use

- Booking systems that need integer passenger counts and required date fields
- Database queries where filter parameters must have correct types
- API integrations where function calls must match the expected contract
- Multi-agent pipelines where agents receive tool call results from upstream Claude calls
- Financial calculations where string-typed amounts where integers are required would cause errors

(source: anthropic-strict-tool-use.md)

---

## Schema Complexity Limits

Constrained decoding has explicit limits because more complex schemas produce larger grammars that take longer to compile. These limits apply to the combined total across all strict schemas in a single request (source: anthropic-structured-outputs.md):

| Limit | Value |
|-------|-------|
| Strict tools per request | 20 maximum (non-strict tools do not count) |
| Total optional parameters across all strict tool schemas and JSON output schemas | 24 maximum |
| Parameters with union types across all strict schemas | 16 maximum (source: anthropic-structured-outputs.md) |

Union types (using `anyOf` or type arrays like `"type": ["string", "null"]`) create exponential compilation cost — use them sparingly.

**Practical complexity reduction strategies** (source: anthropic-structured-outputs.md):
1. Mark only critical tools as strict — reserve it for tools where schema violations cause real problems
2. Reduce optional parameters — each optional parameter roughly doubles a portion of the grammar's state space
3. Flatten deeply nested objects where possible
4. Split across multiple requests or sub-agents if you have many strict tools

---

## Client Tools vs. Server Tools

Tool use divides into two execution models (source: programmatic-tool-calling-claude-api.md):

**Client tools** (user-defined and Anthropic-schema tools like bash and text_editor) run in your application:
1. Claude responds with `stop_reason: "tool_use"` and tool_use blocks
2. Your code executes the operation
3. You send back a `tool_result`

**Server tools** (`web_search`, `web_fetch`, `code_execution`, `tool_search`) run on Anthropic's infrastructure. You see results without handling execution, unless Claude calls the tool in the same group of parallel tool calls as one of your client tools (source: programmatic-tool-calling-claude-api.md).

The distinction matters for latency, cost, and reliability. Server tools offload execution complexity; client tools give you full control over implementation.

---

## Tool Search: Just-in-Time Tool Discovery

Traditional tool use pre-loads all tool definitions into the context at session start. For agents with access to many tools, this creates severe context bloat (source: tool-search-redefining-agent-tool-calling-epsilla.md).

**Tool Search** is a server tool that enables dynamic tool discovery. It has its own Anthropic documentation page that the wiki mirrors do not include; the facts below come from the Currency check on the third-party article, which read that page (source: tool-search-redefining-agent-tool-calling-epsilla.md, mcp-programmatic-tool-calling-opensandbox-dev.md Currency checks):
1. The documented tool types are `tool_search_tool_regex_20251119` and `tool_search_tool_bm25_20251119`, and tools are marked deferred with `defer_loading`. The article's request shape (`"type": "tool_search"`, model `claude-sonnet-4`) is **not** the documented API.
2. The model holds only a lightweight search tool; when a capability is needed it issues a query and the matching tool definitions are loaded just-in-time.
3. Model support: the docs say Claude Opus 4.1 and earlier models do not support tool search; the supported list starts at Sonnet 4.5 / Opus 4.5 / Haiku 4.5 and now runs through Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.1 and Mythos 5.1. The article's "Claude Sonnet 4+" is wrong on the low end. The page carries no beta header requirement. Contradiction to note: the Claude Code MCP doc says Claude Code uses tool search on "Claude Opus 4, Claude Sonnet 4, Claude Haiku 4.5, and later" (source: claude-code-with-mcp.md); the two sources disagree on the Sonnet 4/Opus 4 floor — the API docs govern direct API use, the Claude Code doc governs Claude Code.

### Token Savings

The article's figures (source: tool-search-redefining-agent-tool-calling-epsilla.md), with the Currency check noting that ~55k tokens of definitions for a five-server setup and an "over 85 percent" reduction are still consistent with the Anthropic docs:

**Traditional approach (article's numbers):**
- GitHub: 35 tools → ~26K tokens
- Slack: 11 tools → ~21K tokens
- Jira: 20 tools → ~17K tokens
- Sentry: 5 tools → ~3K tokens
- Article total: "~72K tokens consumed before conversation starts". **Discrepancy**: the four listed figures sum to ~67K, not ~72K, and the docs-consistent figure is ~55K for five servers; treat 72K as unverified.

**Tool Search approach (article):** system prompt plus search stub ~500 tokens; one loaded definition ~800 tokens; total ~1.3K tokens (the article's "98% reduction" is its own arithmetic against 72K, not a docs figure).

### Accuracy Improvements

Per the article: Claude Opus 4: 49% → 74% accuracy in complex environments; Claude Opus 4.5: 79.5% → 88.1%; reported savings "85%+ (Anthropic)" and "34-64% (Spring AI cross-platform)". The Currency check confirms only that selection accuracy degrades past 30–50 tools; the specific accuracy figures, the OpenAI (`tool_search`, GPT-5.4) and Spring AI (`ToolSearchToolCallAdvisor`) claims could not be verified (source: tool-search-redefining-agent-tool-calling-epsilla.md Currency check).

### When to Use Tool Search

Tool Search is particularly valuable when (source: tool-search-redefining-agent-tool-calling-epsilla.md):
- Working with 10+ tools
- Connecting to multiple MCP servers
- Tool definitions exceed 10K tokens in aggregate
- Prompt cache efficiency is a priority (search stub stays in cache; dynamic definitions append at end)

In Claude Code, MCP tool search is on by default with its own configuration — see [[claude-code-mcp]]. Tool Search applies the same [[progressive-disclosure]] principle that governs effective long-context usage: information retrieved just-in-time, at the moment it is needed, rather than pre-loaded upfront.

---

## Programmatic Tool Calling (Generally Available)

Programmatic tool calling is `status: ga` on the Claude API, Claude Platform on AWS and Microsoft Foundry (on Foundry it requires a Hosted on Anthropic deployment); it is not ZDR-eligible (source: programmatic-tool-calling-claude-api.md). **Correction**: the earlier "announced November 2025 / beta" framing is superseded; third-party projects calling it beta are stale (source: cameronking4-programmatic-tool-calling-github.md Currency check). It requires the code execution tool at version `code_execution_20260120` or later; Claude Haiku 4.5 accepts that tool version but does not support programmatic tool calling; the Models API field `capabilities.code_execution.supported` reports support (source: programmatic-tool-calling-claude-api.md).

How it works (source: programmatic-tool-calling-claude-api.md):
1. Add `allowed_callers: ["code_execution_20260120"]` to a tool definition (values: `["direct"]` default, the code-execution caller, or both).
2. Claude writes Python that calls the tool as an async function (parallelizable with `asyncio.gather`) in a sandboxed container.
3. When a tool function is called, code execution pauses and the API returns a `tool_use` block; you return the result and execution continues. Intermediate results are not loaded into Claude's context; only the final code output is.

**Correction on savings.** The earlier text claimed round-trips fall "from N to 2 (fixed)" with "80%+ token savings"; neither is in the source. The source's example replaces 20 model round-trips with one script, says "calling 10 tools directly uses ~10x the tokens of calling them programmatically and returning a summary", and gives measured figures: roughly 38% fewer billed input tokens on a 75-tool project-management agent benchmark with unchanged accuracy; typical savings of 20% to 40% for requests with 10 to 49 tool definitions; and roughly 8% **more** cost on τ²-bench, where each turn makes one or two sequential calls ("sequential single-call workflows do not benefit"). It also notes a small fixed overhead (container startup, script generation) and advises measuring billed input tokens with and without `allowed_callers` (source: programmatic-tool-calling-claude-api.md).

Constraints (source: programmatic-tool-calling-claude-api.md): tools with `strict: true` are not supported with programmatic calling; you cannot force it via `tool_choice`; `disable_parallel_tool_use: true` is unsupported; tools whose schema has a recursive `$ref` fail with `Circular $ref detected`; tools from an MCP connector and the computer-use/browser-use toolsets cannot be called programmatically; a response to pending programmatic calls must contain only `tool_result` blocks, text-only content. Tool results from programmatic invocations do not count toward input/output token usage; only the final code execution result and Claude's response do.

This pattern shifts agents from being tool-users (calling one tool at a time) to being micro-programmers (writing code that composes tools), directly embodying the "agent-native interface" philosophy discussed in [[agent-protocols]]. Self-managed sandboxed execution (the client-side search → get_schema → execute pattern from the third-party article) remains a valid alternative design (source: mcp-programmatic-tool-calling-opensandbox-dev.md Currency check).

---

## Property Ordering in Structured Outputs

A subtle behavior: when using structured outputs, required properties appear first, followed by optional properties (within each group, schema order is preserved) (source: anthropic-structured-outputs.md).

If property order matters to your application, mark all properties as required, or account for this reordering in your parsing logic.

---

## HIPAA and Data Retention

Structured outputs are ZDR-eligible (the feature metadata excludes Covered Models). The JSON schema itself is temporarily cached for up to 24 hours since last use for grammar compilation, but no prompt or response data is retained beyond the API response; strict tool use caches tool `input_schema` grammars the same way (source: anthropic-structured-outputs.md, anthropic-strict-tool-use.md). Programmatic tool calling, by contrast, is marked `zdr: not-eligible` (source: programmatic-tool-calling-claude-api.md).

**HIPAA consideration:** structured outputs and strict tool use are HIPAA eligible, but PHI must not be included in schema definitions. Do not include PHI in schema property names, `enum` values, `const` values, or `pattern` regular expressions. PHI should only appear in message content (prompts and responses).

---

## Feature Compatibility

Structured outputs work with (source: anthropic-structured-outputs.md):
- Batch processing (50% discount)
- Token counting (without compilation)
- Streaming
- Combined JSON outputs + strict tool use in the same request

Structured outputs do NOT work with:
- Citations (returns 400 error)
- Message prefilling (incompatible with JSON outputs)
- Programmatic tool calling for `strict: true` tools (see above)

---

## Tool Design Best Practices

Beyond schema constraints, tool definition quality significantly affects performance (source: anthropic-implement-tool-use.md):

**Write extremely detailed descriptions.** Aim for at least 3–4 sentences per tool. Explain what the tool does, when it should be used, when it should NOT be used, and any important caveats.

**Consolidate related operations.** Rather than `create_pr`, `update_pr`, `close_pr` as three tools, use a single tool with an `action` parameter. Fewer, more capable tools reduce selection ambiguity.

**Use `input_examples` for complex tools.** The `input_examples` field provides schema-validated examples of valid inputs. Cost: ~20–50 tokens for simple examples, ~100–200 for complex nested objects. Not supported for server-side tools or client toolsets (computer use, browser use).

**Return only high-signal responses.** Return semantic, stable identifiers (slugs, UUIDs) and only the fields Claude needs for its next step (source: anthropic-implement-tool-use.md).

**Use meaningful namespacing.** When tools span multiple services, prefix with the service name: `github_list_prs`, `slack_send_message`. This becomes important when using tool_search.

---

## Related pages

- [[prompt-engineering]]
- [[agent-best-practices]]
- [[agent-workflows]]
- [[claude-code-skills]]
- [[progressive-disclosure]]
- [[agent-protocols]]
- [[claude-code-mcp]] — MCP tool search configuration in Claude Code
- [[state-of-practice]] — current vs obsolete across the library
