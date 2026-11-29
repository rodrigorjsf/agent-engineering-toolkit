# Context Engineering

**Summary**: The discipline of managing all context fed to an LLM — instructions, examples, retrieved data, tool outputs — to maximize signal density per token and minimize degradation from noise, staleness, and position effects.
**Sources**: research-context-engineering-comprehensive.md, research-context-rot-and-management.md, a-guide-to-agents.md, research-whitespace-and-formatting.md, advanced-context-engineering-coding-agents-dev.md, agents-md-is-a-liability-paddo.md, context-engineering-commercial-agents-jeremy-daly.md, context-engineering-most-important-skill-dev.md, context-stops-being-scarce-paddo.md, million-token-context-window-syntackle.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md, shedding-dead-context-ryan-spletzer.md, dynamic-workflows.md, monorepos-and-large-repos.md
**Last updated**: 2026-11-29

---

Context engineering has replaced "prompt engineering" as the dominant framing for working with LLMs. Where prompt engineering focuses on crafting a single input, context engineering manages the entire context window across turns, tools, and sessions.

## Core Principle

Every token must earn its place. The test: "Would removing this cause the agent to make mistakes?" If not, cut it. Irrelevant content actively harms reasoning — simple math accuracy drops from **0.92 → 0.68** with just 3,000 filler tokens (source: Levy et al., ACL 2024).

## The Token Budget

- Frontier LLMs were reported to follow ~**150–200 instructions** with consistency; smaller models handle fewer (source: Humanlayer research). The refresh could not verify this budget for 2026 models; the IFScale benchmark is the measured anchor (see Dead Context below) (source: a-guide-to-agents.md)
- Adding instruction N interacts with all existing instructions via **n² pairwise attention relationships** — context growth is superlinear in cognitive load
- Configuration files (CLAUDE.md, AGENTS.md) load on **every request** — bloat directly wastes budget
- Target under 200 lines per config file (~2,000–4,000 tokens); Claude Code docs still say "target under 200 lines per CLAUDE.md file" (source: research-context-engineering-comprehensive.md)
- Claude Code now reads `AGENTS.md` natively when no `CLAUDE.md` exists (v2.1.277+) (source: a-guide-to-agents.md)
- Comprehensive prompt compression achieves 4–20× reduction; naive minification destroys the structure compression preserves
- Practical threshold: reasoning quality degrades around **3,000 filler tokens** (Levy et al., ACL 2024)

## Position Effects (Lost in the Middle)

Performance follows a U-shaped curve across the context window:

| Position | Recall Quality                      | Recommendation                        |
| -------- | ----------------------------------- | ------------------------------------- |
| Start    | High (primacy effect)               | Critical instructions, system prompts |
| Middle   | 10–20% drop (Liu et al., TACL 2023) | Reference data, documents             |
| End      | High (recency effect)               | Queries, final instructions           |

Place long documents at the top and queries at the bottom — this exploits the primacy/recency effect and improves performance by up to 30%. Anthropic's guidance puts long data at the top and the query last; nothing recommends the middle for reference data (source: research-context-engineering-comprehensive.md).

The U-shape is not a fixed curve: it is strongest up to ~50% window fill and becomes a recency bias near the limit (source: million-token-context-window-syntackle.md). Liu et al. tested 2023 models, and the 10–20% figure was not re-verified on current models (source: research-context-rot-and-management.md).

## Four Strategies for Context Management

