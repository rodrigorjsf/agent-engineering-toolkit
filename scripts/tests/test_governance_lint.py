"""Behavior tests for scripts/governance_lint.py, driven through lint() and the CLI."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import governance_lint  # noqa: E402

MATRIX = """# Normative Source Matrix

| ID | Path | Governs |
|----|------|---------|
| `rule:real` | `.claude/rules/real.md` | Real rule |
| `instr:ghost` | `.github/instructions/ghost.instructions.md` | Missing file |
"""


class Repo:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.put("docs/adr/0001-old.md", "# Old\n\n**Status**: superseded by ADR-0002 (2026-01-01)\n")
        self.put("docs/adr/0002-new.md", "# New\n\n**Status**: accepted\n")
        self.put("docs/adr/0003-other.md", "# Other\n\n**Status:** superseded (2026-02-01)\n")
        self.put("docs/adr/0004-successor.md", "# Successor\n\n**Status:** accepted\n\n- **ADR-0003 is superseded on intent** by this one.\n")
        self.put(".claude/rules/real.md", "# Real\n")
        self.put("docs/compliance/normative-source-matrix.md", MATRIX.replace(
            "| `instr:ghost` | `.github/instructions/ghost.instructions.md` | Missing file |\n", ""))

    def put(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def codes(self):
        return [(f.code, f.file) for f in governance_lint.lint(self.root)]

    def close(self):
        self._tmp.cleanup()


class SupersededAdrTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_rule_citing_a_superseded_adr_as_authority_fails(self):
        self.repo.put(".claude/rules/x.md", "- Templates may be platform-specific (ADR-0001).\n")
        self.assertEqual(self.repo.codes(), [("superseded-adr", ".claude/rules/x.md")])

    def test_successor_found_from_another_adrs_body(self):
        self.repo.put("plugins/p/ref.md", "The orchestrator does every git call (ADR-0003).\n")
        findings = governance_lint.lint(self.repo.root)
        self.assertEqual([f.code for f in findings], ["superseded-adr"])
        self.assertIn("ADR-0004", findings[0].message)

    def test_mentions_that_name_the_successor_or_the_supersession_pass(self):
        self.repo.put("wiki/knowledge/page.md", "ADR-0001 split the scope; ADR-0002 superseded it.\nSee ADR-0003, now replaced by ADR-0004.\n")
        self.repo.put(".claude/rules/y.md", "Follow ADR-0002 (current).\n")
        self.assertEqual(self.repo.codes(), [])

    def test_history_files_are_not_scanned(self):
        self.repo.put("docs/adr/0005-later.md", "# Later\n\n**Status**: accepted\n\nBuilds on ADR-0001.\n")
        self.repo.put(".claude/PRPs/plans/done.md", "Implements ADR-0001.\n")
        self.repo.put("wiki/knowledge/log.md", "Applied ADR-0001.\n")
        self.repo.put("docs/compliance/reports/audit.md", "Per ADR-0001.\n")
        self.assertEqual(self.repo.codes(), [])


class ReviewRegressionTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_capitalized_superseded_status_is_parsed(self):
        self.repo.put("docs/adr/0006-cap.md", "# Cap\n\n**Status:** Superseded by ADR-0002\n")
        self.repo.put(".claude/rules/z.md", "Per ADR-0006.\n")
        self.assertEqual(self.repo.codes(), [("superseded-adr", ".claude/rules/z.md")])

    def test_unrelated_supersed_word_does_not_exempt_a_stale_citation(self):
        self.repo.put(".claude/rules/z.md", "Templates may be platform-specific (ADR-0001); this supersedes the README note.\n")
        self.assertEqual(self.repo.codes(), [("superseded-adr", ".claude/rules/z.md")])

    def test_adr_whose_status_says_it_supersedes_another_is_not_itself_superseded(self):
        self.repo.put("docs/adr/0008-replacement.md", "# Replacement\n\n**Status**: accepted (2026-11-29). Supersedes the scope rule of [ADR-0001](0001-old.md).\n")
        self.repo.put(".claude/rules/z.md", "Per ADR-0008.\n")
        self.assertEqual(self.repo.codes(), [])

    def test_adr_that_only_mentions_a_supersession_is_not_a_successor(self):
        self.repo.put("docs/adr/0007-mention.md", "# Mention\n\n**Status**: accepted\n\nHistory: ADR-0001 was superseded by ADR-0002.\n")
        self.repo.put(".claude/rules/z.md", "Per ADR-0001 and ADR-0007.\n")
        self.assertEqual(self.repo.codes(), [("superseded-adr", ".claude/rules/z.md")])


MANIFEST = """# Docs Drift Manifest

## Reference File Registry

### create-thing

| Reference File | Source Docs |
|----------------|-------------|
| `references/guide.md` | `docs/a.md` |

## Slice D: other

