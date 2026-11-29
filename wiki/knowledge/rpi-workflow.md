# RPI Workflow

**Summary**: The Research-Plan-Implement (RPI) workflow structures AI coding work into sequential phases, each producing a written artifact that serves as the clean starting context for the next — preventing the compounding confusion of unstructured "vibe coding." RPI as originally published by HumanLayer was revised by HumanLayer itself in 2026; the staged, artifact-driven shape survives, the "review the plan, not the code" claim does not.
**Sources**: research-plan-implement-review-tyler-burleigh.md, agentic-software-modernization-markus-harrer.md, harness-engineering.md, building-agent-harness-martin-richards.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md, skill-issue-harness-engineering-for-coding-agents.md
**Last updated**: 2026-11-29

---

## Status: RPI as originally published was revised

RPI as originally published by HumanLayer, including "review the plan, not the code", has been superseded by its own authors. HumanLayer published "Everything We Got Wrong About Research-Plan-Implement" (April 2026) and moved toward a longer sequence and reading the code. (source: state-of-practice-2026-10.md, state-of-practice-2026-11.md) The page that documented the original workflow (`research-plan-implement-rpi.md`) was deleted from `docs/` for this reason; this page is re-sourced from the remaining third-party write-ups, which the currency checks rate as partially outdated or current but not authoritative on HumanLayer's present position. See [[state-of-practice]] for what is current.

## HumanLayer's current position

Two parts of HumanLayer's earlier stance still hold: a human reviews before code is written, and reads the code in small slices. (source: state-of-practice-2026-10.md, §2 row 14) What changed:

- **Review of code is back.** HumanLayer's 2026 writing says "harness engineering is not enough" and that "the lights off factory does not work": passing tests does not reward maintainability, so humans still need to read the code. (source: skill-issue-harness-engineering-for-coding-agents.md, agentic-software-modernization-markus-harrer.md, via the currency checks)
- **Defects accumulate.** HumanLayer's SlopCodeBench reports say every model tested added defects and complexity over time. (source: agentic-software-modernization-markus-harrer.md)
- **The ~40% "dumb zone" is replaced.** HumanLayer now warns at a fixed ~100K tokens, not a percentage, and 1M-token windows are the default on current Claude models. (source: state-of-practice-2026-10.md, §3)
- **The repository is deprecated.** Its README calls the HumanLayer / CodeLayer code "pretty much all deprecated"; the current packaging is the `humanlayer/skills` repo. (source: state-of-practice-2026-10.md, §3; skill-issue-harness-engineering-for-coding-agents.md) See [[harness-engineering]].

Open item: the expansion of HumanLayer's newer acronym was not verified. (source: state-of-practice-2026-10.md, §6)

## The Leverage Model

The core insight behind the workflow is a hierarchy of leverage, attributed to Dex Horthy: **1 bad line of plan == 100 bad lines of code**, and errors caught earlier affect everything downstream. Harrer uses this to argue for shifting human review "left", to the research results and the plan. (source: agentic-software-modernization-markus-harrer.md) Burleigh gives the same ordering: errors in research and planning cascade into everything downstream. (source: research-plan-implement-review-tyler-burleigh.md)

Caveat: the "you don't have to review line-by-line" corollary is the part HumanLayer walked back (see above). Treat early review as additive to reading the code, not a replacement. (source: agentic-software-modernization-markus-harrer.md)

## Why Unstructured AI Coding Fails

Without structure, the pattern is consistent: the model produces something close but not right, the session becomes a series of corrections, the model carries forward bad assumptions, and the context window fills with failed attempts. (source: research-plan-implement-review-tyler-burleigh.md)

The fundamental bottleneck in AI-assisted development is not code generation speed — it is ensuring the model understands what to build before it starts building. The same convergent conclusion was reached independently at HumanLayer, Superpowers, Atelier, and Thoughtworks. (source: building-agent-harness-martin-richards.md)

## The Phases

The phases below follow Burleigh's workflow, which the currency check rates "closer to HumanLayer's revised 2026 position ('read the code') than original RPI was". (source: research-plan-implement-review-tyler-burleigh.md)

### Phase 1: Research

