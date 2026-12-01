import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
SCRIPT = SCRIPTS / "scenario_run.py"
DRIVER = SCRIPTS / "cursor_agent_driver.mjs"

FAKE_NODE = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json, os, sys, time

    local = os.path.join(os.environ["FAKE_CURSOR_HOME"], "plugins", "local")
    log = {
        "argv": sys.argv[1:],
        "cwd": os.getcwd(),
        "local_at_launch": sorted(os.listdir(local)) if os.path.isdir(local) else None,
        "messages": [],
    }
    installed = [name for name in log["local_at_launch"] or [] if name.startswith("scenario-run-")]
    log["installed_manifest"] = (
        open(os.path.join(local, installed[0], ".cursor-plugin", "plugin.json")).read() if installed else None
    )

    def save():
        with open(os.environ["FAKE_LOG"], "w") as handle:
            json.dump(log, handle)

    log["files"] = sorted(
        os.path.relpath(os.path.join(root, name), os.getcwd())
        for root, _, names in os.walk(os.getcwd()) for name in names
    )
    save()
    if os.environ.get("FAKE_EXIT"):
        sys.exit(int(os.environ["FAKE_EXIT"]))
    for line in sys.stdin:
        text = json.loads(line)["message"]["content"]
        log["messages"].append(text)
        save()
        if os.environ.get("FAKE_HANG"):
            time.sleep(60)
        number = len(log["messages"])
        if number == 1 and os.environ.get("FAKE_CREATE"):
            os.makedirs(os.path.join(os.getcwd(), ".cursor", "rules"), exist_ok=True)
            with open(os.path.join(os.getcwd(), ".cursor", "rules", "made.mdc"), "w") as handle:
                handle.write("made\\n")
        reply = f"reply-{number}"
        if os.environ.get("FAKE_LEAK"):
            reply += f" in {os.getcwd()} via {os.path.join(local, installed[0])}"
        result = {"type": "result", "is_error": False, "result": reply,
                  "usage": {"inputTokens": 100 * number, "outputTokens": 10 * number},
                  "permission_denials": []}
        if os.environ.get("FAKE_DENY"):
            result["permission_denials"] = [
                {"tool_name": "shell", "tool_use_id": f"id-{number}", "tool_input": {"command": "rm -rf x"}},
            ]
        print("12:00:00 INFO  service load completed", flush=True)
        print(json.dumps(result), flush=True)
    """
)

STUB_SDK = textwrap.dedent(
    """\
    import { appendFileSync } from "node:fs";

    const log = (entry) => appendFileSync(process.env.STUB_LOG, JSON.stringify(entry) + "\\n");

    export const Agent = {
      async create(options) {
        log({ created: options });
        return {
          async send(text, sendOptions) {
            log({ sent: text });
            sendOptions.onDelta({ update: { type: "tool-call-completed", callId: "c1", toolCall: { type: "read", args: { path: "/x" }, result: { status: "error" } } } });
            sendOptions.onDelta({ update: { type: "turn-ended", usage: { inputTokens: 7, outputTokens: 3 } } });
            return { wait: async () => ({ status: process.env.STUB_STATUS || "finished", result: "echo:" + text, error: { message: "boom" } }) };
          },
          async [Symbol.asyncDispose]() { log({ disposed: true }); },
        };
      },
    };
    """
)

CURSOR_ARTIFACT = "---\nglobs: \"**/*\"\n---\n\nrule\n"


class CursorBench:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.plugin = self.root / "plugin"
        (self.plugin / ".cursor-plugin").mkdir(parents=True)
        (self.plugin / ".cursor-plugin" / "plugin.json").write_text('{"name": "demo", "version": "7.7.7"}')
        (self.plugin / "skills" / "improve-rule").mkdir(parents=True)
        (self.plugin / "skills" / "improve-rule" / "SKILL.md").write_text("---\nname: improve-rule\n---\n")
        self.fixture = self.root / "fixtures" / "rule.mdc"
        self.fixture.parent.mkdir()
        self.fixture.write_text(CURSOR_ARTIFACT)
        self.answers = self.root / "answers.json"
        self.answers.write_text(json.dumps(["approve", "skip"]))
        self.cursor_home = self.root / "cursor-home"
        (self.cursor_home / "plugins" / "local").mkdir(parents=True)
        (self.cursor_home / "plugins" / "local" / "someone-elses-plugin").mkdir()
        self.node = self.root / "node"
        self.node.write_text(FAKE_NODE)
        self.node.chmod(self.node.stat().st_mode | stat.S_IEXEC)
        self.log = self.root / "fake-log.json"
        self.env = {**os.environ, "FAKE_LOG": str(self.log), "FAKE_CURSOR_HOME": str(self.cursor_home)}

    def run(self, out="runs/one", label="baseline", extra=(), env=None, plugin=None):
        command = [
            sys.executable, str(SCRIPT), "run",
            "--harness", "cursor",
            "--plugin", str(plugin or self.plugin),
            "--place", f"{self.fixture}=.cursor/rules/conventions.mdc",
            "--request", "Use the improve-rule skill on .cursor/rules/conventions.mdc",
            "--answers", str(self.answers),
            "--out", str(self.root / out),
            "--label", label,
            "--cursor-home", str(self.cursor_home),
            "--node", str(self.node),
            *extra,
        ]
        return subprocess.run(command, capture_output=True, text=True, env={**self.env, **(env or {})})

    def record(self, out="runs/one"):
        return self.root / out

    def launched(self):
        return json.loads(self.log.read_text())

    def launched_files(self):
        return self.launched()["files"]

    def local_plugins(self):
        return sorted(os.listdir(self.cursor_home / "plugins" / "local"))

    def close(self):
        self._tmp.cleanup()


class CursorBenchCase(unittest.TestCase):
    def setUp(self):
        self.bench = CursorBench()
        self.addCleanup(self.bench.close)


class InstallLifecycleTests(CursorBenchCase):
    def test_the_plugin_is_installed_into_the_cursor_local_plugins_folder_for_the_run_only(self):
        result = self.bench.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        launched = self.bench.launched()
        installed = [name for name in launched["local_at_launch"] if name.startswith("scenario-run-")]
        self.assertEqual(len(installed), 1)
        self.assertIn("someone-elses-plugin", launched["local_at_launch"])
        self.assertIn("7.7.7", launched["installed_manifest"])
        self.assertEqual(self.bench.local_plugins(), ["someone-elses-plugin"])

    def test_the_installed_copy_is_removed_when_the_driver_fails(self):
        result = self.bench.run(env={"FAKE_EXIT": "5"})
        self.assertEqual(result.returncode, 3)
        self.assertEqual(self.bench.local_plugins(), ["someone-elses-plugin"])

    def test_the_installed_copy_is_removed_when_the_run_times_out(self):
        result = self.bench.run(extra=["--timeout", "1"], env={"FAKE_HANG": "1"})
        self.assertEqual(result.returncode, 3)
        self.assertIn("timed out", result.stderr)
        self.assertEqual(self.bench.local_plugins(), ["someone-elses-plugin"])

    def test_each_run_installs_under_a_name_of_its_own(self):
        first = self.bench.run(out="runs/a")
        names_first = [n for n in self.bench.launched()["local_at_launch"] if n.startswith("scenario-run-")]
        second = self.bench.run(out="runs/b")
        names_second = [n for n in self.bench.launched()["local_at_launch"] if n.startswith("scenario-run-")]
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        self.assertNotEqual(names_first, names_second)

    def test_a_directory_without_a_cursor_manifest_is_a_usage_error_and_installs_nothing(self):
        bare = self.bench.root / "bare"
        bare.mkdir()
        result = self.bench.run(plugin=bare)
        self.assertEqual(result.returncode, 2)
        self.assertIn(".cursor-plugin/plugin.json", result.stderr)
        self.assertEqual(self.bench.local_plugins(), ["someone-elses-plugin"])
        self.assertFalse(self.bench.log.exists())

    def test_a_claude_manifest_does_not_satisfy_the_cursor_harness(self):
        claude_only = self.bench.root / "claude-only"
        (claude_only / ".claude-plugin").mkdir(parents=True)
        (claude_only / ".claude-plugin" / "plugin.json").write_text('{"name": "x"}')
        result = self.bench.run(plugin=claude_only)
        self.assertEqual(result.returncode, 2)


class LaunchTests(CursorBenchCase):
    def argv_values(self, flag):
        argv = self.bench.launched()["argv"]
        return [argv[index + 1] for index, item in enumerate(argv) if item == flag]

    def test_the_driver_gets_the_project_as_its_working_directory_and_the_script_path(self):
        self.assertEqual(self.bench.run().returncode, 0)
        launched = self.bench.launched()
        self.assertTrue(launched["argv"][0].endswith("cursor_agent_driver.mjs"))
        self.assertNotEqual(Path(launched["cwd"]).resolve(), self.bench.root.resolve())
        self.assertFalse(Path(launched["cwd"]).exists())

    def test_default_model_and_setting_sources_keep_user_configuration_out(self):
        self.assertEqual(self.bench.run().returncode, 0)
        self.assertEqual(self.argv_values("--model"), ["composer-2.5"])
        self.assertEqual(sorted(self.argv_values("--setting-source")), ["plugins", "project"])

    def test_model_can_be_changed(self):
        self.assertEqual(self.bench.run(extra=["--model", "grok-4.7"]).returncode, 0)
        self.assertEqual(self.argv_values("--model"), ["grok-4.7"])

    def test_questions_the_user_cannot_answer_and_unattended_effects_are_switched_off(self):
        self.assertEqual(self.bench.run().returncode, 0)
        self.assertEqual(
            sorted(self.argv_values("--disallow-tool")),
            ["askQuestion", "generateImage", "shell", "webFetch", "webSearch"],
        )

    def test_allow_tool_lifts_one_restriction_for_the_run(self):
        self.assertEqual(self.bench.run(extra=["--allow-tool", "shell"]).returncode, 0)
        self.assertNotIn("shell", self.argv_values("--disallow-tool"))
        self.assertIn("askQuestion", self.argv_values("--disallow-tool"))

    def test_setting_source_replaces_the_default_sources(self):
        self.assertEqual(self.bench.run(extra=["--setting-source", "project", "--setting-source", "team"]).returncode, 0)
        self.assertEqual(sorted(self.argv_values("--setting-source")), ["project", "team"])

    def test_scripted_answers_follow_the_request_one_per_turn(self):
        self.assertEqual(self.bench.run().returncode, 0)
        self.assertEqual(
            self.bench.launched()["messages"],
            ["Use the improve-rule skill on .cursor/rules/conventions.mdc", "approve", "skip"],
        )


class PlacementTests(CursorBenchCase):
    def test_a_fixture_directory_can_be_placed_at_the_project_root(self):
        tree = self.bench.root / "tree"
        (tree / "src").mkdir(parents=True)
        (tree / "src" / "app.py").write_text("print(1)\n")
        (tree / "pyproject.toml").write_text("[project]\n")
        command = [
            sys.executable, str(SCRIPT), "run", "--harness", "cursor", "--plugin", str(self.bench.plugin),
            "--place", f"{tree}=.", "--request", "x", "--out", str(self.bench.root / "runs/root"),
            "--cursor-home", str(self.bench.cursor_home), "--node", str(self.bench.node),
        ]
        result = subprocess.run(command, capture_output=True, text=True, env={**self.bench.env, "FAKE_CREATE": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        diff = (self.bench.record("runs/root") / "changes.diff").read_text()
        self.assertIn("b/.cursor/rules/made.mdc", diff)
        self.assertNotIn("pyproject.toml", diff)
        self.assertIn("src/app.py", self.bench.launched_files())


class WithoutPluginTests(CursorBenchCase):
    def run_without_plugin(self, harness, extra=()):
        command = [
            sys.executable, str(SCRIPT), "run", "--harness", harness,
            "--request", "Use the create-rule skill", "--out", str(self.bench.root / "runs/none"),
            "--cursor-home", str(self.bench.cursor_home), "--node", str(self.bench.node), *extra,
        ]
        return subprocess.run(command, capture_output=True, text=True, env=self.bench.env)

    def test_the_cursor_harness_can_run_with_no_plugin_and_installs_nothing(self):
        result = self.run_without_plugin("cursor", extra=["--setting-source", "project", "--setting-source", "team"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.bench.launched()["local_at_launch"], ["someone-elses-plugin"])
        meta = json.loads((self.bench.record("runs/none") / "meta.json").read_text())
        self.assertIsNone(meta["plugin"])
        self.assertIsNone(meta["plugin_version"])

    def test_the_claude_harness_still_needs_a_plugin(self):
        result = self.run_without_plugin("claude")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--plugin", result.stderr)

    def test_setting_source_is_refused_for_the_claude_harness(self):
        result = self.run_without_plugin("claude", extra=["--plugin", str(self.bench.plugin), "--setting-source", "team"])
        self.assertEqual(result.returncode, 2)
        self.assertIn("--setting-source", result.stderr)


class RecordTests(CursorBenchCase):
    def test_the_record_has_the_files_the_blind_judge_step_reads(self):
        self.assertEqual(self.bench.run(env={"FAKE_CREATE": "1"}).returncode, 0)
        record = self.bench.record()
        conversation = (record / "conversation.txt").read_text()
        self.assertIn("reply-1", conversation)
        self.assertIn("approve", conversation)
        diff = (record / "changes.diff").read_text()
        self.assertIn("b/.cursor/rules/made.mdc", diff)
        self.assertNotIn("conventions.mdc", diff)

    def test_meta_names_the_harness_the_cursor_plugin_version_and_the_tokens_spent(self):
        self.assertEqual(self.bench.run(label="baseline").returncode, 0)
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["harness"], "cursor")
        self.assertEqual(meta["plugin_version"], "7.7.7")
        self.assertEqual(meta["model"], "composer-2.5")
        self.assertEqual(meta["label"], "baseline")
        self.assertEqual(meta["answers_used"], 2)
        self.assertEqual(meta["tokens"], {"inputTokens": 300, "outputTokens": 30})
        self.assertEqual(meta["exit_code"], 0)

    def test_failed_tool_calls_are_listed_where_the_claude_record_lists_denials(self):
        self.assertEqual(self.bench.run(env={"FAKE_DENY": "1"}).returncode, 0)
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["permission_denials"], ["shell: rm -rf x"] * 3)

    def test_paths_of_the_project_and_of_the_installed_copy_are_scrubbed(self):
        self.assertEqual(self.bench.run(env={"FAKE_LEAK": "1"}).returncode, 0)
        conversation = (self.bench.record() / "conversation.txt").read_text()
        self.assertIn("<project>", conversation)
        self.assertIn("<plugin>", conversation)
        self.assertNotIn("scenario-run-", conversation)
        self.assertNotIn(str(self.bench.cursor_home), conversation)

    def test_logs_the_sdk_prints_on_stdout_do_not_enter_the_conversation(self):
        self.assertEqual(self.bench.run().returncode, 0)
        conversation = (self.bench.record() / "conversation.txt").read_text()
        self.assertNotIn("service load completed", conversation)

    def test_a_record_already_there_is_never_overwritten(self):
        self.assertEqual(self.bench.run().returncode, 0)
        again = self.bench.run()
        self.assertEqual(again.returncode, 2)
        self.assertIn("not empty", again.stderr)


class HarnessSelectionTests(CursorBenchCase):
    def test_an_unknown_harness_is_a_usage_error(self):
        command = [sys.executable, str(SCRIPT), "run", "--harness", "vscode", "--plugin", str(self.bench.plugin),
                   "--request", "x", "--out", str(self.bench.root / "o")]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class DriverTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.sdk = self.root / "sdk.mjs"
        self.sdk.write_text(STUB_SDK)
        self.log = self.root / "stub.log"
        self.project = self.root / "project"
        self.project.mkdir()

    def drive(self, messages, extra=(), env=None, stdin=None):
        if stdin is None:
            stdin = "".join(json.dumps({"type": "user", "message": {"role": "user", "content": m}}) + "\n" for m in messages)
        required = [] if "--model" in extra else ["--model", "composer-2.5"]
        if "--setting-source" not in extra:
            required += ["--setting-source", "project"]
        return subprocess.run(
            ["node", str(DRIVER), "--sdk", str(self.sdk), *required, *extra],
            input=stdin, capture_output=True, text=True, cwd=self.project,
            env={**os.environ, "STUB_LOG": str(self.log), **(env or {})},
        )

    def events(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def results(self, completed):
        return [json.loads(line) for line in completed.stdout.splitlines() if line.startswith("{")]

    def test_every_user_line_becomes_one_result_event_with_the_agent_answer(self):
        completed = self.drive(["first", "second"])
        self.assertEqual(completed.returncode, 0, completed.stderr)
        results = self.results(completed)
        self.assertEqual([r["result"] for r in results], ["echo:first", "echo:second"])
        self.assertTrue(all(r["type"] == "result" and r["is_error"] is False for r in results))

    def test_the_agent_is_created_once_in_the_working_directory_with_the_given_options(self):
        completed = self.drive(
            ["one", "two"],
            extra=["--model", "grok-4.7", "--setting-source", "user", "--disallow-tool", "shell", "--disallow-tool", "askQuestion"],
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        created = [e["created"] for e in self.events() if "created" in e]
        self.assertEqual(len(created), 1)
        options = created[0]
        self.assertEqual(options["model"], {"id": "grok-4.7"})
        self.assertEqual(options["disallowedTools"], ["shell", "askQuestion"])
        self.assertEqual(Path(options["local"]["cwd"]).resolve(), self.project.resolve())
        self.assertEqual(options["local"]["settingSources"], ["user"])
        self.assertIn({"disposed": True}, self.events())

    def test_the_sdk_the_model_and_the_setting_sources_are_required(self):
        for omitted in ("--sdk", "--model", "--setting-source"):
            options = {"--sdk": str(self.sdk), "--model": "composer-2.5", "--setting-source": "project"}
            del options[omitted]
            command = ["node", str(DRIVER), *[part for pair in options.items() for part in pair]]
            completed = subprocess.run(command, input="", capture_output=True, text=True, cwd=self.project)
            self.assertEqual(completed.returncode, 2, omitted)
            self.assertIn(omitted, completed.stderr)

    def test_tokens_accumulate_and_failed_tool_calls_are_reported_per_turn(self):
        results = self.results(self.drive(["one", "two"]))
        self.assertEqual(results[0]["usage"]["inputTokens"], 7)
        self.assertEqual(results[1]["usage"]["inputTokens"], 14)
        self.assertEqual(results[0]["permission_denials"][0]["tool_name"], "read")
        self.assertEqual(results[1]["permission_denials"][0]["tool_input"]["file_path"], "/x")
        self.assertEqual(len(results[1]["permission_denials"]), 1)

    def test_a_run_that_does_not_finish_is_an_error_event_and_a_failing_exit_code(self):
        completed = self.drive(["one"], env={"STUB_STATUS": "error"})
        self.assertEqual(completed.returncode, 1)
        result = self.results(completed)[0]
        self.assertTrue(result["is_error"])
        self.assertIn("run error: boom", result["result"])

    def test_blank_lines_between_messages_are_ignored(self):
        message = json.dumps({"type": "user", "message": {"role": "user", "content": "one"}})
        completed = self.drive([], stdin=f"\n{message}\n\n   \n")
        self.assertEqual([r["result"] for r in self.results(completed)], ["echo:one"])


if __name__ == "__main__":
    unittest.main()