1. **[[progressive-disclosure]]** — Load instructions conditionally (skills, path-scoped rules, subagent summaries) instead of dumping everything into the main prompt
2. **Compaction** — Summarize accumulated context when nearing the window limit. The lightest-touch approach is **tool result clearing** (replacing verbose tool outputs with summaries). For conversations, ask the model to summarize. The simplest approach matches sophisticated alternatives.
3. **Structured note-taking** — Agent writes notes persisted outside the context window (JSON state files, progress.txt, git commits). The agent can reload specific notes on demand rather than carrying all history in context. This is [[prompt-engineering]]'s state tracking applied to context management. In long cross-package sessions, save the plan to a markdown file: a file survives compaction, where conversation history may not (source: monorepos-and-large-repos.md).
4. **[[subagents]]** — Route complex research to isolated contexts; return only summaries (1,000–2,000 tokens) instead of tens of thousands of exploration tokens. JIT documentation is a variant: let the agent generate docs during planning, then use those docs (not the raw exploration) in execution.
5. **Dynamic workflows** — Move the orchestration loop into a script the runtime executes, so intermediate agent results live in script variables instead of Claude's context window; the main context then holds only the final answer rather than the full exploration trail (source: dynamic-workflows.md). See [[claude-code-workflows]].

### Choosing a Strategy

| Symptom                                   | Strategy               |
| ----------------------------------------- | ---------------------- |
| Context grows large across many turns     | Compaction             |
| Agent forgets earlier decisions           | Structured note-taking |
| Single task needs deep exploration        | Subagents              |
| Instructions compete with data for tokens | Progressive disclosure |

## The Dumb Zone (historical framework, superseded)

An earlier framework split context utilization into Smart (0–40%), Warm (40–70%) and Dumb (70%+) zones, with the 40% line as the point to compact or restart. That percentage was calibrated on 200K windows. Every current Claude model has a 1M window, where 40% would be 400K tokens, and HumanLayer itself replaced the rule with a fixed ~100K-token warning (source: state-of-practice-2026-10.md, advanced-context-engineering-coding-agents-dev.md). The advice did not go away; it got stricter in absolute terms. See [[state-of-practice]].

The two mechanisms still stand: **attention dilution** (finite attention spread across more tokens leaves less per instruction) and **trajectory poisoning** (errors and irrelevant tokens from early turns bias future generations in the same session) (source: advanced-context-engineering-coding-agents-dev.md).

"Intentional compaction is mandatory" is weakened: Claude Code auto-compacts native-1M models at about 967K tokens, and Anthropic dropped context resets from its long-running harness once Opus 4.5 removed "context anxiety". Hand-written handoff artifacts remain useful, not a survival requirement (source: advanced-context-engineering-coding-agents-dev.md). See [[rpi-workflow]] for phase-based compaction.

### Dead Context

"Dead context" is instruction and tool overhead that consumes tokens before any work begins. A 200K context window can have 40%+ consumed by plugins, skills, and CLAUDE.md on load — before a single task token. On the default 1M window the same 80K of startup overhead is 8%. MCP tool schemas are now deferred by default and loaded through tool search, but every skill description is still in context on every turn (capped at 1,536 characters each), so unused skills remain dead context (source: shedding-dead-context-ryan-spletzer.md).

Audit dead context:
- Scope plugins per project, not globally
- Remove skills not relevant to current work
- Test effective budget with a bare context first
- IFScale benchmark: at 500 instructions, agents follow only ~68% and skip 1 in 3 (source: agents-md-is-a-liability-paddo.md). It is a synthetic keyword task on mid-2025 models; no rerun on 2026 models was verified (source: agents-md-is-a-liability-paddo.md, state-of-practice-2026-11.md)
- ETH Zurich's "Evaluating AGENTS.md" (v3, 29 Sep 2026): context files raise inference cost by ~20% without a statistically significant gain in task success (source: agents-md-is-a-liability-paddo.md)
- Move conventions and reference content out of always-loaded CLAUDE.md into on-demand mechanisms — skills, plugins, or an MCP code-search/RAG server — so the convention text only enters context when the relevant area is touched (source: monorepos-and-large-repos.md)

## Large Context Windows and Their Limits

