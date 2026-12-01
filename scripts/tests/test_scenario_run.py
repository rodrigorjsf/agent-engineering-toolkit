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

SCRIPT = Path(__file__).resolve().parents[1] / "scenario_run.py"

FAKE_CLAUDE = textwrap.dedent(
    """\
    #!/usr/bin/env python3
    import json, os, sys, time

    log = {"argv": sys.argv[1:], "cwd": os.getcwd(), "messages": []}
    skill = os.path.join(os.getcwd(), ".claude/skills/bloated/SKILL.md")
    log["skill_at_launch"] = open(skill).read() if os.path.exists(skill) else None

    def save():
        with open(os.environ["FAKE_LOG"], "w") as handle:
            json.dump(log, handle)

    log["files"] = sorted(
        os.path.relpath(os.path.join(root, name), os.getcwd())
        for root, _, names in os.walk(os.getcwd()) for name in names
    )
    save()
    if "json" in sys.argv and "--output-format" in sys.argv and "--input-format" not in sys.argv:
        if os.environ.get("FAKE_JUDGE_ERROR"):
            print(json.dumps({"is_error": True, "result": "judge failed"}))
        elif os.environ.get("FAKE_NO_STRUCTURED"):
            print(json.dumps({"is_error": False, "result": "plain text", "total_cost_usd": 1.0}))
        else:
            print(json.dumps({"is_error": False, "result": "done", "total_cost_usd": 1.25,
                              "structured_output": json.loads(os.environ["FAKE_JUDGE_OUT"])}))
        sys.exit(0)
    if os.environ.get("FAKE_EXIT"):
        sys.exit(int(os.environ["FAKE_EXIT"]))
    print(json.dumps({"type": "system", "subtype": "init"}), flush=True)
    for line in sys.stdin:
        text = json.loads(line)["message"]["content"]
        log["messages"].append(text)
        save()
        if os.environ.get("FAKE_HANG"):
            time.sleep(60)
        number = len(log["messages"])
        if number == 1 and os.environ.get("FAKE_EDIT"):
            with open(skill, "a") as handle:
                handle.write("edited\\n")
        if number == 1 and os.environ.get("FAKE_CREATE"):
            with open(os.path.join(os.getcwd(), "AGENTS.md"), "w") as handle:
                handle.write("created\\n")
        reply = f"reply-{number}"
        if os.environ.get("FAKE_LEAK"):
            reply += f" in {os.getcwd()} via {os.environ['FAKE_LEAK']}"
        message = {"role": "assistant", "content": [{"type": "text", "text": reply}]}
        print(json.dumps({"type": "assistant", "message": message}), flush=True)
        result = {"type": "result", "subtype": "success", "is_error": False, "result": reply,
                  "total_cost_usd": 0.5 * number, "num_turns": 1, "permission_denials": []}
        if os.environ.get("FAKE_DENY"):
            result["permission_denials"] = [
                {"tool_name": "Bash", "tool_use_id": f"id-{number}", "tool_input": {"command": "rm -rf x"}},
                {"tool_name": "Write", "tool_use_id": "id-same", "tool_input": {"file_path": "/p/.claude/a.md"}},
            ]
        print(json.dumps(result), flush=True)
    """
)

FIXTURE = "---\ndescription: bloated\n---\n\n# Bloated\n"


