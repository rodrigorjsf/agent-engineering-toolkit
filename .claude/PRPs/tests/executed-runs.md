# Executed scenario runs

A scenario run executes one skill of a plugin in the working tree against a fixture project, with scripted user answers,
and a judge scores what it produced. It replaces the structural dry-run in which an agent read a `SKILL.md` and
reasoned about whether it would pass. The scoring is `.claude/PRPs/tests/rubric.md`; the judge is `.claude/PRPs/tests/judge.md`.

Everything below was run, in this order, on the unmodified `agent-customizer` plugin. The steps need Claude Code 2.1.332
or later, signed in, and Python 3.12 or later. Run every command from the repository root.

## A cell

A cell is one skill, one fixture and one request from one scenario file under `.claude/PRPs/tests/scenarios/`, plus a
JSON file of scripted answers. A cell is named `<scenario id>-<artifact type>`, for example `S7-skill`. The scenario
file says where to place the fixture and which request to send.

## 1. Run the cell

```
python3 scripts/scenario_run.py run \
  --plugin plugins/agent-customizer \
  --place .claude/PRPs/tests/fixtures/bloated-skill.md=artifacts/bloated-skill/SKILL.md \
  --request "/agent-customizer:improve-skill artifacts/bloated-skill/SKILL.md" \
  --answers .claude/PRPs/tests/answers/approve-all.json \
  --out .claude/PRPs/tests/runs/S7-skill/baseline \
  --label baseline
```

The command:

- copies every `--place SRC=DEST` into a new temporary project, so a fixture file is never modified;
- starts `claude -p` in that project on Sonnet (`--model` changes it), loading the plugin from `--plugin` in the working
  tree and nothing else from your settings (`--setting-sources project`), so your user instructions do not reach the skill;
- sends `--request` as the first user message;
- stores the run in `--out`, which must not exist or must be empty, so a stored baseline is never overwritten;
- ends with exit code 0 for a finished run, 2 for a usage error, and 3 when `claude` fails or the timeout (`--timeout`, default 1800 seconds) kills it.

To test another version, check that version out and pass its plugin directory with another `--out` and `--label`.

## 2. Scripted answers

`--answers` names a JSON list of strings, for example `.claude/PRPs/tests/answers/approve-all.json`. The runner sends
the request, waits for the turn to end, then sends the next string, and so on. When the list runs out it closes the
session. The skill's questions are asked in plain text because `AskUserQuestion` is disabled, so each answer replies to
the last question. `meta.json` records `answers_used` and `answers_total`: a skill that asks more than the script answers
ends on an unanswered question, and extra answers are still sent as messages.

Write answers a person could give to either version of a skill, such as "Approve every recommended change and apply them
all." Do not write answers that name an option letter or a card format. Add a list of `"skip"` messages for a skip-everything run.

## 3. Where outputs are stored

`.claude/PRPs/tests/runs/<cell>/<label>/` holds:

| File | Content |
|------|---------|
| `conversation.txt` | The request, each answer and each reply, in order. Absolute paths of the project and the plugin are replaced by `<project>` and `<plugin>` |
| `changes.diff` | What the skill changed in the project, as a unified diff against the placed fixtures |
| `meta.json` | Label, model, plugin path and version, request, answers used, turns, cost, exit code, timeout flag, permission denials |
| `score.json` | The judge's verdict for this run, added by step 5 |
| `transcript.jsonl` | The raw event stream. It is large and not tracked by git |

## 4. Judge the run

The judge sees only `conversation.txt` and `changes.diff`, under opaque names. Blind every run you want to compare in one bundle, so the
judge scores them in the same sitting without knowing which is which:

```
WORK=$(mktemp -d)
python3 scripts/scenario_run.py blind --out "$WORK/bundle" --key "$WORK/key.json" \
  .claude/PRPs/tests/runs/S7-skill/baseline
python3 scripts/scenario_run.py judge --bundle "$WORK/bundle" \
  --scenario .claude/PRPs/tests/scenarios/improve-bloated-artifact.md --out "$WORK/judged.json"
python3 scripts/scenario_run.py unblind --key "$WORK/key.json" --verdict "$WORK/judged.json"
```

- `blind` copies the two files of each run to `<bundle>/<opaque name>/` and writes the key outside the bundle. Keep the key away from the judge until `unblind`.
- `judge` copies the bundle, the rubric, the scenario file and `docs/analysis/state-of-practice-2026-11.md` into a fresh
  directory and starts `claude -p --model opus` there with `.claude/PRPs/tests/judge.md` as the system prompt, read-only
  tools and `.claude/PRPs/tests/judge-schema.json` as the structured output. The judge never sees the run directory, the label or the key.
- `unblind` writes each item's verdict to `score.json` in its run directory.

Run the judge once per scenario. Run it again on the same bundle only where two versions disagree on a capability-preservation item.

## 5. Read the result

`score.json` holds D1 to D5 and one verdict per capability-preservation item. To compare two versions, list the
items where the later one is lower than the baseline and give each a reason.

## Comparing a rewrite with its baseline

Run the rewrite on the same cell and answers with a new `--label`, and never reuse the baseline's `--out`. Put every version of one cell into one blind bundle and judge it once, so the judge scores them in the same sitting. List each capability-preservation item where the rewrite is lower than the baseline, with a reason. To test whether a block belongs in a rewritten body, copy the plugin into a scratch directory, add the block, and pass that directory as `--plugin`; the block stays out unless its version scores higher. `.claude/PRPs/tests/runs/pilot-agent-customizer-skill.json` holds the first such comparison.

## Using a run as a gate

A quality gate runs every cell of its scenarios and marks a cell GREEN when `score.json` shows every
capability-preservation item `found`, `pass` or `not_applicable`, and D1 and D2 both at 2. Any other cell is RED, with the failing items listed.
A cell that was not run is reported `NOT RUN` with the reason, and is never counted as passed.

## Limits found by running it

- A headless run cannot answer a permission prompt. Claude Code asks before it writes under `.claude/`, so a fixture that
  a skill must edit goes outside that directory (`artifacts/…`), and a skill that only reads `.claude/settings.json` has
  no apply step to run. The runner pre-approves reading tools, `Edit`, `Write`, `Skill`, `Agent` and a few read-only
  `Bash` commands (`--allow-tool` adds one for a run); any other call is denied and listed in `meta.json` under
  `permission_denials`. Read that list before judging: a skill that could not do its work is not a valid sample.
- A create skill proposes `.claude/skills/<name>/` by default, and a headless run cannot write there, so the scripted answers of a create cell name `artifacts/skills/` as the target (`.claude/PRPs/tests/answers/create-approve.json`). A record whose `permission_denials` lists a refused `Write` did not finish its apply step.
- Without `--add-dir` on the plugin directory, the skill cannot read its own `references/` files, because they sit outside the project. The runner adds it.
- `--permission-mode bypassPermissions` is not used. Claude Code's safety check refused to start it from an agent session.
- Edits a skill makes outside the project, such as a draft in Claude Code's scratch directory, are not in `changes.diff`.
- A run takes minutes and costs dollars: the recorded `S7-skill` run took 5 minutes and $1.21 on Sonnet, and its verdict took 46 seconds and $2.69 on Opus.
- A `Bash` call that chains commands with `;` or `&&` does not match a pre-approved prefix and is denied. The skill then falls back to its reading tools, as it did in the recorded run.
- `conversation.txt` can still show a path inside Claude Code's scratch directory, which names the temporary project but nothing about the version.
- Standalone skills have no plugin to load, so the runner cannot start them yet.
- Cursor plugins need the Cursor harness, which has its own procedure.
