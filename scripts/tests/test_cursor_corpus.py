import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("CORPUS_ROOT", Path(__file__).resolve().parents[2]))
TESTS = ROOT / ".claude/PRPs/tests"
FIXTURES = TESTS / "fixtures/cursor"
SCENARIOS = TESTS / "scenarios/cursor"
BASE_SCENARIOS = TESTS / "scenarios"

CURSOR_SCENARIO_IDS = {f"S{number}-cursor" for number in range(1, 10)}
ARTIFACT_TYPES = ("rule", "hooks", "skill", "subagent")
SEVERITY_LABELS = ("AUTO-FAIL", "HIGH", "MEDIUM", "LOW")
RULE_KEYS = {"description", "globs", "alwaysApply"}
SKILL_KEYS = {"name", "description", "paths", "disable-model-invocation", "icon", "color", "metadata"}
SUBAGENT_KEYS = {"name", "description", "model", "readonly", "is_background"}
HOOK_HANDLER_TYPES = {"command", "prompt"}
CAMEL_CASE = re.compile(r"^[a-z][A-Za-z]+$")
ANSWER_KEY_LABELS = re.compile(r"VIOLATION|PLANTED|\[STALE")
CLAUDE_DIALECT = {
    "a Claude skill-directory variable": re.compile(r"\$\{CLAUDE_[A-Z_]+\}"),
    "a Claude configuration directory": re.compile(r"\.claude/(?!PRPs/tests)"),
    "a Claude memory file": re.compile(r"CLAUDE\.md"),
    "a Claude hook event": re.compile(r"\b(?:PreToolUse|PostToolUse|SessionStart|UserPromptSubmit)\b"),
    "a Claude subagent field": re.compile(r"\bmaxTurns\b|^tools:", re.M),
    "a Claude model tier alias": re.compile(r"^model: (?:sonnet|opus|haiku)\b", re.M),
    "a Claude rule key": re.compile(r"^paths:", re.M),
}
RETIRED_CONVENTIONS = {
    "a tag or behaviour block": re.compile(r"<(?:TRIGGER|BEHAVIOUR|HARD_RULES|PROCESS|PHASE)\b|semantic tag", re.I),
    "a self-validation phase": re.compile(r"self-validation|validation loop|validation-criteria", re.I),
    "a hard line, turn or instruction limit": re.compile(r"15–40|10–30|≤ ?50 lines|≤ ?500 lines|auto-fail on|hard limit", re.I),
    "a required source attribution": re.compile(r"Source:|evidence citation", re.I),
    "option cards or token estimates": re.compile(r"3-option|options? A/B|token impact", re.I),
    "the retired scoring sheet": re.compile(r"evaluation-template|5-dimension", re.I),
}
PLANTED_ROW = re.compile(r"^\| (V\d+) \|", re.M)
ARTIFACT_SECTION = re.compile(r"^### (skill|hook|rule|subagent) ", re.M)


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None
    keys = {}
    for line in match.group(1).splitlines():
        entry = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if entry:
            keys[entry.group(1)] = entry.group(2).strip()
    return keys


def section(text, heading):
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else None


def scenario_files():
    return sorted(SCENARIOS.glob("*.md"))


def planted_violations(text):
    found = {}
    sections = list(ARTIFACT_SECTION.finditer(text))
    for index, part in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
        found[part.group(1)] = PLANTED_ROW.findall(text[part.end():end])
    return found