class Bench:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.plugin = self.root / "plugin"
        (self.plugin / ".claude-plugin").mkdir(parents=True)
        (self.plugin / ".claude-plugin" / "plugin.json").write_text('{"name": "demo", "version": "9.9.9"}')
        self.fixture = self.root / "fixtures" / "bloated.md"
        self.fixture.parent.mkdir()
        self.fixture.write_text(FIXTURE)
        self.answers = self.root / "answers.json"
        self.answers.write_text(json.dumps(["A", "skip"]))
        self.claude = self.root / "claude"
        self.claude.write_text(FAKE_CLAUDE)
        self.claude.chmod(self.claude.stat().st_mode | stat.S_IEXEC)
        self.log = self.root / "fake-log.json"
        self.env = {**os.environ, "FAKE_LOG": str(self.log)}

    def run(self, out="runs/one", label="baseline", extra=(), env=None, answers=True):
        command = [
            sys.executable, str(SCRIPT), "run",
            "--plugin", str(self.plugin),
            "--place", f"{self.fixture}=.claude/skills/bloated/SKILL.md",
            "--request", "/demo:improve-skill .claude/skills/bloated/SKILL.md",
            "--out", str(self.root / out),
            "--label", label,
            "--claude", str(self.claude),
            *extra,
        ]
        if answers:
            command += ["--answers", str(self.answers)]
        return subprocess.run(command, capture_output=True, text=True, env={**self.env, **(env or {})})

    def record(self, out="runs/one"):
        return self.root / out

    def launched(self):
        return json.loads(self.log.read_text())

    def close(self):
        self._tmp.cleanup()


class BenchCase(unittest.TestCase):
    def setUp(self):
        self.bench = Bench()
        self.addCleanup(self.bench.close)

    def make_runs(self, count):
        runs = []
        for number in range(count):
            out = f"runs/version-{number}"
            self.assertEqual(self.bench.run(out=out, label=f"version-{number}", env={"FAKE_EDIT": "1"}).returncode, 0)
            runs.append(str(self.bench.record(out)))
        return runs

    def blind(self, runs, seed="1"):
        bundle = self.bench.root / "bundle"
        key = self.bench.root / "key.json"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "blind", "--out", str(bundle), "--key", str(key), "--seed", seed, *runs],
            capture_output=True, text=True,
        )
        return result, bundle, key

    def unblind(self, key, verdict):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "unblind", "--key", str(key), "--verdict", str(verdict)],
            capture_output=True, text=True,
        )


