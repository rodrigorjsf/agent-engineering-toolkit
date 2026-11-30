#!/usr/bin/env python3
import argparse
import difflib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path

PRE_APPROVED_TOOLS = (
    "Read", "Grep", "Glob", "Edit", "Write", "Skill", "Agent",
    "Bash(ls:*)", "Bash(wc:*)", "Bash(cat:*)", "Bash(head:*)", "Bash(tail:*)",
    "Bash(grep:*)", "Bash(diff:*)", "Bash(python3 -m json.tool:*)",
)
CURSOR_DISALLOWED_TOOLS = ("askQuestion", "shell", "webSearch", "webFetch", "generateImage")
CURSOR_SETTING_SOURCES = ("project", "plugins")
CURSOR_DRIVER = Path(__file__).with_name("cursor_agent_driver.mjs")
CURSOR_SDK = Path.home() / ".cursor-workflows/kit/node_modules/@cursor/sdk/dist/esm/index.js"
MANIFESTS = {"claude": Path(".claude-plugin/plugin.json"), "cursor": Path(".cursor-plugin/plugin.json")}
DEFAULT_MODELS = {"claude": "sonnet", "cursor": "composer-2.5"}
TESTS_DIR = Path(".claude/PRPs/tests")
DEFAULT_RUBRIC = TESTS_DIR / "rubric.md"
DEFAULT_JUDGE_SPEC = TESTS_DIR / "judge.md"
DEFAULT_SCHEMA = TESTS_DIR / "judge-schema.json"
DEFAULT_REFERENCE = Path("docs/analysis/state-of-practice-2026-11.md")
JUDGE_PROMPT = (
    "Score every item under items/ against rubric.md. scenario.md is the answer key and "
    "state-of-practice.md is the reference for platform facts. Return the verdict as the structured output."
)
RECORD_FILES = ("conversation.txt", "changes.diff", "meta.json")
BLIND_FILES = ("conversation.txt", "changes.diff")
USER_MARK = "=== user ==="
ASSISTANT_MARK = "=== assistant ==="


class UsageError(Exception):
    pass


@dataclass
class Setup:
    harness: str
    model: str
    plugin: Path
    scrubbed: list


@dataclass
class Outcome:
    turns: list
    sent: int
    cost: float
    denials: list
    exit_code: int
    timed_out: bool
    usage: dict


def _fail(message):
    print(f"scenario_run: {message}", file=sys.stderr)
    return 2


def _parse_place(spec):
    source, separator, destination = spec.rpartition("=")
    if not separator or not source or not destination or destination.startswith("/"):
        raise UsageError(f"--place needs SRC=DEST with a relative DEST, got: {spec}")
    if not Path(source).exists():
        raise UsageError(f"fixture not found: {source}")
    return Path(source), Path(destination)


def _copy_into(root, source, destination):
    target = root / destination
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, target, dirs_exist_ok=True)
    else:
        shutil.copy2(source, target)


def _snapshot(root):
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files[path.relative_to(root).as_posix()] = path.read_bytes()
    return files


def _diff(before, after):
    chunks = []
    for name in sorted(set(before) | set(after)):
        old, new = before.get(name), after.get(name)
        if old == new:
            continue
        try:
            old_lines = [] if old is None else old.decode().splitlines(keepends=True)
            new_lines = [] if new is None else new.decode().splitlines(keepends=True)
        except UnicodeDecodeError:
            chunks.append(f"Binary files a/{name} and b/{name} differ\n")
            continue
        chunks.extend(
            difflib.unified_diff(
                old_lines,
                new_lines,
                fromfile="/dev/null" if old is None else f"a/{name}",
                tofile="/dev/null" if new is None else f"b/{name}",
            )
        )
    return "".join(line if line.endswith("\n") else line + "\n" for line in chunks)


def _scrubber(replacements):
    pairs = []
    for path, token in replacements:
        for form in {str(path), os.path.realpath(path)}:
            pairs.append((form, token))
    pairs.sort(key=lambda pair: -len(pair[0]))

    def scrub(text):
        for form, token in pairs:
            text = text.replace(form, token)
        return text

    return scrub


def _send(process, text):
    message = {"type": "user", "message": {"role": "user", "content": text}}
    try:
        process.stdin.write(json.dumps(message) + "\n")
        process.stdin.flush()
    except (BrokenPipeError, OSError):
        return False
    return True


def _close_stdin(process):
    try:
        process.stdin.close()
    except (BrokenPipeError, OSError):
        pass