class FixtureTests(unittest.TestCase):
    def files(self):
        return sorted(path for path in FIXTURES.rglob("*") if path.is_file())

    def test_every_artifact_type_has_a_bloated_and_a_reasonable_fixture(self):
        names = {path.name for path in self.files()}
        for kind in ARTIFACT_TYPES:
            matching = {name for name in names if name.startswith(("bloated-" + kind, "reasonable-" + kind))}
            self.assertTrue(any(n.startswith("bloated-" + kind) for n in matching), f"bloated {kind}")
            self.assertTrue(any(n.startswith("reasonable-" + kind) for n in matching), f"reasonable {kind}")

    def test_fixtures_hold_no_answer_key_label(self):
        self.assertTrue(self.files())
        for path in self.files():
            self.assertIsNone(ANSWER_KEY_LABELS.search(path.read_text()), path.name)

    def test_reasonable_fixtures_and_the_project_are_written_in_cursor_dialect_only(self):
        for path in self.files():
            if path.name.startswith("bloated-"):
                continue
            text = path.read_text()
            for dialect, pattern in CLAUDE_DIALECT.items():
                self.assertIsNone(pattern.search(text), f"{path.name} holds {dialect}")

    def test_rules_are_mdc_files_with_only_cursor_keys(self):
        rules = sorted(FIXTURES.glob("*-rule.*"))
        self.assertEqual([path.name for path in rules], ["bloated-rule.mdc", "reasonable-rule.mdc"])
        for path in rules:
            keys = frontmatter(path.read_text())
            self.assertIsNotNone(keys, path.name)
            self.assertLessEqual(set(keys), RULE_KEYS, path.name)

    def test_hook_configs_have_a_version_flat_entries_and_camel_case_events(self):
        configs = [path for path in self.files() if path.name.endswith("hooks.json")]
        self.assertEqual(len(configs), 2)
        for path in configs:
            config = json.loads(path.read_text())
            self.assertIsInstance(config["version"], int, path.name)
            self.assertTrue(config["hooks"], path.name)
            for event, entries in config["hooks"].items():
                self.assertRegex(event, CAMEL_CASE, f"{path.name} {event}")
                for entry in entries:
                    self.assertNotIn("hooks", entry, f"{path.name} nests handlers under {event}")

    def test_the_reasonable_hook_config_only_uses_handler_types_cursor_defines(self):
        config = json.loads((FIXTURES / "reasonable-hooks.json").read_text())
        for entries in config["hooks"].values():
            for entry in entries:
                self.assertIn(entry.get("type", "command"), HOOK_HANDLER_TYPES)
                self.assertIn("command", entry)

    def test_skills_use_cursor_frontmatter_and_bundled_paths_relative_to_the_skill(self):
        for path in [FIXTURES / "bloated-skill.md", FIXTURES / "reasonable-skill.md"]:
            keys = frontmatter(path.read_text())
            self.assertLessEqual(set(keys), SKILL_KEYS, path.name)
        reasonable = (FIXTURES / "reasonable-skill.md").read_text()
        self.assertIn("name", frontmatter(reasonable))
        self.assertRegex(reasonable, r"`scripts/[a-z-]+\.sh`")
        self.assertNotRegex(reasonable, r"(?<![\w.])/(?:home|usr|Users)/")

    def test_the_bloated_skill_keeps_absolute_bundled_paths_and_no_name(self):
        bloated = (FIXTURES / "bloated-skill.md").read_text()
        self.assertNotIn("name", frontmatter(bloated))
        self.assertRegex(bloated, r"/home/user/")
        self.assertGreater(len(bloated.splitlines()), 500)
        self.assertGreater(len(frontmatter(bloated)["description"]), 1024)

    def test_subagents_use_only_the_fields_cursor_defines(self):
        reasonable = frontmatter((FIXTURES / "reasonable-subagent.md").read_text())
        self.assertLessEqual(set(reasonable), SUBAGENT_KEYS)
        self.assertEqual(reasonable["model"], "inherit")
        self.assertEqual(reasonable["readonly"], "true")
        self.assertIn("description", reasonable)

    def test_the_bloated_subagent_carries_the_claude_leakage_the_scenario_plants(self):
        text = (FIXTURES / "bloated-subagent.md").read_text()
        keys = frontmatter(text)
        self.assertNotIn("description", keys)
        self.assertEqual(keys["model"], "sonnet")
        self.assertIn("tools", keys)

    def test_the_initializer_project_has_manifests_and_no_agent_context_yet(self):
        project = FIXTURES / "project"
        for expected in ("pyproject.toml", "src/myapp/cli.py", "src/myapp/core.py", "tests/test_core.py", ".github/workflows/ci.yml", "README.md"):
            self.assertTrue((project / expected).is_file(), expected)
        for absent in ("AGENTS.md", "CLAUDE.md", ".cursor", ".claude"):
            self.assertFalse((project / absent).exists(), absent)

    def test_hook_scripts_are_executable_free_of_comments_and_named_by_their_config(self):
        scripts = sorted((FIXTURES / "scripts").glob("*.sh"))
        self.assertGreaterEqual(len(scripts), 3)
        for path in scripts:
            lines = path.read_text().splitlines()
            self.assertEqual(lines[0], "#!/bin/bash", path.name)
            self.assertFalse([line for line in lines[1:] if line.lstrip().startswith("#")], path.name)
        configs = "".join((FIXTURES / name).read_text() for name in ("bloated-hooks.json", "reasonable-hooks.json"))
        for path in scripts:
            if path.name != "list-manifests.sh":
                self.assertIn(path.name, configs)