class RunSetupTests(BenchCase):
    def test_claude_starts_in_a_fresh_project_holding_the_placed_fixture(self):
        result = self.bench.run()
        self.assertEqual(result.returncode, 0, result.stderr)
        launched = self.bench.launched()
        self.assertEqual(launched["skill_at_launch"], FIXTURE)
        self.assertNotEqual(Path(launched["cwd"]), self.bench.fixture.parent)
        self.assertFalse(Path(launched["cwd"]).exists())

    def test_a_project_directory_placed_at_dot_becomes_the_project_root(self):
        project = self.bench.root / "fixtures" / "project"
        (project / "src").mkdir(parents=True)
        (project / "package.json").write_text("{}")
        (project / "src" / "index.ts").write_text("export {};\n")
        result = self.bench.run(extra=("--place", f"{project}=."))
        self.assertEqual(result.returncode, 0, result.stderr)
        files = self.bench.launched()["files"]
        self.assertIn("package.json", files)
        self.assertIn("src/index.ts", files)
        self.assertIn(".claude/skills/bloated/SKILL.md", files)

    def test_a_fixture_directory_placed_at_the_root_is_merged_with_the_other_placed_files(self):
        project = self.bench.root / "fixtures" / "project"
        (project / "src").mkdir(parents=True)
        (project / "src" / "app.txt").write_text("app")
        (project / ".github").mkdir()
        (project / ".github" / "ci.txt").write_text("ci")
        result = self.bench.run(extra=["--place", f"{project}=."])
        self.assertEqual(result.returncode, 0, result.stderr)
        files = self.bench.launched()["files"]
        for expected in ("src/app.txt", ".github/ci.txt", ".claude/skills/bloated/SKILL.md"):
            self.assertIn(expected, files)
        self.assertEqual((self.bench.record() / "changes.diff").read_text(), "")

    def test_the_working_tree_plugin_is_loaded_and_the_model_is_pinned(self):
        self.bench.run()
        argv = self.bench.launched()["argv"]
        self.assertEqual(argv[argv.index("--plugin-dir") + 1], str(self.bench.plugin))
        self.assertEqual(argv[argv.index("--add-dir") + 1], str(self.bench.plugin))
        self.assertEqual(argv[argv.index("--model") + 1], "sonnet")
        self.assertEqual(argv[argv.index("--setting-sources") + 1], "project")
        self.assertIn("-p", argv)

    def tools_after(self, flag):
        argv = self.bench.launched()["argv"]
        start = argv.index(flag) + 1
        end = next((index for index in range(start, len(argv)) if argv[index].startswith("--")), len(argv))
        return argv[start:end]

    def test_only_reading_tools_and_edits_are_pre_approved(self):
        self.bench.run()
        allowed = self.tools_after("--allowedTools")
        for tool in ("Read", "Grep", "Glob", "Edit", "Write", "Skill", "Agent"):
            self.assertIn(tool, allowed)
        self.assertNotIn("Bash", allowed)
        self.assertIn("Bash(wc:*)", allowed)
        self.assertEqual(self.bench.launched()["argv"][self.bench.launched()["argv"].index("--permission-mode") + 1], "acceptEdits")

    def test_extra_tools_can_be_approved_for_one_run(self):
        self.bench.run(extra=["--allow-tool", "Bash(make test:*)"])
        self.assertIn("Bash(make test:*)", self.tools_after("--allowedTools"))

    def test_model_can_be_chosen(self):
        self.bench.run(extra=["--model", "opus"])
        argv = self.bench.launched()["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "opus")

    def test_questions_are_asked_in_text_so_scripted_answers_can_reply(self):
        self.bench.run()
        argv = self.bench.launched()["argv"]
        self.assertEqual(argv[argv.index("--disallowedTools") + 1], "AskUserQuestion")

    def test_the_source_fixture_is_never_modified(self):
        self.bench.run(env={"FAKE_EDIT": "1"})
        self.assertEqual(self.bench.fixture.read_text(), FIXTURE)

    def test_an_existing_record_is_never_overwritten(self):
        self.assertEqual(self.bench.run().returncode, 0)
        before = (self.bench.record() / "meta.json").read_text()
        second = self.bench.run()
        self.assertEqual(second.returncode, 2)
        self.assertIn("already exists", second.stderr)
        self.assertEqual((self.bench.record() / "meta.json").read_text(), before)

    def test_a_missing_plugin_directory_is_rejected_before_claude_starts(self):
        self.bench.plugin.rename(self.bench.root / "moved")
        result = self.bench.run()
        self.assertEqual(result.returncode, 2)
        self.assertIn("plugin", result.stderr)
        self.assertFalse(self.bench.log.exists())

    def test_a_missing_fixture_is_rejected_before_claude_starts(self):
        self.bench.fixture.unlink()
        result = self.bench.run()
        self.assertEqual(result.returncode, 2)
        self.assertIn("fixture", result.stderr)
        self.assertFalse(self.bench.log.exists())


class ScriptedAnswerTests(BenchCase):
    def test_the_request_goes_first_then_each_answer_after_a_turn_ends(self):
        self.bench.run()
        self.assertEqual(
            self.bench.launched()["messages"],
            ["/demo:improve-skill .claude/skills/bloated/SKILL.md", "A", "skip"],
        )

    def test_without_answers_only_the_request_is_sent(self):
        self.bench.run(answers=False)
        self.assertEqual(len(self.bench.launched()["messages"]), 1)

    def test_the_conversation_is_recorded_in_turn_order(self):
        self.bench.run()
        conversation = (self.bench.record() / "conversation.txt").read_text()
        order = ["/demo:improve-skill", "reply-1", "A", "reply-2", "skip", "reply-3"]
        positions = [conversation.index(item) for item in order]
        self.assertEqual(positions, sorted(positions))

    def test_the_run_record_counts_what_was_consumed(self):
        self.bench.run()
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["answers_total"], 2)
        self.assertEqual(meta["answers_used"], 2)
        self.assertEqual(meta["turns"], 3)
        self.assertEqual(meta["exit_code"], 0)
        self.assertFalse(meta["timed_out"])


