# Context Rot

**Summary**: The empirically validated phenomenon where LLM performance degrades as tokens accumulate in the context window, caused by attention scaling, training distribution mismatch, and position interpolation effects.
**Sources**: research-context-rot-and-management.md, research-context-engineering-comprehensive.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

Context rot is not theoretical — it is measured across all 18 tested LLMs (Chroma Research, 2025). Even trivial tasks (word replication, basic retrieval) degrade as context grows. Anthropic's docs now state it directly: "As token count grows, accuracy and recall degrade, a phenomenon known as *context rot*", even with 1M-token windows as the default on all current models (source: research-context-engineering-comprehensive.md).

On LongMemEval, a focused prompt of about 300 tokens beat the full prompt of about 113K tokens on every model tested (Chroma; confidence High). Caveat: Chroma is a retrieval vendor, and the gap tested is far larger than typical context-file bloat (source: state-of-practice-2026-11.md). A rerun of the Chroma study on 2026 models could not be verified (source: research-context-rot-and-management.md).

## Three Architectural Causes

1. **n² scaling of self-attention** — Every new token attends to every previous token; compute grows quadratically
2. **Training distribution mismatch** — Models trained primarily on shorter sequences; long contexts are out-of-distribution
3. **Position interpolation degradation** — Extended context techniques (RoPE scaling, ALiBi) introduce approximation errors at extreme positions

## Key Measurements

| Metric                       | Value              | Source                    |
| ---------------------------- | ------------------ | ------------------------- |
| Accuracy at 3K filler tokens | 0.92 → 0.68        | Levy et al., ACL 2024     |
| Middle-position recall loss  | 10–20%             | Liu et al., TACL 2023     |
| All 18 models degrade        | Consistent pattern | Chroma Research, 2025     |
| Critical threshold           | ~3,000 tokens      | Four failure modes emerge |

Table figures: source: research-context-rot-and-management.md.

## Four Failure Modes at Threshold

When context exceeds ~3,000 tokens of accumulated noise (source: research-context-rot-and-management.md):

1. **Refusal** — Model declines to answer, citing insufficient information
2. **Label bias** — Model defaults to most common training label
3. **CoT breakdown** — Chain-of-thought reasoning produces fluent but illogical steps
4. **Coverage loss** — Model addresses only a subset of provided information

## Instruction Density (IFScale)

At 500 simultaneous instructions the best models reach about 68%. Reasoning models hold to about 150 instructions and then decay; small models decay from low densities (confidence Medium, 2–1 vote on the headline). It is a synthetic keyword task with mid-2025 models, and the strongest argument for a lean context for small-model subagents (source: state-of-practice-2026-11.md).

## Position Effect Is Not a Fixed U

Lost-in-the-middle depends on how full the window is: strongest up to ~50% fill, becoming recency bias near the limit; the original studies used 8K–16K models (source: state-of-practice-2026-10.md). See [[long-context-lost-in-middle]].

## Context Poisoning

- **Failed approach accumulation**: After 2 failed corrections, better to `/clear` and restart than continue
- **Contradictory instructions**: Model picks one rule arbitrarily — no predictable resolution
- **Stale documentation**: Worse than no documentation; changing file paths invalidate documented locations
- **Counter-intuitive finding**: Shuffled haystacks *improve* performance vs. coherent text (disrupted narrative forces token-level attention)

## Management Strategies

| Strategy                   | Mechanism                       | When to Use                            |
| -------------------------- | ------------------------------- | -------------------------------------- |
| Compaction (summarization) | Ask Claude to summarize context; server-side compaction (beta, Claude 4.6+) is now Anthropic's "primary strategy", alongside context editing and the memory tool | Multi-turn sessions; native-1M models auto-compact at about 967K tokens |
| External memory            | JSON state files, git history   | Long-running agents, cross-session     |
| [[subagents]]              | Isolated context windows        | Complex research, parallel exploration |
| [[progressive-disclosure]] | Load-on-demand via skills/rules | Configuration, instructions            |
| Clear and restart          | `/clear` command                | After 2+ failed corrections            |

## Compression Research

- LLMLingua: up to **20× compression** with minimal loss (source: research-context-rot-and-management.md)
- LongLLMLingua: **+21.4% performance** with ~4× fewer tokens on NaturalQuestions; **94% cost reduction** on LooGLE (source: research-context-rot-and-management.md)
- Contextual Retrieval: **35%** failure reduction with contextual embeddings; **67%** with reranking (source: research-context-rot-and-management.md)

## Current vs obsolete

The "dumb zone starts at 40% of the window" rule is superseded: HumanLayer now warns at a fixed ~100K tokens, stricter in absolute terms on a 1M window. Context-awareness budget tags are injected only on Sonnet 5, Sonnet 4.6, Sonnet 4.5 and Haiku 4.5, not on Opus 4.7+, Sonnet 5.5, Haiku 5.5 or Fable (source: state-of-practice-2026-10.md, research-context-rot-and-management.md). See [[state-of-practice]].

## Related pages

- [[context-engineering]]
- [[progressive-disclosure]]
- [[prompt-engineering]]
- [[long-context-lost-in-middle]]
- [[state-of-practice]]
