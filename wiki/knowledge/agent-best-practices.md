# Agent Best Practices

**Summary**: Cross-platform development guide synthesizing effective agent workflows from both Claude Code and Cursor documentation — covering the harness model (instructions + tools + model), context management, plan-first approaches, rule/skill differentiation, and code review rigor.
**Sources**: agent-best-practices.md, research-agent-workflows-and-patterns.md, a-guide-to-agents.md, building-agent-harness-martin-richards.md, skill-issue-harness-engineering-for-coding-agents.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md, analysis-research-llm-context-optimization.md
**Last updated**: 2026-11-29

---

## Agent Harness Model

Every coding agent = **Instructions** + **Tools** + **Model**

| Component    | Purpose             | Examples                               |
| ------------ | ------------------- | -------------------------------------- |
| Instructions | Guide behavior      | CLAUDE.md, .cursor/rules/, AGENTS.md   |
| Tools        | Extend capabilities | Terminal, browser, search, MCP servers |
| Model        | Core reasoning      | Claude, GPT, etc.                      |

**Harness quality outweighs model choice.** LangChain measured a 52.8% → 66.5% success rate improvement by improving only the harness configuration, with the same underlying model (source: building-agent-harness-martin-richards.md); the October 2026 currency check could not verify these figures. Model upgrades are typically smaller gains than harness improvements, but Anthropic cautions that harness pieces encode assumptions about what the model cannot do and must be re-tested as models improve (source: state-of-practice-2026-10.md). See [[harness-engineering]] for full treatment.

## MCP Server Configuration Gotchas

MCP servers extend agent tool sets but carry context cost. Historically every registered MCP server tool description loaded on every request; Claude Code now defers MCP tool schemas by default, but deferred loading lowers token cost without removing tool ambiguity, so keep a minimal tool set with no overlapping tools (source: state-of-practice-2026-10.md, state-of-practice-2026-11.md).

Common problems:
- **Too many tools → early dumb zone entry** — 50+ tools from multiple MCP servers can push context into the "dumb zone" before any task token arrives (the 40% figure is a 200K-era framing; HumanLayer now warns at a fixed ~100K tokens, and 1M is the default window on current Claude models) (source: state-of-practice-2026-10.md)
- **Broad capability servers** — A server offering 30 file operations is worse than a purpose-specific server offering 5 targeted operations (needs verification: no source in docs/)
- **Unused servers** — Remove MCP servers that aren't used in a project; they still burn tokens

Best practice: register only the MCP servers needed for the current project scope. Use [[claude-code-plugins]] and project-scoped settings to control which servers are active per project (source: skill-issue-harness-engineering-for-coding-agents.md).

## Workflow Principles

### 1. Plan Before Implementing

- Use Plan Mode (Shift+Tab in Cursor) to research before coding
- **Spec → Plan → Execute** separates thinking from doing
- Discrete loops prevent "getting over your skis"

### 2. Context Management

- Let the agent find files on demand — don't manually tag everything
- Fresh conversations when switching tasks (stale context poisons reasoning)
- After 2 failed corrections, `/clear` and restart (source: analysis-research-llm-context-optimization.md, quoting the Claude Code best-practices guidance; needs verification: not found in a vendor mirror under docs/)
- Failed approaches accumulate and degrade performance
- Start a fresh context with state on disk in preference to compacting (source: state-of-practice-2026-10.md)

### 3. Rules vs Skills

| Aspect      | Rules                       | Skills                              |
| ----------- | --------------------------- | ----------------------------------- |
| Loading     | Always or glob-matched      | On relevance or manual              |
| Content     | Static context, conventions | Dynamic workflows, domain knowledge |
| Size        | Short, focused              | Multi-phase, can reference files    |
| When to add | Agent repeats same mistake  | Reusable multi-step workflow        |

### 4. Specific Prompts

"Write a test for auth.ts covering the logout edge case" beats "Write tests."

### 5. Code Review Rigor

Treat AI output like a junior developer's code review — verify, don't trust blindly.

## Anti-Patterns

| Anti-Pattern                           | Why It Fails                                     |
| -------------------------------------- | ------------------------------------------------ |
| Copying entire style guides into rules | Bloats context; agent already knows conventions  |
| Documenting every command              | Agent knows npm, git, pytest                     |
| Adding rules for rare edge cases       | Low signal-to-noise ratio                        |
| One-shotting complex projects          | Models perform poorly without verification loops |
| Duplicating codebase knowledge         | Agent can read the code itself; repository overviews "are not helpful" (Gloaguen et al. v3) |
| Committing unreviewed `/init` output   | LLM-generated context files show no significant success gain (-0.5% SWE-bench Lite, -2% CTXbench) and cost 20-23% more (source: state-of-practice-2026-11.md) |
| Pointing `CLAUDE.md` at `AGENTS.md` by symlink or hook | Claude Code reads `AGENTS.md` natively since v2.1.277 when no `CLAUDE.md` exists; a `SessionStart` hook printing it loads a second copy (source: a-guide-to-agents.md, state-of-practice-2026-11.md) |

## Context Budget Rules

- Keep config files under **200 lines** (~2,000–4,000 tokens); the 200-line figure is a soft Anthropic recommendation with no cited benchmark (source: state-of-practice-2026-11.md)
- The **~150–200 instructions** consistency limit attributed to HumanLayer could not be verified for 2026 models (source: a-guide-to-agents.md). The closest evidence, IFScale (mid-2025 models, synthetic keyword task), has reasoning models holding to about 150 instructions then decaying; none of it is rerun on the 5.5 family (source: state-of-practice-2026-11.md)
- `@imports` organize a file but do not save context; use `paths`-scoped rules or skills (source: state-of-practice-2026-11.md)
- Every token in always-loaded files loads on **every request**
- Test: "Would removing this cause mistakes?" If not, cut it

## Parallel Execution

- **Claude Code**: Subagents (nest three layers by default; the old "subagents cannot spawn subagents" rule is gone), agent teams (experimental) (source: state-of-practice-2026-10.md)
- **Cursor**: Worktrees (`/worktree`), `/best-of-n` for model comparison; the source post says to pick the worktree option from the agent dropdown, but current docs limit UI-native worktrees to the Agents Window (source: agent-best-practices.md)
- Both: Route research to subagents, keep main context focused

## Two-Agent Architecture (Long-Running Tasks)

1. **Initializer** (first session) — creates structured artifacts (feature list, progress file)
2. **Coding Agent** (incremental) — picks up from artifacts, makes progress, updates state
3. Use **JSON for state** (model less likely to corrupt vs. Markdown)
4. Use **git history as state tracking** mechanism
5. Anthropic's later long-running harness dropped sprint decomposition and per-sprint evaluation with Opus 4.6; the planner and one end-of-run evaluator pass remain (source: state-of-practice-2026-10.md)

## Related pages

- [[agent-workflows]]
- [[context-engineering]]
- [[progressive-disclosure]]
- [[agent-configuration-files]]
- [[evaluating-agents-paper]]
- [[harness-engineering]]
- [[rpi-workflow]]
- [[state-of-practice]]
- [[agent-protocols]]
