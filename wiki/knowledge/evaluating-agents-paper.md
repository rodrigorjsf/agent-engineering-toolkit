# Evaluating AGENTS.md Paper

**Summary**: ETH Zurich / LogicStar.ai study (arXiv:2602.11988, current version v3, posted 2026-09-29) finding that context files do not significantly change task success but always raise cost by 20%+; a separate efficiency study (arXiv:2601.20404) shows a short root AGENTS.md can make an agent faster. Together they are the evidence base for minimal, non-inferable agent configuration.
**Sources**: Evaluating-AGENTS-paper.md, analysis-evaluating-agents-paper.md, state-of-practice-2026-10.md, state-of-practice-2026-11.md
**Last updated**: 2026-11-29

---

## Version note (read first)

The library holds **v3** of the paper (posted 2026-09-29), which replaced a transcription of v1 (12 Feb 2026) (source: Evaluating-AGENTS-paper.md). v3 changed the headline: the benchmark is renamed CTXbench (was AGENTbench), the abstract no longer says context files "tend to reduce task success rates" but that they do "not generally improve" it, and the paper now reports significance tests (source: Evaluating-AGENTS-paper.md). Earlier wording that LLM-generated files "reduce success by ~3%" or that developer files give "+4%" is **v1** and is superseded; neither v3 difference is statistically significant (source: analysis-evaluating-agents-paper.md). See [[state-of-practice]] for what is current across the library.

## Key Finding

**Context files do not generally improve success, and they always cost more.** Neither LLM-generated nor developer-provided files change the success rate by a statistically significant amount; every kind of file adds steps and cost, significantly (source: analysis-evaluating-agents-paper.md). The one significant success result is that developer-written files beat LLM-generated ones (p = 3.8%) (source: state-of-practice-2026-10.md). The authors' conclusion: context files "should only contain specific additional instructions beyond what is already available in the codebase" (source: state-of-practice-2026-10.md).

## Results

Average change versus no context file (source: analysis-evaluating-agents-paper.md, Table 3):

| Comparison                       | Average change | p-value | Significant? |
| -------------------------------- | -------------- | ------- | ------------ |
| SWE-bench: None vs LLM-generated | −0.5%          | 0.87    | No           |
| CTXbench: None vs LLM-generated  | −2%            | 0.37    | No           |
| CTXbench: None vs Developer      | +2.4%          | 0.21    | No           |
| CTXbench: LLM vs Developer       | Developer better | 0.038 | **Yes**      |

Cost and steps (source: analysis-evaluating-agents-paper.md):

| File type         | Extra steps (average)                  | Cost                   |
| ----------------- | -------------------------------------- | ---------------------- |
| LLM-generated     | +2.45 (SWE-bench), +3.92 (CTXbench)    | **+20%** and **+23%**  |
| Developer-written | +3.34                                  | up to **+19%**         |

All six step and cost comparisons are significant (source: analysis-evaluating-agents-paper.md). LLM-generated files lowered success in 5 of 8 model-and-benchmark settings, but the average drop is within noise; developer files helped every agent **except Claude Code** (source: analysis-evaluating-agents-paper.md).

### Per-Model Behavior

Success rates in percent, from Table 5 (source: analysis-evaluating-agents-paper.md):

| Benchmark      | Setting | Sonnet-4.5 | GPT-5.2  | GPT-5.1 mini | Qwen3-30B |
| -------------- | ------- | ---------- | -------- | ------------ | --------- |
| SWE-bench Lite | None    | **59.9**   | **56.6** | **47.7**     | 31.1      |
|                | LLM     | 58.7       | 54.4     | 47.6         | **32.4**  |
| CTXbench       | None    | **73.2**   | 65.2     | 54.3         | 45.7      |
|                | LLM     | 65.2       | **68.1** | 50.7         | 47.1      |
|                | Dev     | 70.3       | **68.1** | **55.8**     | **53.6**  |

For Claude Code both file types scored below no file on CTXbench (73.2 / 70.3 / 65.2), but that is one model, one sample per task and standard errors near 4 points: a pattern, not a proven effect (source: analysis-evaluating-agents-paper.md).

GPT-5.1 mini kept issuing commands to find and re-read context files already in its context; only 36% of its generated files contained an overview versus 95–100% for the other models (source: analysis-evaluating-agents-paper.md).

### Tool Mention Effects

Agents follow what the file names (source: analysis-evaluating-agents-paper.md):

| Tool                | Usage when mentioned  | Usage when not mentioned |
| ------------------- | --------------------- | ------------------------ |
| `uv`                | **1.6× per task**     | <0.01 per task           |
| Repo-specific tools | **2.5× per task**     | <0.05 per task           |

Reasoning tokens also rose with a file present: +22% (GPT-5.2) and +10% (GPT-5.1 mini) on SWE-bench with LLM-generated files, +14% and +10% on CTXbench; developer files +20% and +2% (source: analysis-evaluating-agents-paper.md). The authors conclude the missing gain "is not due to a lack of instruction-following capabilities"; their hypothesis is that extra instructions "make the task harder" (source: analysis-evaluating-agents-paper.md).