**Goal**: Navigate the codebase (or do web research for greenfield work) and write everything to `RESEARCH.md`. Read it yourself and revise; the model may miss things. A fresh session then reviews `RESEARCH.md` for accuracy and completeness. (source: research-plan-implement-review-tyler-burleigh.md)

Noisy operations (glob, grep, read) belong in [[subagents]], which return compacted summaries so the parent thread stays clean. (source: harness-engineering.md)

**Human review checkpoint** (highest leverage): verify correct understanding of codebase structure, relevant files and information flow, and no false assumptions. (source: research-plan-implement-review-tyler-burleigh.md)

### Phase 2: Plan

**Goal**: Specify exactly which changes are needed and how to verify them. In a new session, give the agent the problem statement, have it read `RESEARCH.md` and write `PLAN.md`; for complex work, also `PLAN-CHECKLIST.md` breaking the work into phases. (source: research-plan-implement-review-tyler-burleigh.md)

Burleigh adds an annotation cycle at this phase — inline notes in the plan, sending the agent back to update it, repeating until aligned. "The plan becomes shared mutable state between you and the agent." (source: research-plan-implement-review-tyler-burleigh.md)

**Human review checkpoint** (high leverage): verify the architectural approach, file modifications, testing strategy and alignment with codebase conventions. (source: research-plan-implement-review-tyler-burleigh.md)

### Phase 3: Implement

**Goal**: Execute the plan in small phases, producing verifiable git commits. For each phase: implement, then review the implementation against `PLAN.md` in a new session ("as a senior engineer"), address the feedback, repeat until clean, then commit. (source: research-plan-implement-review-tyler-burleigh.md)

Key prescriptions:
- Work one phase at a time; commit after each phase — commits are the safety net
- Use git worktrees to run agents in parallel on different branches without file conflicts (source: research-plan-implement-review-tyler-burleigh.md)

### Phase 4: Review

After all phases, a new session reviews all changes on the branch holistically, catching issues that only emerge when pieces come together. Optionally followed by a refactoring pass saving findings to `REFACTOR_PLAN.md`. A human reviews the PR. (source: research-plan-implement-review-tyler-burleigh.md)

## Fresh Context Windows Between Phases

Start a new session for each stage so the model does not carry forward misunderstandings, failed attempts or stale assumptions. (source: research-plan-implement-review-tyler-burleigh.md)

This is no longer forced by window size: 1M tokens is the default, and native-1M models in Claude Code auto-compact at about 967K tokens. Fresh context per phase remains reasonable because context rot is still documented. (source: research-plan-implement-review-tyler-burleigh.md, agentic-software-modernization-markus-harrer.md, state-of-practice-2026-10.md) Mandatory context resets were dropped from Anthropic's own harness once the model stopped showing "context anxiety" (Opus 4.5). (source: state-of-practice-2026-10.md, §3)

## The Connection to the Dumb Zone

Without phase structure, a single long session accumulates file reads, failed attempts, correction cycles and verbose logs. The [[harness-engineering]] literature calls the resulting degradation the "dumb zone" and sets it at >60% utilization of a 200K window, while Harrer uses ~40%. (source: harness-engineering.md, agentic-software-modernization-markus-harrer.md) Both percentage framings are outdated: HumanLayer now uses a fixed ~100K-token warning, which is stricter in absolute terms on a 1M window. (source: state-of-practice-2026-10.md, §3)

## Written Artifacts as Shared Truth

The artifacts produced between phases (`RESEARCH.md`, `PLAN.md`) are the shared ground truth between human and agent, not just hand-off notes. Without them, context is lost between sessions and the model re-infers intent every time. (source: research-plan-implement-review-tyler-burleigh.md)

With them, the human can review and annotate before the next phase begins, the agent has an authoritative reference throughout implementation, and progress tracking across many sessions is possible.

When an agent strays, Harrer's alternative to correcting in-chat is a reset: have the agent summarize state and findings into a compact file (`state.md` or similar), start a new chat, and feed only the summary. This keeps the agent in the "Smart Zone". Resetting after a failed attempt is still sound; the practice matters most for small-window models. (source: agentic-software-modernization-markus-harrer.md)

## Multi-Model Scaling

RPI enables deliberate model assignment by phase complexity: (source: research-plan-implement-review-tyler-burleigh.md)

