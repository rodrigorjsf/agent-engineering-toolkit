import os
import re
import unittest
from pathlib import Path

ROOT = Path(os.environ.get("CORPUS_ROOT", Path(__file__).resolve().parents[2]))
TESTS = ROOT / ".claude/PRPs/tests"
SCENARIOS = sorted(path for path in (TESTS / "scenarios").glob("*.md") if not path.name.startswith("orchestrate-"))
FIXTURES = sorted(path for path in (TESTS / "fixtures").rglob("*") if path.is_file())

ANSWER_KEY_LABELS = re.compile(r"VIOLATION|PLANTED|\[STALE")
RETIRED_CONVENTIONS = {
    "a tag or behaviour block": re.compile(r"<(?:TRIGGER|BEHAVIOUR|HARD_RULES|PROCESS|PHASE)\b|semantic tag", re.I),
    "a self-validation phase": re.compile(r"self-validation|validation loop|validation-criteria", re.I),
    "a hard line, turn or instruction limit": re.compile(r"15–40|10–30|≤ ?50 lines|≤ ?500 lines|maxTurns|auto-fail|hard limit", re.I),
    "a severity class tied to automatic failure": re.compile(r"\b(?:CRITICAL|MAJOR|MEDIUM)\b"),
    "a required source attribution": re.compile(r"Source:|evidence citation", re.I),
    "option cards or token estimates": re.compile(r"3-option|options? A/B|token impact", re.I),
    "a required plugin model": re.compile(r"model: sonnet"),
    "an inline-analysis ban applied to user artifacts": re.compile(r"artifact-analyzer"),
    "the retired scoring sheet": re.compile(r"evaluation-template|5-dimension", re.I),
}
PLANTED_ROW = re.compile(r"^\| (V\d+) \|", re.M)
ARTIFACT_SECTION = re.compile(r"^### (skill|hook|rule|subagent) ", re.M)


def planted_violations(text):
    found = {}
    sections = list(ARTIFACT_SECTION.finditer(text))
    for index, section in enumerate(sections):
        end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
        found[section.group(1)] = PLANTED_ROW.findall(text[section.end():end])
    return found


class FixtureTests(unittest.TestCase):
    def test_fixtures_hold_no_answer_key_label(self):
        self.assertTrue(FIXTURES)
        for path in FIXTURES:
            self.assertIsNone(ANSWER_KEY_LABELS.search(path.read_text()), path.name)


class ScenarioTests(unittest.TestCase):
    def test_no_scenario_encodes_a_retired_convention(self):
        self.assertTrue(SCENARIOS)
        for path in SCENARIOS:
            text = path.read_text()
            for convention, pattern in RETIRED_CONVENTIONS.items():
                self.assertIsNone(pattern.search(text), f"{path.name} still requires {convention}")

    def test_every_scenario_names_the_rubric_and_the_procedure_and_they_exist(self):
        for path in SCENARIOS:
            text = path.read_text()
            for named in (".claude/PRPs/tests/rubric.md", ".claude/PRPs/tests/executed-runs.md"):
                self.assertIn(named, text, path.name)
                self.assertTrue((ROOT / named).is_file(), named)

    def test_scenario_ids_are_unique(self):
        ids = [re.search(r"\*\*Scenario ID\*\*: (\S+)", path.read_text()).group(1) for path in SCENARIOS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_path_a_scenario_or_the_procedure_names_exists(self):
        for path in [*SCENARIOS, TESTS / "executed-runs.md", TESTS / "rubric.md", TESTS / "judge.md"]:
            for named in re.findall(r"`(\.claude/PRPs/tests/[^`\s]+)`", path.read_text()):
                if "<" in named or "*" in named:
                    continue
                self.assertTrue((ROOT / named).exists(), f"{path.name} names {named}")


class RubricTests(unittest.TestCase):
    def rubric_ids(self):
        text = (TESTS / "rubric.md").read_text()
        block = re.search(r"Planted violations of scenario S7, .*?\n\n(\|.*?)\n\n", text, re.S)
        table = {}
        for kind, ids in re.findall(r"^\| (skill|hook|rule|subagent) \| ([V0-9 ]+) \|$", block.group(1), re.M):
            table[kind] = ids.split()
        return table

    def test_the_rubric_lists_exactly_the_planted_violations_of_the_improve_scenario(self):
        scenario = (TESTS / "scenarios/improve-bloated-artifact.md").read_text()
        self.assertEqual(self.rubric_ids(), planted_violations(scenario))

    def test_the_rubric_marks_capability_preservation_items(self):
        text = (TESTS / "rubric.md").read_text()
        self.assertIn("Capability-preservation items", text)
        self.assertIn("Planted-violation recall", text)
        self.assertIn("Scenario pass criterion", text)


class GateTests(unittest.TestCase):
    GATES = ("quality-gate", "agent-customizer-quality-gate", "cursor-customizer-quality-gate", "cursor-initializer-quality-gate")

    def test_every_gate_runs_its_scenarios_with_the_procedure_instead_of_a_dry_run(self):
        for gate in self.GATES:
            directory = ROOT / ".claude/skills" / gate
            text = (directory / "SKILL.md").read_text()
            self.assertIn(".claude/PRPs/tests/executed-runs.md", text, gate)
            self.assertFalse(list(directory.rglob("scenario-evaluator*")), gate)
            self.assertNotRegex(text, r"(?i)structural(?:ly)? (?:dry|capable)|trace[sd]? through", gate)

    def test_every_scenario_a_gate_names_exists_and_is_scored_by_the_rubric(self):
        for gate in self.GATES:
            text = (ROOT / ".claude/skills" / gate / "SKILL.md").read_text()
            named = re.findall(r"`(\.claude/PRPs/tests/scenarios/[^`]+\.md)`", text)
            self.assertTrue(named, gate)
            for scenario in named:
                self.assertIn(".claude/PRPs/tests/rubric.md", (ROOT / scenario).read_text(), scenario)


class JudgeTests(unittest.TestCase):
    def test_the_judge_is_an_opus_agent_that_never_sees_the_version(self):
        text = (TESTS / "judge.md").read_text()
        self.assertIn("Model: Opus", text)
        self.assertIn("which version", text)
        self.assertIn("Blindness", text)


if __name__ == "__main__":
    unittest.main()
