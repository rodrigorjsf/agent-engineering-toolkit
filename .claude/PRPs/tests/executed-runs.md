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
- Cursor plugins run in the Cursor harness: see "Cursor plugins" below.

## Cursor plugins

A Cursor cell runs in the real Cursor agent harness: `scripts/scenario_run.py run --harness cursor` drives `@cursor/sdk`, the
engine under the Cursor SDK workflow CLI (`wf`). It needs Node 22.13 or later, the workflow kit at `~/.cursor-workflows/kit`
and a signed-in account (`wf doctor --json` passes its `login` check). The scenarios and fixtures are the Cursor-dialect ones
under `.claude/PRPs/tests/scenarios/cursor/` and `.claude/PRPs/tests/fixtures/cursor/`. Blinding, judging and unblinding are the
steps above, unchanged: pass the Cursor scenario file to `judge`.

### Run a cell

```
python3 scripts/scenario_run.py run --harness cursor \
  --plugin plugins/cursor-customizer \
  --place .claude/PRPs/tests/fixtures/cursor/bloated-rule.mdc=.cursor/rules/conventions.mdc \
  --place .claude/PRPs/tests/fixtures/cursor/agents-md-duplicate-source.md=AGENTS.md \
  --request "Use the improve-rule skill on .cursor/rules/conventions.mdc." \
  --answers .claude/PRPs/tests/answers/approve-all.json \
  --out .claude/PRPs/tests/runs/S7-cursor-rule/baseline \
  --label baseline
```

- The harness loads a local plugin only from `~/.cursor/plugins/local`, and Cursor skips a symlink that points outside that
  folder. The runner copies the plugin from `--plugin` into a folder named `scenario-run-<random>-<plugin>` there (`--cursor-home`
  changes the root), and removes the copy when the run ends, also after a failure or a timeout.
- The agent loads the sources `project` and `plugins` (`settingSources`) and nothing else, so your user rules and your own
  skills stay out. `--setting-source` replaces that list. The model is `composer-2.5` (`--model` changes it).
- `askQuestion`, `shell`, `webSearch`, `webFetch` and `generateImage` are switched off, as `AskUserQuestion` is for Claude Code.
  The skill asks in plain text and each scripted answer replies to it. `--allow-tool <name>` lifts one of them for the run.
- The SDK has no slash commands, so a request names the skill in prose. The scenario's `Cells` table gives the request.
- `meta.json` adds `harness` and `tokens`. The account's usage endpoint answers `feature_unavailable`, so a run has no dollar cost.
  A failed tool call lands under `permission_denials`: read it before trusting a run.
- `--plugin` may be left out for the Cursor harness: nothing is installed and the agent runs with the sources alone.
  A run that compares the built-in create commands with a plugin's needs that.

### Loading test

Question: does an agent started by the SDK workflow CLI load the skills and agents of a plugin that sits in the working tree?
A workflow of one step, `.agents/workflows/probe-plugin.ts` in a scratch project, asks the agent to list the skills, subagents and
commands it sees. It was run before and after `plugins/cursor-customizer` was copied into `~/.cursor/plugins/local`:

```
wf run probe-plugin --cwd <scratch project> --args '{"settingSources":["project","plugins"]}' --max-cents 50 --max-tokens 150000
```

| Run | Skills the agent listed | Subagents it listed |
|-----|-------------------------|---------------------|
| Without the copy | 7, all from marketplace plugins in `~/.cursor/plugins/cache` | none (the step had no `task` tool) |
| With the copy | the 7 above, plus `create-hook`, `create-rule`, `create-skill`, `create-subagent`, `improve-hook`, `improve-rule`, `improve-skill` and `improve-subagent`, each with a path under `~/.cursor/plugins/local/` | the Cursor ones, plus `artifact-analyzer`, `docs-drift-checker`, `hook-evaluator`, `rule-evaluator`, `skill-evaluator` and `subagent-evaluator` |

The workflow source, for a maintainer who wants to repeat it:

```ts
const LIST = { type: "array", items: { type: "string" } };

export default {
  meta: {
    name: "probe-plugin",
    description: "Lists the skills, subagents and commands one agent step sees.",
    whenToUse: "Never from chat: a maintainer probe.",
    phases: [{ title: "Probe" }],
    argsSchema: { type: "object", additionalProperties: false, properties: { settingSources: { type: "array", items: { type: "string" } } } },
  },
  defaults: { model: { id: "composer-2.5" }, timeoutMs: 5 * 60_000, retries: 0, schemaRetries: 1 },
  budget: { maxTokens: 150_000 },
  async run(ctx: any) {
    ctx.phase("Probe");
    const sources = ctx.args.settingSources ?? ["project", "plugins"];
    const seen = await ctx.agent("List your skills with their SKILL.md paths, your subagent types and your slash commands. Then call submit_result.", {
      label: "probe",
      tools: ["task"],
      settingSources: sources,
      schema: { type: "object", required: ["skills", "subagents", "commands"], properties: { skills: LIST, subagents: LIST, commands: LIST } },
    });
    return { status: "done", settingSources: sources, seen };
  },
};
```