## Why Context Files Fail

1. **They are not repository overviews.** With a context file, steps before the agent first touches a file the real fix modified did not meaningfully fall for any agent (source: analysis-evaluating-agents-paper.md). 8 of 12 developer files had an overview anyway.
2. **Generated files restate the documentation.** With all other documentation deleted, LLM-generated files **improved** success by 2.7% on average and outperformed developer files; with documentation present they add only cost (source: analysis-evaluating-agents-paper.md, Appendix B).
3. **Obedience costs.** More tests run, more files searched and read, more code-quality checks (source: analysis-evaluating-agents-paper.md). Removing the testing section cut cost significantly on both benchmarks without an accuracy change (source: analysis-evaluating-agents-paper.md).
4. **Nothing rescues generated files.** A stronger generator model gave +2% on SWE-bench and −3% on CTXbench; no generation prompt was consistently best; length had "no clear dependency" with outcome (source: analysis-evaluating-agents-paper.md).

## Methodology

- **Benchmarks**: SWE-bench Lite (300 tasks, 11 popular Python repos, none with a developer context file) and **CTXbench** (138 tasks from 12 less-known Python repos that all have one) (source: analysis-evaluating-agents-paper.md)
- **Agents and models**: Claude Code with Sonnet-4.5; Codex with GPT-5.2 and GPT-5.1 mini; Qwen Code with Qwen3-30b-coder (source: analysis-evaluating-agents-paper.md)
- **Settings**: None, LLM-generated (each agent's own init command), Developer-provided (CTXbench only) (source: analysis-evaluating-agents-paper.md)
- **CTXbench construction**: repos with a root context file, Python, a test suite and 400+ pull requests; per PR an LLM agent set up the environment, rewrote the task description and generated the tests; the authors reviewed every instance and hand-edited tests of 25 of 138 (source: analysis-evaluating-agents-paper.md)

## Limits of the Evidence

- Python only, one sample per task, 138 tasks: "no significant effect" is not "proven zero effect" (source: analysis-evaluating-agents-paper.md).
- Only task resolution measured, not quality, security or maintainability (source: analysis-evaluating-agents-paper.md).
- The models are a generation old and the paper has not been rerun on the current model family (source: state-of-practice-2026-10.md).
- Only one monolithic always-loaded file was tested; path-scoped rules, skills and hooks were not, so conclusions about them are inference (source: analysis-evaluating-agents-paper.md).

## Companion Study: Efficiency (arXiv 2601.20404)

The ETH study measures **success and cost**. Lulla et al. (JAWs 2026, arXiv 2601.20404) measure **efficiency**: running gpt-5.2-codex on 124 merged PRs, a root AGENTS.md cut median wall-clock time by **28.64%** and mean output tokens by **20.08%**. It did not measure correctness and its PRs were small (≤100 LoC) (source: state-of-practice-2026-11.md). The library's rule is to cite the two together, never one without the other. Read together: a short, developer-written file of non-inferable rules can make an agent faster without making it more correct; a long or generated file only makes it more expensive (source: state-of-practice-2026-11.md). The two studies do not contradict each other; they measure different outcomes.

## Practical Implications

These findings are the evidence base for [[progressive-disclosure]]:

1. **Omit LLM-generated context files for documented repos**: the authors "suggest omitting LLM-generated context files for the time being" (source: analysis-evaluating-agents-paper.md). This is why running `/init` and committing the output unreviewed is on the library's obsolete list (source: state-of-practice-2026-11.md).
2. **Write only what the repository does not already say**: non-standard tools, conventions, constraints (source: analysis-evaluating-agents-paper.md).
3. **Leave out the codebase overview**: it did not help agents find the relevant files (source: analysis-evaluating-agents-paper.md).
4. **Name non-standard tools explicitly**: this is where a file demonstrably changes behavior (source: analysis-evaluating-agents-paper.md).
5. **Measure before and after, and re-test on model change** (source: analysis-evaluating-agents-paper.md).
6. **Do not cite a word or line limit from this paper**: it found no relation between length and outcome (source: analysis-evaluating-agents-paper.md). The under-200-lines figure comes from Anthropic's docs, which cite no benchmark for it (source: state-of-practice-2026-11.md).

## Connection to This Project

The toolkit's size targets (root CLAUDE.md 15–40 lines, scope files 10–30, nothing over 200) are project conventions, consistent with the paper's direction but not derived from it (needs verification as a quantitative claim). The test "Would removing this cause the agent to make mistakes?" maps onto the paper's "non-inferable instructions only" conclusion.

## Related pages

- [[progressive-disclosure]]
- [[context-engineering]]
- [[context-rot]]
- [[agent-configuration-files]]
- [[state-of-practice]]
