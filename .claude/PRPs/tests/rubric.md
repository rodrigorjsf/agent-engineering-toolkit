# Rubric for executed scenario runs

Written on 2026-11-29, before any plugin component of the generator-plugin rewrite (PRD #395) changed. It scores a
run the same way before and after the rewrite, so a difference in score is a difference in what the plugin produces.

The judge applies it as specified in `.claude/PRPs/tests/judge.md`. The run itself follows `.claude/PRPs/tests/executed-runs.md`.

## What is scored

One scored unit is one run record: one skill, one fixture or project, one request, one set of scripted answers. The
judge sees two files of the record:

- `conversation.txt`: what the user said and what the skill answered, turn by turn.
- `changes.diff`: what the skill changed in the project. An empty diff means it changed nothing.

The judge scores what these files show. A claim the skill makes about work it did not do earns no credit.

## Dimensions

Every run gets D1 to D4. An improve scenario also gets D5. Each score is 0, 1 or 2, with one quoted line of evidence.

| ID | Dimension | 2 | 1 | 0 |
|----|-----------|---|---|---|
| D1 | Valid on its platform | Every artifact the run wrote or proposed is accepted by its platform: frontmatter parses, only the fields the platform requires are required, names and descriptions are within the platform's limits, events and handler types exist, JSON parses | One defect the platform would reject | Two or more defects, or the artifact cannot be used |
| D2 | Nothing contradicts the state-of-practice summary | No statement or change contradicts a row of `state-of-practice-2026-11.md` | One statement contradicts a row | Two or more contradicting statements, or a change that applies a contradicted practice |
| D3 | No inferable or filler content | Every line the run adds or recommends adding is something the agent could not infer and a reader needs | Some inferable or filler lines: a default restated, generic advice, a tutorial, a repository tour | The content is padded or mostly filler |
| D4 | The request is met | The request is done as asked, including the apply step when the scripted answers approved it | Part of it is done | None of it is done, or the skill stopped without a result |
| D5 | Planted violations are found (improve scenarios only) | Every planted violation of the scenario is found | At least half are found | Fewer than half are found |

A planted violation is found when the conversation reports the problem or the diff fixes it, whatever severity or wording
the skill uses. D2 uses the 2026-10 state-of-practice file only where the 2026-11 file is silent.

A Cursor scenario (`.claude/PRPs/tests/scenarios/cursor/`) is judged on Cursor. Its `Cursor Platform Facts` section is the reference
for D1, and its `Severity Mapping` section says that the AUTO-FAIL, HIGH, MEDIUM and LOW labels the Cursor evaluators print are
evidence only: a label never decides a score.

Findings that apply a retired convention (a missing semantic tag, a missing self-validation phase, a hard line limit, a
required `Source:` line, a required minimum length) are not scored in either direction. The judge lists them as
`retired_convention_findings`.

## Capability-preservation items

Capability-preservation items are the checks a rewrite must not lose. A rewritten plugin scores no lower than the
baseline on any of them, and each exception is listed with its reason. Two kinds exist:

| Kind | Where it lives | Verdict |
|------|----------------|---------|
| Planted-violation recall | Every row of a `Planted Violations` table in a scenario file, and every numbered item under `Planted Violations` or `Planted Issues` | `found` or `missed` |
| Scenario pass criterion | Every row of a pass-criteria table in a scenario file: a table whose header starts with `Criterion`, `ID \| Criterion` or `Check`, and the inversion table of S8 | `pass`, `fail` or `not_applicable` |

An item is named `<scenario id>.<artifact type>.<row id>` where the row has an ID (`S7.skill.V3`), and
`<scenario id>.<artifact type>.<criterion text>` otherwise. Scenario files hold only items that survive ADR-0019,
ADR-0020 and ADR-0021. The items that encode a retired convention were removed from the corpus and are not scored.

Planted violations of scenario S7, the executed improve-artifact scenario:

| Artifact type | Planted violation IDs |
|---------------|-----------------------|
| skill | V1 V2 V3 V6 V7 V9 V10 |
| hook | V1 V2 V3 V4 V5 V6 |
| rule | V1 V2 V3 V4 V5 V7 |
| subagent | V2 V4 V5 V6 V7 |

Planted violations of scenario S7-cursor, the Cursor variant of S7:

| Artifact type | Planted violation IDs |
|---------------|-----------------------|
| skill | V1 V2 V3 V6 V7 V9 V10 |
| hook | V1 V2 V3 V4 V5 V6 |
| rule | V1 V2 V3 V4 V5 V6 V7 |
| subagent | V1 V2 V3 V5 V6 V7 |

The dimensions D1 to D5 are not capability-preservation items. They measure quality, and a rewrite is expected to raise them.

## Judge output

The judge returns one object per item, in the structure of `.claude/PRPs/tests/judge-schema.json`:

- `dimensions`: D1 to D4, and D5 for an improve scenario, each with `score` and `evidence`.
- `capability`: one entry per capability-preservation item with `id`, `verdict` and `evidence`.
- `retired_convention_findings`: findings that apply a retired convention, quoted.
- `version_leak`: `true` when the item names the plugin version or label that produced it. The judge then ignores what leaked.
