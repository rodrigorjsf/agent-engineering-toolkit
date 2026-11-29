# Agent Workflows

**Summary**: Proven patterns for structuring LLM agent work — from the fundamental Explore → Plan → Code → Verify loop to multi-agent architectures and progressive context strategies that prevent one-shotting complex projects.
**Sources**: research-agent-workflows-and-patterns.md, a-guide-to-agents.md, analysis-a-guide-to-agents.md, dynamic-workflows.md, goals.md, parallel-sessions-worktrees.md, agent-teams.md, creating-custom-subagents.md, analysis-research-llm-context-optimization.md, state-of-practice-2026-10.md
**Last updated**: 2026-11-29

---

## The Fundamental Loop

Claude performs dramatically better when it can verify its own work:

```
Explore → Plan → Code → Verify → (loop if needed)
```

Discrete loops prevent one-shotting complex projects. Planning separated from execution improves outcomes (source: research-agent-workflows-and-patterns.md). The refreshed revision block of that research document says these workflows are still valid: they match current Anthropic guidance (explore → plan → code → verify, initializer plus coding agent, structured state artifacts, progressive disclosure) (source: research-agent-workflows-and-patterns.md). One change of context: all current Claude models have a 1M-token window, so running out of context mid-implementation bites later, but Anthropic still documents context rot and curation as necessary (source: research-agent-workflows-and-patterns.md). See [[state-of-practice]] for which claims in the library still hold.

## Five Core Patterns

### 1. Spec → Plan → Execute

Separate planning from execution entirely. Planning agent researches and produces a structured plan; execution agent follows it. Prevents "getting over your skis" on complex projects.

### 2. Two-Agent Architecture (Long-Running Tasks)

- **Initializer** (first session): Creates structured artifacts (JSON feature list, progress file, architecture docs)
- **Coding Agent** (incremental sessions): Picks up work from artifacts, makes progress, updates state
- State tracking via JSON (model less likely to inappropriately modify vs. Markdown) and git history (source: research-agent-workflows-and-patterns.md)

### 3. Subagent Delegation

Route complex research to [[subagents]] to keep the main context focused:

- Subagents return only a summary (1,000–2,000 tokens, a community figure) vs. exploration tokens (tens of thousands); only the final report returns to the parent (source: creating-custom-subagents.md)
- Main agent stays within its token budget and focused on the current task
- Subagents can now nest three layers deep by default, so a delegated task can itself split into parallel subtasks; `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` changes the limit (source: creating-custom-subagents.md)
- The built-in Explore subagent runs on the main conversation's model, not Haiku (source: research-agent-workflows-and-patterns.md, creating-custom-subagents.md)

### 4. Progressive Context Loading

Implement [[progressive-disclosure]] for instructions:

- Path-scoped rules trigger only when matching files are read; subdirectory `AGENTS.md` files also load on demand when no `CLAUDE.md` exists there, and Claude Code v2.1.277+ reads `AGENTS.md` natively when no `CLAUDE.md` is present, so the symlink is no longer required (source: research-agent-workflows-and-patterns.md, a-guide-to-agents.md)
- Skills load full instructions only when invoked
- Subagent summaries replace full exploration traces

### 5. Orchestrator Pattern

Team lead coordinates multiple agents working in parallel:

- Shared task list with claim/complete workflow
- Task dependencies prevent premature work
- Direct communication between teammates
- Available in Claude Code via Agent Teams (experimental, disabled by default) (source: agent-teams.md)

Claude Code now also provides a *codified* orchestrator primitive — dynamic workflows — where the plan lives in a rerunnable script rather than in Claude's turn-by-turn decisions (source: dynamic-workflows.md). The refreshed comparison table has four columns — subagents, skills, agent teams, workflows — and answers who decides what runs next: Claude turn by turn for subagents and skills, the lead agent for teams, the script for workflows (source: dynamic-workflows.md). See [[claude-code-workflows]]. Worktrees are the file-isolation substrate underneath these parallel/orchestrator patterns (source: parallel-sessions-worktrees.md); see [[claude-code-worktrees]]. Worktree-isolated sessions enforce isolation on every subagent they spawn (source: parallel-sessions-worktrees.md).

## Session-Continuing Autonomous Approaches

Several Claude Code mechanisms keep a session working autonomously; they differ by *what starts the next turn* (source: goals.md):

- **`/goal`** — the next turn starts when the previous one finishes, and the run stops when the small fast model confirms the condition is met or judges it impossible, when a turn fails on an error you have to fix, or when you run `/goal clear`; in an interactive session an idle check-in or automatic retry can also start a turn (source: goals.md)
- **`/loop`** — the next turn starts on a time interval (source: goals.md)
- **Stop hook** — fires after every turn (source: goals.md)
- **auto mode** — does *not* start a new turn; it only auto-approves tool calls within one (source: goals.md)
- **cross-session messaging** — lets Claude pass findings between sessions you run yourself, without a team (source: agent-teams.md)

`/goal` and auto mode are complementary: auto mode removes per-tool prompts while `/goal` removes per-turn prompts (source: goals.md).

## Context Management During Workflows

| Strategy                        | Complexity | Effectiveness                      |
| ------------------------------- | ---------- | ---------------------------------- |
| Auto-compaction (summarization) | Low        | Matches sophisticated alternatives (historical; see note below) |
| JSON state files                | Low        | Reliable for structured data       |
| Git-based state tracking        | Medium     | Natural for code-producing agents  |
| External memory (CLAUDE.md)     | Medium     | Persistent across sessions         |
| Subagent architecture           | High       | Best for parallel/complex work     |

Boris Cherny's principle applies: prefer simple, straightforward solutions over complex memory architectures. Auto-compaction via summarization (asking Claude to summarize its context) works as well as more sophisticated approaches (source: research-agent-workflows-and-patterns.md, §13.6, quoting Cherny on the Latent Space podcast; the "as well as more sophisticated approaches" wording is a paraphrase, needs verification: the quote says only "the simple thing usually works"). Current guidance prefers a fresh context with state on disk over compacting (source: state-of-practice-2026-10.md). The refreshed research revision also updates auto memory to load the "first 200 lines or 25KB", not just 200 lines (source: research-agent-workflows-and-patterns.md). The Harper Reed and Latent Space quotes in that document are historical and were not re-checked (source: research-agent-workflows-and-patterns.md).

## Anti-Patterns

- **One-shotting complex projects** — Fails predictably; use discrete loops
- **Accumulating failed approaches** — After 2 failed corrections, clear context and restart (source: analysis-research-llm-context-optimization.md; needs verification: not found in a vendor mirror under docs/)
- **Overly generic instructions** — Specific credentialed personas outperform generic "helpful assistant" labels (needs verification: persuasion-principles.md recommends credentialed personas but has no outperformance measurement; no source in docs/)
- **Aggressive delegation language** — Replace "CRITICAL: You MUST" with normal guidance "Use when..."; Anthropic's current guide still says to dial this back (source: a-guide-to-agents.md, analysis-a-guide-to-agents.md)

## Related pages

- [[subagents]]
- [[progressive-disclosure]]
- [[context-engineering]]
- [[claude-code-subagents]]
- [[cursor-subagents]]
- [[claude-code-workflows]]
- [[claude-code-agent-teams]]
- [[claude-code-worktrees]]
- [[state-of-practice]]