1M tokens is now the default on every current Claude model (Fable 5.1, Opus 5.5, Sonnet 5.5, Haiku 5.5), with no beta header. This turns "context is scarce" into "context is not free": the binding constraint shifts from fitting to quality and cost (source: context-stops-being-scarce-paddo.md, context-engineering-most-important-skill-dev.md). Haiku 5.5 reprices the whole request at 5× once the prompt exceeds 100K tokens (source: context-stops-being-scarce-paddo.md). Anthropic's docs still state that accuracy and recall degrade as token count grows, even at 1M (source: million-token-context-window-syntackle.md). See [[context-rot]].

Dated measurement: MRCR v2 for Opus 4.6 showed ~92% accuracy at 256K and ~78% at 1M, a 14-point drop. No equivalent 1M scores were verified for the 5.5 generation, so the size of the drop today is unknown (source: million-token-context-window-syntackle.md).

The practical effect: longer uninterrupted sessions are viable, but **context engineering remains mandatory**. More tokens available ≠ better outcomes. Selective, structured loading still outperforms context stuffing. "1M is a safety net, not a target" (source: context-stops-being-scarce-paddo.md). See [[long-context-lost-in-middle]].

## Memory Scopes and Types (Production Systems)

For multi-tenant agent systems, context must be partitioned by scope to avoid bleed:

| Scope | Content | Lifetime |
|-------|---------|---------|
| **Global** | Platform-wide policies, security constraints | Permanent |
| **Tenant** | Organization preferences, integrations | Persistent |
| **User** | Personal settings, history | Persistent |
| **Session** | Current task context, active facts | Ephemeral |

Memory types within each scope:

- **Policy** — rules and constraints (e.g., "never expose PII")
- **Preference** — behavioral settings (e.g., "output in JSON")
- **Fact** — domain knowledge (e.g., "customer X uses plan Y")
- **Episodic** — event history (e.g., "last login was Monday")
- **Trace** — execution records for debugging and audit

The canonical source of truth is the **event log + structured memory**. The retrieval index is an acceleration layer, not the source of truth. Separating these prevents stale retrievals from corrupting state (source: context-engineering-commercial-agents-jeremy-daly.md). Anthropic's Managed Agents design (April 2026) makes the same split: append-only session log, replaceable harness, sandboxes (source: context-engineering-commercial-agents-jeremy-daly.md).

## The 'Ball of Mud' Anti-Pattern

A common failure mode (documented in Anthropic's agent guide): the agent misbehaves → you add a rule → it misbehaves differently → you add another rule → the config becomes an unmaintainable mess. Auto-generated files compound this problem because they start large and rules only accumulate.

The fix is the **deletion test**: regularly review every instruction and ask "Would removing this cause the agent to make mistakes?" If removing it has no effect, it was noise. This connects directly to the [[evaluating-agents-paper]]'s finding that LLM-generated context files hurt performance.

## Formatting: Structure Over Minimalism

Whitespace is nearly free. A blank line costs 1 token (same as 4× blank lines). Structural formatting measurably improves output:

| Format           | Token Cost vs. Plain Text | Value                     |
| ---------------- | ------------------------- | ------------------------- |
| Markdown headers | +81%                      | Clear section boundaries  |
| XML tags         | +165%                     | Unambiguous delimiters    |
| YAML vs. JSON    | YAML saves ~30%           | Lower overhead for config |

Well-formatted 1,000-token prompt beats a wall-of-text 900-token prompt. Cut content, not formatting. The token figures are GPT-4o `o200k_base` numbers; Claude's tokenizer differs and changed again with Opus 4.7, so use the token-counting API for Claude (source: research-whitespace-and-formatting.md).

## Related pages

- [[context-rot]]
- [[progressive-disclosure]]
- [[prompt-engineering]]
- [[whitespace-and-formatting]]
- [[multilingual-performance]]
- [[long-context-lost-in-middle]]
- [[harness-engineering]]
- [[rpi-workflow]]
- [[claude-code-workflows]]
- [[state-of-practice]]