| Phase | Task character | Model recommendation |
|-------|---------------|---------------------|
| Research | Synthesis, judgment | Strongest available model |
| Plan | Architecture decisions | Strongest available model |
| Implement | Largely mechanical (guided by detailed plan) | Faster, cheaper model |
| Review | Synthesis, judgment | Different model from implementer |

Review with a different model: models trained on different data produce largely uncorrelated errors, so a different reviewer catches mistakes neither would catch reviewing their own work. (source: research-plan-implement-review-tyler-burleigh.md) The cross-model-review idea stands; example model names in the harness-engineering source do not. (source: harness-engineering.md)

## Automation and Autonomy Scaling

The level of safe autonomy depends on plan detail: (source: research-plan-implement-review-tyler-burleigh.md)

| Plan detail | Safe autonomy level |
|------------|---------------------|
| High-level goal | Human-in-the-loop for every step |
| Phased plan with architecture decisions made | Autonomous per phase, review between phases |
| Detailed plan with file paths and function signatures | Autonomous implementation, human reviews PR |
| Exact specifications with test cases | Fully autonomous with automated verification |

Caveat on the last row: HumanLayer's 2026 experience is that test-gated autonomy still erodes maintainability, and Anthropic's long-running harness keeps a separate evaluator agent for the same reason. (source: research-plan-implement-review-tyler-burleigh.md)

## 1M Context Window Strategies Within Phases

Burleigh recommends using 1M-context variants strategically for deep research sessions, complex multi-file refactors and long debugging sessions. The "variant" framing is outdated: 1M is now the default window in Claude Code with no `[1m]` suffix (only Opus 4.6 and Sonnet 4.6 still need the variant). (source: research-plan-implement-review-tyler-burleigh.md)

The caution stands: a bigger window makes the haystack bigger, not the model better at finding the relevant item; isolation through [[subagents]] is often more effective. (source: research-plan-implement-review-tyler-burleigh.md)

## RPI in Agentic Software Modernization

Research-first workflows matter for legacy modernization (COBOL-to-Java, etc.): a legacy codebase of millions of lines does not fit even a 1M-token window. (source: agentic-software-modernization-markus-harrer.md)

**Research phase**: analyze only the relevant subset; use software analytics at scale before engaging the agent; enrich the codebase summary with metadata (outdated parts, no-go areas).

**Plan phase**: create deterministic change recipes when possible (rule-based search-and-replace rather than generative coding); scope down activities to minimize non-determinism; compress intent so the implementation agent receives precise instructions.

If the plan is non-existent, wrong or vague, 1,000 lines of generated migration code are worthless and tedious to review. (source: agentic-software-modernization-markus-harrer.md)

Additional practices: critic agents (engineer delivers, critic evaluates, engineer improves); traceability links from new code back to original legacy line numbers; codebase hygiene first. HumanLayer's SlopCodeBench findings reinforce the hygiene-first stance. (source: agentic-software-modernization-markus-harrer.md)

## Living Spec vs. Waterfall

RPI is not waterfall. Backflow is expected: review the research, annotate it, loop with the agent until the spec is right; implementation can find gaps in the plan and push back; update the plan and continue. The spec is a living document, not a frozen contract. What separates it from rigid [[spec-driven-development]] is this tolerance for iteration. (source: building-agent-harness-martin-richards.md)

Richards' own path went from a heavyweight spec flow to a living `spec.md` with delta tracking (`ADDED`, `MODIFIED`, `REMOVED`) that he still called "too ceremonial". (source: building-agent-harness-martin-richards.md)

## Principles Summary

- AI agents are fallible and cut corners — build in review cycles
- Fresh context windows prevent compounding confusion
- Written artifacts are the source of truth, not session memory
- Separate research, planning and implementation to prevent premature coding
- Small phases reduce blast radius
- Your time is expensive, tokens are cheap — optimize for output quality
- Let AI review before you do
- Git commits after each phase are your safety net

(source: research-plan-implement-review-tyler-burleigh.md)

## Related pages

- [[harness-engineering]]
- [[context-engineering]]
- [[subagents]]
- [[claude-code-subagents]]
- [[spec-driven-development]]
- [[agent-workflows]]
- [[agent-best-practices]]
- [[progressive-disclosure]]
- [[long-context-lost-in-middle]]
- [[human-agent-collaboration]]
- [[state-of-practice]]