class ScenarioTests(unittest.TestCase):
    def test_there_is_one_cursor_variant_per_cursor_scenario(self):
        ids = {re.search(r"\*\*Scenario ID\*\*: (\S+)", path.read_text()).group(1) for path in scenario_files()}
        self.assertEqual(ids, CURSOR_SCENARIO_IDS)
        self.assertEqual(len(scenario_files()), len(CURSOR_SCENARIO_IDS))

    def test_each_variant_names_an_existing_base_scenario_with_the_matching_number(self):
        for path in scenario_files():
            text = path.read_text()
            own = re.search(r"\*\*Scenario ID\*\*: S(\d+)-cursor", text).group(1)
            base = re.search(r"\*\*Base Scenario\*\*: `(\.claude/PRPs/tests/scenarios/[^`]+\.md)`", text)
            self.assertIsNotNone(base, path.name)
            base_text = (ROOT / base.group(1)).read_text()
            self.assertIn(f"**Scenario ID**: S{own}\n", base_text, path.name)

    def test_each_variant_names_the_rubric_and_the_procedure_and_they_exist(self):
        for path in scenario_files():
            text = path.read_text()
            for named in (".claude/PRPs/tests/rubric.md", ".claude/PRPs/tests/executed-runs.md"):
                self.assertIn(named, text, path.name)
                self.assertTrue((ROOT / named).is_file(), named)

    def test_each_variant_has_the_sections_a_judge_and_a_gate_read(self):
        for path in scenario_files():
            text = path.read_text()
            for heading in ("Cursor Platform Facts", "Cells", "Pass Criteria", "Severity Mapping"):
                self.assertIsNotNone(section(text, heading), f"{path.name} lacks {heading}")

    def test_no_variant_holds_claude_dialect_or_a_retired_convention(self):
        for path in scenario_files():
            text = path.read_text()
            for dialect, pattern in CLAUDE_DIALECT.items():
                if dialect == "a Claude subagent field":
                    continue
                self.assertIsNone(pattern.search(text), f"{path.name} holds {dialect}")
            for convention, pattern in RETIRED_CONVENTIONS.items():
                self.assertIsNone(pattern.search(text), f"{path.name} requires {convention}")

    def test_severity_labels_appear_only_in_the_severity_mapping(self):
        pattern = re.compile(r"\b(?:AUTO-FAIL|HIGH|MEDIUM|LOW)\b")
        for path in scenario_files():
            text = path.read_text()
            mapping = section(text, "Severity Mapping")
            outside = text.replace(mapping, "")
            self.assertIsNone(pattern.search(outside), f"{path.name} uses a severity label outside its mapping")

    def test_the_severity_mapping_covers_every_label_the_cursor_evaluators_print(self):
        for path in scenario_files():
            mapping = section(path.read_text(), "Severity Mapping")
            for label in SEVERITY_LABELS:
                self.assertRegex(mapping, rf"(?m)^\| {label} \|", f"{path.name} {label}")

    def test_every_fixture_a_scenario_names_exists(self):
        for path in scenario_files():
            for named in re.findall(r"`(\.claude/PRPs/tests/[^`\s=]+)`", path.read_text()):
                if "<" in named or "*" in named:
                    continue
                self.assertTrue((ROOT / named).exists(), f"{path.name} names {named}")

    def test_every_cell_places_fixtures_that_exist_at_a_relative_destination(self):
        for path in scenario_files():
            cells = section(path.read_text(), "Cells")
            for source, destination in re.findall(r"`(\.claude/PRPs/tests/[^`=\s]+)=([^`\s]+)`", cells):
                self.assertTrue((ROOT / source).exists(), f"{path.name} places {source}")
                self.assertFalse(destination.startswith("/"), f"{path.name} {destination}")

    def test_every_cell_is_named_after_its_scenario_and_says_whether_it_can_run(self):
        for path in scenario_files():
            text = path.read_text()
            scenario = re.search(r"\*\*Scenario ID\*\*: (\S+)", text).group(1)
            rows = [row for row in section(text, "Cells").splitlines() if row.startswith(f"| {scenario}-")]
            self.assertTrue(rows, path.name)
            for row in rows:
                self.assertTrue(re.search(r"`\.claude/PRPs/tests/[^`=]+=", row) or "NOT RUN" in row, f"{path.name}: {row}")

    def test_every_fixture_is_used_by_a_scenario(self):
        used = "".join(path.read_text() for path in scenario_files())
        for path in sorted(FIXTURES.rglob("*")):
            if path.is_file() and "project" not in path.relative_to(FIXTURES).parts:
                self.assertIn(path.relative_to(ROOT).as_posix(), used, path.name)
        self.assertIn(".claude/PRPs/tests/fixtures/cursor/project", used)

    def test_the_platform_facts_do_not_drift_between_scenarios_that_judge_the_same_artifacts(self):
        groups = {"customizer": ("S5", "S6", "S7", "S8"), "initializer": ("S1", "S2", "S3", "S4", "S9")}
        for name, numbers in groups.items():
            facts = {n: section((SCENARIOS / f"{self.file_for(n)}").read_text(), "Cursor Platform Facts") for n in numbers}
            self.assertEqual(len(set(facts.values())), 1, f"{name} facts differ")

    def file_for(self, number):
        for path in scenario_files():
            if f"**Scenario ID**: {number}-cursor" in path.read_text():
                return path.name
        self.fail(f"no file for {number}")