def _denial_summary(denial):
    detail = denial.get("tool_input") or {}
    text = detail.get("command") or detail.get("file_path") or next(iter(detail.values()), "")
    return f"{denial.get('tool_name')}: {str(text)[:160]}"


def _drive(command, project, request, answers, timeout, transcript_path):
    process = subprocess.Popen(
        command,
        cwd=project,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    timed_out = threading.Event()

    def expire():
        timed_out.set()
        process.kill()

    timer = threading.Timer(timeout, expire)
    timer.start()
    turns = []
    denials = {}
    cost = 0.0
    usage = {}
    sent = 0
    _send(process, request)
    with open(transcript_path, "w") as transcript:
        for line in process.stdout:
            transcript.write(line)
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") != "result":
                continue
            turns.append(event.get("result") or "")
            cost = event.get("total_cost_usd", cost)
            usage = event.get("usage") or usage
            for denial in event.get("permission_denials") or []:
                denials.setdefault(denial.get("tool_use_id"), _denial_summary(denial))
            if sent < len(answers) and _send(process, answers[sent]):
                sent += 1
            else:
                _close_stdin(process)
    _close_stdin(process)
    exit_code = process.wait()
    timer.cancel()
    return Outcome(turns, sent, cost, list(denials.values()), exit_code, timed_out.is_set(), usage)


def _conversation(request, answers, sent, turns):
    parts = [f"{USER_MARK}\n{request}\n"]
    for number, reply in enumerate(turns):
        parts.append(f"{ASSISTANT_MARK}\n{reply}\n")
        if number < sent and number + 1 < len(turns):
            parts.append(f"{USER_MARK}\n{answers[number]}\n")
    return "\n".join(parts)


def _plugin_version(plugin, harness):
    if plugin is None:
        return None
    manifest = plugin / MANIFESTS[harness]
    try:
        return json.loads(manifest.read_text()).get("version")
    except (OSError, json.JSONDecodeError):
        return None


def _claude_command(args, plugin, model):
    return [
        args.claude, "-p",
        "--input-format", "stream-json",
        "--output-format", "stream-json",
        "--verbose",
        "--model", model,
        "--plugin-dir", str(plugin),
        "--add-dir", str(plugin),
        "--setting-sources", "project",
        "--permission-mode", "acceptEdits",
        "--allowedTools", *PRE_APPROVED_TOOLS, *args.allow_tool,
        "--disallowedTools", "AskUserQuestion",
        "--no-session-persistence",
    ]


def _cursor_command(args, model):
    disallowed = [tool for tool in CURSOR_DISALLOWED_TOOLS if tool not in args.allow_tool]
    command = [args.node, str(CURSOR_DRIVER), "--sdk", str(args.cursor_sdk), "--model", model]
    for source in args.setting_source or CURSOR_SETTING_SOURCES:
        command += ["--setting-source", source]
    for tool in disallowed:
        command += ["--disallow-tool", tool]
    return command


def _install_cursor_plugin(plugin, cursor_home):
    local = Path(cursor_home) / "plugins" / "local"
    local.mkdir(parents=True, exist_ok=True)
    installed = Path(tempfile.mkdtemp(prefix="scenario-run-", suffix=f"-{plugin.name}", dir=local))
    shutil.copytree(plugin, installed, dirs_exist_ok=True)
    return installed


def _write_record(out, args, setup, answers, outcome, project, original):
    scrub = _scrubber([(project, "<project>"), *[(path, "<plugin>") for path in setup.scrubbed]])
    (out / "conversation.txt").write_text(scrub(_conversation(args.request, answers, outcome.sent, outcome.turns)))
    (out / "changes.diff").write_text(scrub(_diff(_snapshot(original), _snapshot(project))))
    meta = {
        "label": args.label,
        "harness": setup.harness,
        "model": setup.model,
        "plugin": args.plugin,
        "plugin_version": _plugin_version(setup.plugin, setup.harness),
        "request": args.request,
        "answers_total": len(answers),
        "answers_used": outcome.sent,
        "turns": len(outcome.turns),
        "cost_usd": outcome.cost,
        "permission_denials": outcome.denials,
        "exit_code": outcome.exit_code,
        "timed_out": outcome.timed_out,
    }
    if setup.harness == "cursor":
        meta["tokens"] = outcome.usage
    (out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")


def _exit_status(outcome, timeout):
    if outcome.timed_out:
        print(f"scenario_run: timed out after {timeout} seconds", file=sys.stderr)
        return 3
    if outcome.exit_code != 0:
        print(f"scenario_run: the agent process exited with code {outcome.exit_code}", file=sys.stderr)
        return 3
    return 0


def run(args):
    harness = args.harness
    if harness == "claude" and not args.plugin:
        raise UsageError("--plugin is required for the claude harness")
    if harness == "claude" and args.setting_source:
        raise UsageError("--setting-source applies to the cursor harness only")
    plugin = Path(args.plugin).resolve() if args.plugin else None
    if plugin and not (plugin / MANIFESTS[harness]).is_file():
        raise UsageError(f"plugin directory has no {MANIFESTS[harness].as_posix()}: {args.plugin}")
    model = args.model or DEFAULT_MODELS[harness]
    placements = [_parse_place(spec) for spec in args.place]
    answers = json.loads(Path(args.answers).read_text()) if args.answers else []
    if not isinstance(answers, list) or not all(isinstance(item, str) for item in answers):
        raise UsageError("--answers must hold a JSON list of strings")
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        raise UsageError(f"{out} already exists and is not empty")
    out.mkdir(parents=True, exist_ok=True)

    work = Path(tempfile.mkdtemp(prefix="scenario-run-"))
    try:
        project, original = work / "project", work / "original"
        project.mkdir()
        original.mkdir()
        for source, destination in placements:
            _copy_into(project, source, destination)
            _copy_into(original, source, destination)
        installed = _install_cursor_plugin(plugin, args.cursor_home) if harness == "cursor" and plugin else None
        try:
            command = _cursor_command(args, model) if harness == "cursor" else _claude_command(args, plugin, model)
            outcome = _drive(command, project, args.request, answers, args.timeout, out / "transcript.jsonl")
            setup = Setup(harness, model, plugin, [path for path in (plugin, installed) if path])
            _write_record(out, args, setup, answers, outcome, project, original)
        finally:
            if installed:
                shutil.rmtree(installed, ignore_errors=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return _exit_status(outcome, args.timeout)


def _item_name(rng):
    return "r" + "".join(rng.choices("0123456789abcdef", k=8))


def blind(args):
    runs = [Path(path) for path in args.runs]
    for path in runs:
        if not all((path / name).is_file() for name in RECORD_FILES):
            raise UsageError(f"not a run record: {path}")
    out, key = Path(args.out), Path(args.key)
    for target in (out, key):
        if target.exists():
            raise UsageError(f"{target} already exists")
    rng = random.Random(args.seed) if args.seed is not None else random.SystemRandom()
    mapping = {}
    for path in runs:
        identifier = _item_name(rng)
        while identifier in mapping:
            identifier = _item_name(rng)
        mapping[identifier] = str(path)
    out.mkdir(parents=True)
    for identifier, path in mapping.items():
        (out / identifier).mkdir()
        for name in BLIND_FILES:
            shutil.copy2(Path(path) / name, out / identifier / name)
    key.parent.mkdir(parents=True, exist_ok=True)
    key.write_text(json.dumps(mapping, indent=2) + "\n")
    return 0


def judge(args):
    inputs = {
        "bundle": Path(args.bundle),
        "scenario": Path(args.scenario),
        "rubric": Path(args.rubric),
        "judge spec": Path(args.judge_spec),
        "schema": Path(args.schema),
        "reference": Path(args.reference),
    }
    for name, path in inputs.items():
        if not path.exists():
            raise UsageError(f"{name} not found: {path}")
    if not any(inputs["bundle"].iterdir()):
        raise UsageError(f"bundle is empty: {args.bundle}")
    out = Path(args.out)
    if out.exists():
        raise UsageError(f"{out} already exists")
    work = Path(tempfile.mkdtemp(prefix="scenario-judge-"))
    try:
        shutil.copytree(inputs["bundle"], work / "items")
        shutil.copy2(inputs["rubric"], work / "rubric.md")
        shutil.copy2(inputs["scenario"], work / "scenario.md")
        shutil.copy2(inputs["reference"], work / "state-of-practice.md")
        command = [
            args.claude, "-p", JUDGE_PROMPT,
            "--model", args.model,
            "--system-prompt", inputs["judge spec"].read_text(),
            "--json-schema", inputs["schema"].read_text(),
            "--output-format", "json",
            "--tools", "Read,Grep,Glob",
            "--setting-sources", "project",
            "--no-session-persistence",
        ]
        try:
            completed = subprocess.run(command, cwd=work, capture_output=True, text=True, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            print(f"scenario_run: judge timed out after {args.timeout} seconds", file=sys.stderr)
            return 3
    finally:
        shutil.rmtree(work, ignore_errors=True)
    try:
        reply = json.loads(completed.stdout)
    except json.JSONDecodeError:
        print(f"scenario_run: judge exited with code {completed.returncode} and no JSON reply", file=sys.stderr)
        return 3
    if reply.get("is_error"):
        print(f"scenario_run: judge failed: {reply.get('result')}", file=sys.stderr)
        return 3
    if "structured_output" not in reply:
        print("scenario_run: judge reply has no structured output", file=sys.stderr)
        return 3
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(reply["structured_output"], indent=2) + "\n")
    print(f"judge cost: ${reply.get('total_cost_usd', 0):.2f}")
    return 0


def unblind(args):
    mapping = json.loads(Path(args.key).read_text())
    verdict = json.loads(Path(args.verdict).read_text())
    items = {entry.get("item"): entry for entry in verdict.get("items", [])}
    for identifier in mapping:
        if identifier not in items:
            raise UsageError(f"verdict has no item for {identifier}")
    for identifier in items:
        if identifier not in mapping:
            raise UsageError(f"verdict item {identifier} is not in the key")
    for identifier, run in mapping.items():
        score = {"scenario": verdict.get("scenario"), **items[identifier]}
        (Path(run) / "score.json").write_text(json.dumps(score, indent=2) + "\n")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Execute one skill of a working-tree plugin against a fixture project")
    commands = parser.add_subparsers(dest="command", required=True)

    runner = commands.add_parser("run", help="run a skill with scripted user answers and store the outcome")
    runner.add_argument("--harness", choices=sorted(MANIFESTS), default="claude", help="agent harness that loads the plugin")
    runner.add_argument("--plugin", help="plugin directory in the working tree; the cursor harness may run without one")
    runner.add_argument("--place", action="append", default=[], metavar="SRC=DEST", help="copy a fixture file or directory into the project")
    runner.add_argument("--request", required=True, help="first user message")
    runner.add_argument("--answers", help="JSON list of user messages sent one per finished turn")
    runner.add_argument("--out", required=True, help="new directory for the run record")
    runner.add_argument("--label", default="", help="version label kept in meta.json only")
    runner.add_argument("--model", help="model of the run: sonnet for claude, composer-2.5 for cursor")
    runner.add_argument("--timeout", type=float, default=1800)
    runner.add_argument("--allow-tool", action="append", default=[], metavar="RULE", help="claude: pre-approve one more tool rule; cursor: lift the restriction on one tool name")
    runner.add_argument("--claude", default="claude", help="claude executable")
    runner.add_argument("--node", default="node", help="node executable that runs the cursor driver")
    runner.add_argument("--cursor-home", default=str(Path.home() / ".cursor"), help="folder whose plugins/local receives the plugin copy for the run")
    runner.add_argument("--setting-source", action="append", default=[], metavar="SOURCE", help="cursor: setting source of the agent, repeatable, replaces project and plugins")
    runner.add_argument("--cursor-sdk", default=str(CURSOR_SDK), help="entry module of @cursor/sdk")
    runner.set_defaults(handler=run)

    blinder = commands.add_parser("blind", help="copy run records into a bundle for the judge under opaque item names")
    blinder.add_argument("runs", nargs="+", help="run record directories")
    blinder.add_argument("--out", required=True, help="new bundle directory")
    blinder.add_argument("--key", required=True, help="new file that maps item names back to run records, kept away from the judge")
    blinder.add_argument("--seed", help="makes the item names reproducible")
    blinder.set_defaults(handler=blind)

    judger = commands.add_parser("judge", help="have the judge score a blind bundle")
    judger.add_argument("--bundle", required=True, help="bundle directory made by blind")
    judger.add_argument("--scenario", required=True, help="scenario file that holds the answer key")
    judger.add_argument("--out", required=True, help="new file for the judge's verdict")
    judger.add_argument("--rubric", default=str(DEFAULT_RUBRIC))
    judger.add_argument("--judge-spec", default=str(DEFAULT_JUDGE_SPEC))
    judger.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    judger.add_argument("--reference", default=str(DEFAULT_REFERENCE))
    judger.add_argument("--model", default="opus")
    judger.add_argument("--timeout", type=float, default=1800)
    judger.add_argument("--claude", default="claude", help="claude executable")
    judger.set_defaults(handler=judge)

    unblinder = commands.add_parser("unblind", help="write each item's verdict into its run record as score.json")
    unblinder.add_argument("--key", required=True, help="key file written by blind")
    unblinder.add_argument("--verdict", required=True, help="verdict file written by judge")
    unblinder.set_defaults(handler=unblind)

    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except UsageError as error:
        return _fail(str(error))


if __name__ == "__main__":
    sys.exit(main())