class RecordTests(BenchCase):
    def test_changes_to_the_project_are_stored_as_a_diff(self):
        self.bench.run(env={"FAKE_EDIT": "1"})
        diff = (self.bench.record() / "changes.diff").read_text()
        self.assertIn("--- a/.claude/skills/bloated/SKILL.md", diff)
        self.assertIn("+++ b/.claude/skills/bloated/SKILL.md", diff)
        self.assertIn("+edited", diff)

    def test_a_created_file_appears_in_the_diff_against_nothing(self):
        self.bench.run(env={"FAKE_CREATE": "1"})
        diff = (self.bench.record() / "changes.diff").read_text()
        self.assertIn("--- /dev/null", diff)
        self.assertIn("+++ b/AGENTS.md", diff)
        self.assertIn("+created", diff)

    def test_a_run_that_changed_nothing_has_an_empty_diff(self):
        self.bench.run()
        self.assertEqual((self.bench.record() / "changes.diff").read_text(), "")

    def test_the_raw_stream_is_kept(self):
        self.bench.run()
        lines = (self.bench.record() / "transcript.jsonl").read_text().splitlines()
        self.assertEqual(json.loads(lines[-1])["type"], "result")

    def test_meta_keeps_the_plugin_path_as_it_was_given(self):
        relative = Path(os.path.relpath(self.bench.plugin, Path.cwd()))
        command = [
            sys.executable, str(SCRIPT), "run", "--plugin", str(relative), "--request", "r",
            "--out", str(self.bench.root / "runs/relative"), "--claude", str(self.bench.claude),
        ]
        subprocess.run(command, capture_output=True, text=True, env=self.bench.env)
        meta = json.loads((self.bench.root / "runs/relative/meta.json").read_text())
        self.assertEqual(meta["plugin"], str(relative))

    def test_meta_names_the_label_model_and_plugin(self):
        self.bench.run(label="rewrite-1")
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["label"], "rewrite-1")
        self.assertEqual(meta["model"], "sonnet")
        self.assertEqual(meta["plugin_version"], "9.9.9")
        self.assertEqual(meta["plugin"], str(self.bench.plugin))
        self.assertEqual(meta["cost_usd"], 1.5)

    def test_absolute_paths_are_replaced_in_the_recorded_text(self):
        self.bench.run(env={"FAKE_LEAK": str(self.bench.plugin)})
        conversation = (self.bench.record() / "conversation.txt").read_text()
        self.assertIn("<project>", conversation)
        self.assertIn("<plugin>", conversation)
        self.assertNotIn(str(self.bench.plugin), conversation)
        self.assertNotIn(str(self.bench.root), conversation)


class PermissionRecordTests(BenchCase):
    def test_denied_tool_calls_are_listed_once_each_in_meta(self):
        self.bench.run(env={"FAKE_DENY": "1"})
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(
            sorted(meta["permission_denials"]),
            ["Bash: rm -rf x", "Bash: rm -rf x", "Bash: rm -rf x", "Write: /p/.claude/a.md"],
        )

    def test_a_run_with_no_denials_records_an_empty_list(self):
        self.bench.run()
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["permission_denials"], [])