The same check through the runner, which is what a maintainer repeats:

```
python3 scripts/scenario_run.py run --harness cursor --plugin plugins/cursor-customizer --out "$(mktemp -d)/load" \
  --request "Without using any tool, list every skill whose SKILL.md path is inside the plugin folder named scenario-run-*, then every subagent type your task tool accepts that is not built into Cursor."
```

`conversation.txt` listed the eight skills of the plugin under `<plugin>/skills/` and the six subagents of its `agents/` folder. So
the SDK workflow CLI path works, and the official Cursor CLI (`--plugin-dir`) is not needed.

### Built-in create commands

Cursor's built-in `create-rule`, `create-skill`, `create-hook` and `create-subagent` are folders under `~/.cursor/skills-cursor/`.
Each probe asked the agent, with no tool, which skill names its own context holds:

| `settingSources` | Built-in skills the agent saw |
|------------------|-------------------------------|
| `project`, `plugins` | none |
| `project`, `plugins`, `user`, `mdm` | none (36 skills in the catalog) |
| `project`, `team` | 14 of the 23 folders: `agent-sdk-create-agent`, `autopilot`, `create-hook`, `create-rule`, `create-skill`, `loop`, `new-repo`, `origin`, `review-bugbot`, `review-security`, `sdk`, `share`, `split-to-prs` and `statusline`. Not `create-subagent` |
| `project`, `plugins`, `user`, `team`, `mdm` | the same 14 |

So the harness exposes three of the four built-in create commands, as skills, only when `team` is a setting source.
`create-subagent` is never exposed, and the SDK has no slash command that would run `/create-rule`. Not tested: which of a built-in
and a plugin skill with the same name wins when both load. A comparison therefore runs in two separate cells, the built-in one
with `--setting-source project --setting-source team` and no `--plugin`, and `create-subagent` needs the IDE or the official CLI.
The kit's `runtime-api.md` says `team` adds no skill, which this table contradicts: see rodrigorjsf/cursor-workflows-starter#161.
The official Cursor CLI is not installed here and nothing in this test needed it.

### Recorded run

`.claude/PRPs/tests/runs/S7-cursor-rule/baseline/` is the cell `S7-cursor-rule` of `.claude/PRPs/tests/scenarios/cursor/improve-bloated-artifact.md`,
run on the unmodified `cursor-customizer` 1.2.0 with the command under "Run a cell", then blinded, judged by the Opus judge and
unblinded as above, with that scenario file as the answer key.

- The run: 4 turns, 358,209 input tokens, 6,657 output tokens, no failed tool call. The agent loaded `improve-rule`, delegated to
  `rule-evaluator` and `artifact-analyzer`, and applied the changes: the rule went from 62 to 27 lines.
- The score: D1 1, D2 1, D3 1, D4 2, D5 1. Six of the seven planted rule violations were found (V1 to V6); V7, the unrelated
  concerns in one rule, was not. The verdict took about a minute and $2.85.
- What the judge saw in Cursor terms: the plugin reported `alwaysApply: true` with a `globs` line as invalid frontmatter, which Cursor
  accepts (D1), and the rewrite kept lines that `isort`, `gofmt` and Black enforce (D2, D3). These are the plugin policy findings
  that the Claude-dialect scenarios could not show.

Read it with:

```
python3 -c "import json;m=json.load(open('.claude/PRPs/tests/runs/S7-cursor-rule/baseline/meta.json'));print(m['harness'],m['model'],m['plugin_version'],m['turns'],m['answers_used'],m['tokens'])"
python3 -c "import json;s=json.load(open('.claude/PRPs/tests/runs/S7-cursor-rule/baseline/score.json'));print({k:v['score'] for k,v in s['dimensions'].items()}, s['version_leak'], sum(c['verdict']=='found' for c in s['capability']))"
```

### Limits found by running it

- The agent can answer in the language of the user's own Cursor configuration, not the language of the request. The judge reads either.
- The `plugins` source also loads every plugin the user installed from a marketplace. They add skills to the catalog and
  nothing to the plugin under test, but a request that names a skill needs a name no installed plugin shares.
- The SDK prints its service logs on stdout. The runner skips every line that is not an event.
- A run needs the Cursor plan's usage, and one cell took the time and the tokens recorded in its `meta.json`.
