# State of practice, November 2026 — context files and agent artifacts

> **Written 2026-11-29.** This file is a delta over [state-of-practice-2026-10.md](state-of-practice-2026-10.md), and it does not repeat that audit. Two passes feed it. The first was a deep-research run: 25 sources fetched, 25 claims checked, each one adversarially verified by three votes, none refuted. The second was a reading of the vendor mirrors re-fetched on this date (`claude-code/`) and on 2026-11-11 (`cursor/`).
>
> **How to read it.** Each row names its source. "Mirror" means the claim was read in this tree's copy of the vendor page. *High* confidence means first-party docs, verified verbatim. *Medium* means a single study, or a study on older models.

## 1. The short version

Every vendor page and every study agrees on one rule: **always-loaded context is a recurring cost, so keep it short, specific, and limited to what the agent cannot infer.** Everything else should load on demand, through path-scoped rules, skills, subagents, or deferred tools. Anything that must hold every time belongs in deterministic enforcement, such as hooks, linters or CI, not in prose.

## 2. Context files (`CLAUDE.md`, `AGENTS.md`, Cursor rules)

| # | Practice | Confidence | Source |
|---|---|---|---|
| 1 | **Keep each `CLAUDE.md` under 200 lines.** Longer files consume more context and reduce adherence. The figure is a soft recommendation, and Anthropic cites no benchmark for it. | High | [Memory](https://code.claude.com/docs/en/memory), mirror `claude-code/memory/how-claude-remembers-a-project.md` |
| 2 | **`@imports` organize a file but do not save context.** An imported file loads together with the file that imports it. | High | same |
| 3 | **`CLAUDE.md` is advisory.** It reaches the model as a user message after the system prompt, and when two instructions contradict each other, Claude may pick either one. If something must be blocked whatever the model decides, use a `PreToolUse` hook. | High | same |
| 4 | **Layer by load scope.** A `.claude/rules/` file without `paths` loads at launch. A file with a `paths` glob loads only when Claude reads or edits a matching file. Task-specific procedures belong in skills. | High | same |
| 5 | **Claude Code reads `AGENTS.md` natively (v2.1.277+)** when no `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` exists. Remove two older workarounds. A `CLAUDE.md` that only says "read AGENTS.md" should become `@AGENTS.md` or be deleted. A `SessionStart` hook that prints `AGENTS.md` now loads a second copy. | High | same |
| 6 | **Cursor rules: under 500 lines each, focused, composable.** Write them like internal docs. Reference files instead of copying them. Add a rule only after the agent repeats the same mistake. Do not paste style guides (use a linter), common commands, rare edge cases, or code that already exists in the repository. | High | mirror `cursor/rules/rules.md` §Best practices |
| 7 | **Cursor rules need `.mdc`.** A plain `.md` file in `.cursor/rules/` is ignored. `alwaysApply: true` loads in every chat. Otherwise the description decides relevance, or `globs` scope the rule to matching files. Nested `AGENTS.md` files are supported, and the more specific file takes precedence. | High | same |
| 8 | **Content: non-inferable rules only.** Repository overviews do not reduce the steps an agent needs to find the relevant files. Instructions about non-standard tooling and conventions are followed. | Medium | [Gloaguen et al. v3](https://arxiv.org/abs/2602.11988) |
| 9 | **Do not commit LLM-generated context files.** They did not improve success (−0.5% on SWE-bench Lite, −2% on CTXbench, neither significant) and raised cost by 20–23%. This is the evidence behind the "never run `/init` blindly" posts. | Medium | same |
| 10 | **Prune periodically.** Files grow by small additions and are rarely pruned. 67.4% of `CLAUDE.md` files in 1,925 repositories changed across several commits. The authors call this "context debt". | Medium | [Agent READMEs, arXiv 2511.12884](https://arxiv.org/html/2511.12884v1) |

### The two `AGENTS.md` studies measure different things

Cite the two together, never one without the other:

- **ETH / LogicStar ([2602.11988](https://arxiv.org/abs/2602.11988)) measures success and cost.** Context files do not generally improve task success, and they add 2.5–3.9 agent steps per task.
- **Lulla et al., JAWs 2026 ([2601.20404](https://arxiv.org/html/2601.20404)) measures efficiency.** It ran gpt-5.2-codex on 124 merged PRs. A root `AGENTS.md` cut median wall-clock time by 28.64% and mean output tokens by 20.08%. It did not measure correctness, and its PRs were small (≤100 LoC).

Read together: a short, developer-written file of non-inferable rules can make an agent faster without making it more correct. A long or generated file only makes it more expensive.

## 3. Agent artifacts

| # | Artifact | Practice | Confidence | Source |
|---|---|---|---|---|
| 11 | Skills | **Keep `SKILL.md` under 500 lines**, about 5,000 tokens, and move detailed reference material into supporting files. Once loaded, the body stays in context for the rest of the session. | High | [Skills](https://code.claude.com/docs/en/skills), `shared/skills-standard/agentskills-specification.md`, `shared/skill-authoring-best-practices.md` |
| 12 | Skills | **Front-load the description.** The listing truncates `description` plus `when_to_use` at 1,536 characters (configurable via `skillListingMaxDescChars`). This replaces the older 2% / 16,000-character budget. `disable-model-invocation` removes the description from context. | High | same |
| 13 | Skills | **After compaction, a skill is re-attached only up to its first 5,000 tokens**, within a combined budget of 25,000 tokens. Put what must survive compaction early in the body. | High | same |
| 14 | Commands | **Custom commands are merged into skills.** `.claude/commands/*.md` keeps working, and Claude can now invoke it on its own. To stop that, edit the command. Convert it to `.claude/skills/<name>/SKILL.md` only when it needs more than one file, such as supporting scripts. The folder name stays the command name. | High | mirror `claude-code/skills/extend-claude-with-skills.md` |
| 15 | Subagents | **Only `name` and `description` are required.** The description is the delegation signal, and it sits in the main context. A startup warning fires when the combined custom descriptions exceed 15,000 tokens, but every subagent still loads. | High | [Subagents](https://code.claude.com/docs/en/sub-agents) |
| 16 | Subagents | **Use a subagent for context isolation first.** It does noisy side work and returns a summary. Tool restriction, focused prompts, reuse and a cheaper model are secondary benefits. | High | same |
| 17 | Hooks (Claude Code) | **Hooks are the enforcement layer.** There are five handler types: `command`, `http`, `mcp_tool`, `prompt` and `agent` (experimental). On most events, a hook that fails or times out lets the action go ahead, so a policy hook with a wrong path or a crashing script lets everything through. Set `onFailure: "block"` on a `command`, `http` or `mcp_tool` hook that must fail closed (v2.1.295+; v2.1.328+ on `mcp_tool`). Use the `if` field (permission-rule syntax) to filter inside a matcher. Hooks from settings and plugins also run inside subagents. | High | mirror `claude-code/hooks/claude-hook-reference-doc.md` |
| 18 | Hooks (Cursor) | **Most failures fail open by default.** Crashes, timeouts and non-zero exits other than `2` let the action through, unless `failClosed: true` is set. Set it on security-critical hooks such as `beforeMCPExecution`. Invalid JSON blocks. Cursor can also load Claude Code hooks. | High | mirror `cursor/hooks/hooks-guide.md` |
| 19 | Tools / MCP | **Use a minimal tool set with no overlapping tools.** If an engineer cannot say which tool applies, the agent cannot either. Deferred loading and tool search lower the token cost, but they do not remove the ambiguity. | Medium | [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| 20 | All prose | **Write at the right altitude.** Avoid both brittle if-else scripts and vague guidance that assumes shared context. Prefer a few diverse, canonical examples to a long list of edge cases. | Medium | same |

## 4. Why short wins: degradation evidence

| Finding | Confidence | Source | Limit |
|---|---|---|---|
| **Context rot.** Performance falls as input grows, even at constant task difficulty, across 18 models. On LongMemEval, a focused prompt of about 300 tokens beat the full prompt of about 113K tokens on every model. | High | [Chroma](https://www.trychroma.com/research/context-rot); adopted as a premise by [Anthropic](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Chroma is a retrieval vendor. The gap tested is far larger than typical context-file bloat. |
| **Instruction density.** At 500 simultaneous instructions, the best models reach about 68%. Reasoning models hold to about 150 instructions and then decay. Small models decay from low densities. | Medium (2–1 vote on the headline) | [IFScale, arXiv 2507.11538](https://arxiv.org/abs/2507.11538) | A synthetic keyword task with mid-2025 models. It is the strongest argument for a lean context for small-model subagents. |

The October audit's caution still stands: none of these studies has been rerun on the 5.5 family. The direction of the effect is well supported, but the absolute thresholds are not.

## 5. No longer makes sense (additions to October)

| Old practice | Now | Source |
|---|---|---|
| A `CLAUDE.md` that only points to `AGENTS.md`, or a `SessionStart` hook that prints it | Native `AGENTS.md` reading (row 5). The hook duplicates context. | Memory |
| Splitting a long `CLAUDE.md` with `@imports` "to save tokens" | No saving: imports load in full. Use `paths`-scoped rules or skills. | Memory |
| Running `/init` and committing the output unreviewed | Generated files show no success gain and cost 20%+ more. Write the non-inferable rules by hand. | Gloaguen et al. v3 |
| Repository overviews and directory tours in context files | Not helpful; the agent explores anyway. | same |
| Long laundry lists of edge cases in rules | Use a few canonical examples. Add a rule only for a mistake the agent repeats. | Anthropic; `cursor/rules/rules.md` |
| `.claude/commands/` as a separate artifact type | Merged into skills. | Skills mirror |
| Assuming a failed or timed-out hook blocks the action | On most events it fails open. Claude Code blocks only with `onFailure: "block"`. Cursor blocks crashes, timeouts and non-`2` exits only with `failClosed: true`, but invalid JSON always blocks. | Hook mirrors |
| Skill listing budget of 2% of context / 16,000 characters | 1% of the window, 1,536 characters per entry. | Skills |

### Snapshots deleted on 2026-11-29

The October audit marked these files `Superseded` or `Obsolete`, so they were deleted ([ADR-0018](../adr/0018-docs-snapshots-carry-currency-blocks.md)). Git history keeps them. The October audit table in [state-of-practice-2026-10.md](state-of-practice-2026-10.md) §7 still counts them, because it records that audit as it was run.

| Deleted file | Verdict | Read instead |
|---|---|---|
| `agentic-engineering/research-plan-implement-rpi.md` | Superseded: HumanLayer's April 2026 talk "Everything We Got Wrong About Research-Plan-Implement" | `state-of-practice-2026-10.md` §3, "Superseded by their own authors" |
| `context-engineering/pi-context-zone-github.md` | Superseded: percentage zones replaced by a fixed ~100K-token warning | `state-of-practice-2026-10.md` §3, "Overtaken by the 1M default" |
| `human-layer-project/humanlayer-repository-analysis.md` | Obsolete: the repository is deprecated | same §3 |
| `mcp/mcp-http2-http3-reddit.md` | Superseded by MCP revision 2026-07-28 | `mcp/mcp-specification.md` |

The wiki was recompiled the same day: the pages `pi-context-zone` and `human-layer` were deleted, and `rpi-workflow`, `subagents` and `context-engineering` were re-sourced.

## 6. Not verified, or not covered

- No verified quantitative guidance on Cursor `.mdc` rules beyond the vendor's 500-line advice, and none on how many always-apply rules degrade adherence.
- OpenAI's `AGENTS.md` guidance (`developers.openai.com/codex/guides/agents-md`) was fetched, but no claim from it survived synthesis.
- Plugin packaging and slash-command design have no evidence base beyond the vendor docs mirrored in `claude-code/plugins/` and `cursor/plugin/`.
- Open questions: does a minimal, hand-written file of non-inferable rules raise success on late-2026 models? Where is the instruction-density threshold for Haiku-class subagents? Does periodic pruning measurably improve adherence?
- The vendor numbers above (200 lines, 500 lines, 1,536 characters, 15,000 tokens) are defaults or recommendations. Several can be configured, and none is a hard limit.