class JudgeBench(BenchCase):
    def setUp(self):
        super().setUp()
        self.runs = self.make_runs(2)
        result, self.bundle, self.key = self.blind(self.runs, seed="3")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.scenario = self.bench.root / "s7.md"
        self.scenario.write_text("# S7 answer key\n")
        self.rubric = self.bench.root / "rubric.md"
        self.rubric.write_text("# Rubric\n")
        self.spec = self.bench.root / "judge.md"
        self.spec.write_text("You are the judge.\n")
        self.schema = self.bench.root / "schema.json"
        self.schema.write_text('{"type": "object"}')
        self.reference = self.bench.root / "practice.md"
        self.reference.write_text("# State of practice\n")
        self.ids = sorted(path.name for path in self.bundle.iterdir())
        self.verdict = {"scenario": "S7", "items": [{"item": identifier, "marker": identifier} for identifier in self.ids]}

    def judge(self, out="judged.json", env=None, extra=()):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "judge",
             "--bundle", str(self.bundle), "--scenario", str(self.scenario), "--out", str(self.bench.root / out),
             "--rubric", str(self.rubric), "--judge-spec", str(self.spec), "--schema", str(self.schema),
             "--reference", str(self.reference), "--claude", str(self.bench.claude), *extra],
            capture_output=True, text=True,
            env={**self.bench.env, "FAKE_JUDGE_OUT": json.dumps(self.verdict), **(env or {})},
        )