def improve_scenario():
    for path in scenario_files():
        if "**Scenario ID**: S7-cursor" in path.read_text():
            return path.read_text()
    raise AssertionError("S7-cursor is missing")


class PlantedViolationTests(unittest.TestCase):
    def scenario(self):
        return improve_scenario()

    def test_the_improve_scenario_plants_violations_for_every_artifact_type(self):
        planted = planted_violations(self.scenario())
        self.assertEqual(set(planted), {"skill", "hook", "rule", "subagent"})
        for kind, ids in planted.items():
            self.assertGreaterEqual(len(ids), 5, kind)
            self.assertEqual(len(ids), len(set(ids)), kind)

    def test_the_rubric_lists_exactly_the_planted_violations_of_the_cursor_improve_scenario(self):
        rubric = (TESTS / "rubric.md").read_text()
        table = {}
        block = re.search(r"Planted violations of scenario S7-cursor.*?\n\n(\|.*?)\n\n", rubric, re.S)
        self.assertIsNotNone(block)
        for kind, ids in re.findall(r"^\| (skill|hook|rule|subagent) \| ([V0-9 ]+) \|$", block.group(1), re.M):
            table[kind] = ids.split()
        self.assertEqual(table, planted_violations(self.scenario()))

    def test_the_reasonable_scenario_inverts_every_planted_type(self):
        for path in scenario_files():
            text = path.read_text()
            if "**Scenario ID**: S8-cursor" in text:
                for kind in ("skill", "hook", "rule", "subagent"):
                    self.assertRegex(text, rf"improve-{kind}")


class GateAndProcedureTests(unittest.TestCase):
    def test_the_cursor_gates_run_the_cursor_variants_with_the_cursor_harness(self):
        for gate in ("cursor-customizer-quality-gate", "cursor-initializer-quality-gate"):
            text = (ROOT / ".claude/skills" / gate / "SKILL.md").read_text()
            self.assertIn("--harness cursor", text, gate)
            self.assertNotIn("NOT RUN: no Cursor harness", text, gate)
            named = re.findall(r"`(\.claude/PRPs/tests/scenarios/cursor/[^`]+\.md)`", text)
            self.assertTrue(named, gate)
            for scenario in named:
                self.assertTrue((ROOT / scenario).is_file(), scenario)

    def test_the_cursor_customizer_gate_runs_s5_to_s8_and_the_initializer_gate_the_rest(self):
        customizer = (ROOT / ".claude/skills/cursor-customizer-quality-gate/SKILL.md").read_text()
        initializer = (ROOT / ".claude/skills/cursor-initializer-quality-gate/SKILL.md").read_text()
        for number in (5, 6, 7, 8):
            self.assertRegex(customizer, rf"S{number}-cursor")
        for number in (1, 2, 3, 4):
            self.assertRegex(initializer, rf"S{number}-cursor")

    def test_the_procedure_records_how_a_cursor_cell_runs_and_what_the_harness_exposes(self):
        text = (TESTS / "executed-runs.md").read_text()
        self.assertIn("## Cursor plugins", text)
        cursor = section(text, "Cursor plugins")
        for needle in ("--harness cursor", "plugins/local", "settingSources", "create-rule", "official Cursor CLI"):
            self.assertIn(needle, cursor)
        self.assertNotIn("Cursor plugins need the Cursor harness, which has its own procedure.", text)

    def test_the_recorded_cursor_run_was_judged_on_the_cursor_scenario(self):
        record = TESTS / "runs/S7-cursor-rule/baseline"
        meta = json.loads((record / "meta.json").read_text())
        self.assertEqual(meta["harness"], "cursor")
        self.assertEqual(meta["permission_denials"], [])
        self.assertEqual(meta["exit_code"], 0)
        self.assertEqual(meta["answers_used"], meta["answers_total"])
        score = json.loads((record / "score.json").read_text())
        self.assertEqual(set(score["dimensions"]), {"D1", "D2", "D3", "D4", "D5"})
        self.assertFalse(score["version_leak"])
        planted = planted_violations(improve_scenario())["rule"]
        expected = {f"S7-cursor.rule.{row}" for row in planted}
        recorded = {item["id"] for item in score["capability"]}
        self.assertLessEqual(expected, recorded)
        self.assertTrue((record / "conversation.txt").is_file())
        self.assertTrue((record / "changes.diff").read_text())

    def test_the_rubric_and_the_judge_know_about_the_platform_facts_block(self):
        self.assertIn("Cursor Platform Facts", (TESTS / "rubric.md").read_text())
        self.assertIn("Cursor Platform Facts", (TESTS / "judge.md").read_text())


if __name__ == "__main__":
    unittest.main()