| Reference file | Source doc |
|----------------|------------|
| `improve-thing/references/rubric.md` | `docs/a.md` |
"""


class DriftManifestTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.repo.put("docs/a.md", "# A\n")
        self.repo.put("plugins/p/skills/create-thing/references/guide.md", "# Guide\n")
        self.repo.put("plugins/p/skills/improve-thing/references/rubric.md", "# Rubric\n")

    def tearDown(self):
        self.repo.close()

    def test_manifest_that_registers_every_reference_passes(self):
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST)
        self.assertEqual(self.repo.codes(), [])

    def test_reference_missing_from_its_manifest_fails(self):
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST)
        self.repo.put("plugins/p/skills/create-thing/references/new.md", "# New\n")
        findings = governance_lint.lint(self.repo.root)
        self.assertEqual([(f.code, f.file) for f in findings], [("manifest-unregistered", "plugins/p/docs-drift-manifest.md")])
        self.assertIn("create-thing/references/new.md", findings[0].message)

    def test_manifest_source_that_does_not_exist_fails(self):
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST.replace("`docs/a.md` |\n\n## Slice", "`docs/gone.md` |\n\n## Slice"))
        findings = governance_lint.lint(self.repo.root)
        self.assertEqual([f.code for f in findings], ["manifest-missing-source"])
        self.assertIn("docs/gone.md", findings[0].message)

    def test_plugin_with_references_but_no_manifest_fails(self):
        self.repo.put("plugins/q/skills/do-thing/references/guide.md", "# Guide\n")
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST)
        self.assertEqual(self.repo.codes(), [("manifest-absent", "plugins/q")])

    def test_exempt_plugin_without_manifest_passes(self):
        self.repo.put("plugins/orchestrate/skills/run/references/procedure.md", "# Procedure\n")
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST)
        self.assertEqual(self.repo.codes(), [])

    def test_relative_row_under_a_non_skill_heading_is_not_misattributed(self):
        text = MANIFEST + "\n## Slice X: notes\n\n| Reference File | Source |\n|---|---|\n| `references/guide.md` | `docs/a.md` |\n"
        self.repo.put("plugins/p/docs-drift-manifest.md", text)
        codes = [f.code for f in governance_lint.lint(self.repo.root)]
        self.assertEqual(codes, ["manifest-no-skill-context"])

    def test_backticked_skill_heading_sets_context(self):
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST.replace("### create-thing", "### `create-thing`"))
        self.assertEqual(self.repo.codes(), [])

    def test_glob_patterns_in_tables_are_not_checked_as_sources(self):
        text = MANIFEST + "\n| Note | Pattern |\n|---|---|\n| scope | `plugins/*/skills/*/references/*.md` |\n"
        self.repo.put("plugins/p/docs-drift-manifest.md", text)
        self.assertEqual(self.repo.codes(), [])

    def test_manifest_row_for_a_deleted_reference_fails(self):
        self.repo.put("plugins/p/docs-drift-manifest.md", MANIFEST)
        (self.repo.root / "plugins/p/skills/improve-thing/references/rubric.md").unlink()
        findings = governance_lint.lint(self.repo.root)
        self.assertEqual([f.code for f in findings], ["manifest-orphan-row"])


class GitIgnoreTests(unittest.TestCase):
    def test_gitignored_files_are_not_scanned(self):
        repo = Repo()
        try:
            subprocess.run(["git", "init", "-q", str(repo.root)], check=True)
            repo.put(".gitignore", "plugins/p/NOTES.md\n")
            repo.put("plugins/p/NOTES.md", "Per ADR-0001.\n")
            repo.put("plugins/p/ref.md", "Per ADR-0001.\n")
            self.assertEqual(repo.codes(), [("superseded-adr", "plugins/p/ref.md")])
        finally:
            repo.close()


class MatrixTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_matrix_rows_pointing_at_existing_files_pass(self):
        self.assertEqual(self.repo.codes(), [])

    def test_matrix_row_pointing_at_a_missing_file_fails(self):
        self.repo.put("docs/compliance/normative-source-matrix.md", MATRIX)
        findings = governance_lint.lint(self.repo.root)
        self.assertEqual([(f.code, f.file) for f in findings], [("matrix-missing-file", "docs/compliance/normative-source-matrix.md")])
        self.assertIn("instr:ghost", findings[0].message)


class CliTests(unittest.TestCase):
    def test_exit_code_reflects_findings(self):
        repo = Repo()
        try:
            run = lambda: subprocess.run([sys.executable, str(SCRIPTS / "governance_lint.py"), "--root", str(repo.root)], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            repo.put(".claude/rules/x.md", "Per ADR-0001.\n")
            bad = run()
            self.assertEqual(bad.returncode, 1)
            self.assertIn("superseded-adr", bad.stdout)
        finally:
            repo.close()


if __name__ == "__main__":
    unittest.main()