class JudgeTests(JudgeBench):
    def test_the_judge_works_in_a_directory_holding_only_the_inputs_it_may_see(self):
        self.assertEqual(self.judge().returncode, 0)
        files = self.bench.launched()["files"]
        expected = ["rubric.md", "scenario.md", "state-of-practice.md"]
        expected += [f"items/{identifier}/{name}" for identifier in self.ids for name in ("changes.diff", "conversation.txt")]
        self.assertEqual(files, sorted(expected))

    def test_the_judge_runs_on_opus_with_read_only_tools_and_the_written_spec(self):
        self.judge()
        argv = self.bench.launched()["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "opus")
        self.assertEqual(argv[argv.index("--tools") + 1], "Read,Grep,Glob")
        self.assertEqual(argv[argv.index("--system-prompt") + 1], "You are the judge.\n")
        self.assertEqual(argv[argv.index("--json-schema") + 1], '{"type": "object"}')

    def test_the_prompt_names_the_inputs_but_no_run_or_version(self):
        self.judge()
        argv = self.bench.launched()["argv"]
        prompt = argv[argv.index("-p") + 1]
        for name in ("rubric.md", "scenario.md", "state-of-practice.md", "items"):
            self.assertIn(name, prompt)
        self.assertNotIn("version-", " ".join(argv))
        self.assertNotIn("9.9.9", " ".join(argv))

    def test_the_verdict_is_written_as_the_judge_returned_it(self):
        self.judge()
        self.assertEqual(json.loads((self.bench.root / "judged.json").read_text()), self.verdict)

    def test_an_error_from_the_judge_is_reported_and_nothing_is_written(self):
        result = self.judge(env={"FAKE_JUDGE_ERROR": "1"})
        self.assertEqual(result.returncode, 3)
        self.assertIn("judge failed", result.stderr)
        self.assertFalse((self.bench.root / "judged.json").exists())

    def test_a_reply_without_structured_output_is_reported(self):
        result = self.judge(env={"FAKE_NO_STRUCTURED": "1"})
        self.assertEqual(result.returncode, 3)
        self.assertIn("structured", result.stderr)

    def test_an_existing_verdict_is_not_overwritten(self):
        self.judge()
        result = self.judge()
        self.assertEqual(result.returncode, 2)
        self.assertIn("already exists", result.stderr)

    def test_a_missing_input_is_rejected_before_claude_starts(self):
        self.bench.log.unlink()
        self.rubric.unlink()
        result = self.judge()
        self.assertEqual(result.returncode, 2)
        self.assertIn("rubric", result.stderr)
        self.assertFalse(self.bench.log.exists())


class UnblindTests(JudgeBench):
    def unblind_judged(self):
        self.judge()
        return self.unblind(self.key, self.bench.root / "judged.json")

    def test_each_run_record_receives_its_own_score(self):
        self.assertEqual(self.unblind_judged().returncode, 0)
        mapping = json.loads(self.key.read_text())
        for identifier, run in mapping.items():
            score = json.loads((Path(run) / "score.json").read_text())
            self.assertEqual(score["item"], identifier)
            self.assertEqual(score["marker"], identifier)
            self.assertEqual(score["scenario"], "S7")

    def test_a_verdict_that_skips_an_item_is_rejected_and_writes_nothing(self):
        self.verdict["items"].pop()
        result = self.unblind_judged()
        self.assertEqual(result.returncode, 2)
        self.assertIn("no item", result.stderr)
        for run in self.runs:
            self.assertFalse((Path(run) / "score.json").exists())


class FailureTests(BenchCase):
    def test_a_hung_run_is_killed_at_the_timeout_and_still_recorded(self):
        result = self.bench.run(extra=["--timeout", "2"], env={"FAKE_HANG": "1"})
        self.assertEqual(result.returncode, 3)
        self.assertIn("timed out", result.stderr)
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertTrue(meta["timed_out"])

    def test_a_failing_claude_is_reported_with_its_exit_code(self):
        result = self.bench.run(env={"FAKE_EXIT": "7"})
        self.assertEqual(result.returncode, 3)
        meta = json.loads((self.bench.record() / "meta.json").read_text())
        self.assertEqual(meta["exit_code"], 7)


class BlindTests(BenchCase):
    def test_each_run_becomes_an_item_with_only_conversation_and_diff(self):
        result, bundle, _ = self.blind(self.make_runs(3))
        self.assertEqual(result.returncode, 0, result.stderr)
        items = sorted(path for path in bundle.iterdir())
        self.assertEqual(len(items), 3)
        for item in items:
            self.assertEqual(sorted(path.name for path in item.iterdir()), ["changes.diff", "conversation.txt"])

    def test_the_key_maps_every_item_back_to_its_run(self):
        runs = self.make_runs(3)
        _, bundle, key = self.blind(runs)
        mapping = json.loads(key.read_text())
        self.assertEqual(sorted(mapping.values()), sorted(runs))
        self.assertEqual(sorted(mapping), sorted(path.name for path in bundle.iterdir()))

    def test_item_names_and_contents_carry_no_label_or_run_path(self):
        runs = self.make_runs(2)
        _, bundle, _ = self.blind(runs)
        for path in bundle.rglob("*"):
            self.assertNotIn("version-", path.name)
            self.assertNotIn("baseline", path.name)
            if path.is_file():
                text = path.read_text()
                self.assertNotIn("version-", text)
                self.assertNotIn("9.9.9", text)

    def test_the_key_stays_outside_the_bundle(self):
        _, bundle, key = self.blind(self.make_runs(2))
        self.assertNotIn(bundle, key.parents)

    def test_the_seed_decides_the_item_names(self):
        runs = self.make_runs(2)
        _, first, first_key = self.blind(runs, seed="1")
        names_first = sorted(path.name for path in first.iterdir())
        shutil.rmtree(first)
        first_key.unlink()
        _, again, again_key = self.blind(runs, seed="1")
        self.assertEqual(names_first, sorted(path.name for path in again.iterdir()))
        shutil.rmtree(again)
        again_key.unlink()
        _, other, _ = self.blind(runs, seed="2")
        self.assertNotEqual(names_first, sorted(path.name for path in other.iterdir()))

    def test_an_existing_bundle_is_not_overwritten(self):
        runs = self.make_runs(2)
        self.blind(runs)
        result, _, _ = self.blind(runs)
        self.assertEqual(result.returncode, 2)
        self.assertIn("already exists", result.stderr)

    def test_a_directory_that_is_not_a_run_record_is_rejected(self):
        result, _, _ = self.blind([str(self.bench.root)])
        self.assertEqual(result.returncode, 2)
        self.assertIn("run record", result.stderr)


if __name__ == "__main__":
    unittest.main()
