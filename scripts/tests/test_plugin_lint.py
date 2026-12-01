import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import plugin_lint  # noqa: E402

CONFIG = {
    "distributions": {
        "alpha": {"root": "plugins/alpha", "platform": "claude-code"},
        "beta": {"root": "plugins/beta", "platform": "cursor"},
        "std": {"root": "skills", "platform": "claude-code"},
    },
    "pending": [],
    "parity": [],
    "template_kinds": {
        "skill-md.md": "skill",
        "subagent-definition.md": "subagent",
        "rule-file.md": "claude-rule",
        "cursor-rule-always.mdc": "cursor-rule",
    },
}

SKILL = """---
name: make
description: "Makes things."
---

# Make

Read `${CLAUDE_SKILL_DIR}/references/guide.md`.
"""

GUIDE = "# Guide\n\n## Usage\n\nText.\n"


class Repo:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.config = copy.deepcopy(CONFIG)
        self.put("plugins/alpha/skills/make/SKILL.md", SKILL)
        self.put("plugins/alpha/skills/make/references/guide.md", GUIDE)

    def put(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def remove(self, rel):
        (self.root / rel).unlink()

    def write_config(self):
        self.put("scripts/plugin_lint.json", json.dumps(self.config))

    def findings(self):
        return plugin_lint.lint(self.root, self.config)

    def codes(self):
        return [(f.code, f.file) for f in self.findings()]

    def close(self):
        self._tmp.cleanup()


class RepoTestCase(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        self.addCleanup(self.repo.close)


class BaselineTests(RepoTestCase):
    def test_a_well_formed_repository_has_no_findings(self):
        self.assertEqual(self.repo.codes(), [])


class PointerFileTests(RepoTestCase):
    def test_skill_dir_pointer_to_a_missing_file_fails(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `${CLAUDE_SKILL_DIR}/references/gone.md`.\n")
        self.assertEqual(self.repo.codes(), [("pointer-dead-file", "plugins/alpha/skills/make/SKILL.md")])

    def test_bare_bundle_path_to_a_missing_file_fails(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nAlso `references/gone.md` and `assets/templates/gone.md`.\n")
        codes = [c for c in self.repo.codes() if c[0] == "pointer-dead-file"]
        self.assertEqual(len(codes), 2)

    def test_bare_bundle_path_to_an_existing_file_passes(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL.replace("${CLAUDE_SKILL_DIR}/", ""))
        self.assertEqual(self.repo.codes(), [])

    def test_markdown_link_resolves_from_the_files_own_directory(self):
        self.repo.put("plugins/alpha/skills/make/references/guide.md", GUIDE + "\nSee [other](other.md).\n")
        self.repo.put("plugins/alpha/skills/make/references/other.md", "# Other\n")
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/other.md`.\n")
        self.assertEqual(self.repo.codes(), [])
        self.repo.remove("plugins/alpha/skills/make/references/other.md")
        self.assertEqual(
            sorted(self.repo.codes()),
            [
                ("pointer-dead-file", "plugins/alpha/skills/make/SKILL.md"),
                ("pointer-dead-file", "plugins/alpha/skills/make/references/guide.md"),
            ],
        )

    def test_agent_pointer_through_the_plugin_root_variable(self):
        self.repo.put("plugins/alpha/agents/checker.md", "---\nname: checker\ndescription: Checks.\n---\n\nUse `${CLAUDE_PLUGIN_ROOT}/skills/make/references/guide.md`.\n")
        self.assertEqual(self.repo.codes(), [])
        self.repo.put("plugins/alpha/agents/checker.md", "---\nname: checker\ndescription: Checks.\n---\n\nUse `${CLAUDE_PLUGIN_ROOT}/skills/make/references/gone.md`.\n")
        self.assertEqual(self.repo.codes(), [("pointer-dead-file", "plugins/alpha/agents/checker.md")])

    def test_cursor_plugin_root_variable_resolves_against_the_cursor_distribution(self):
        self.repo.put("plugins/beta/agents/checker.md", "---\nname: checker\ndescription: Checks.\n---\n\nUse `${CURSOR_PLUGIN_ROOT}/skills/make/references/gone.md`.\n")
        self.assertEqual(self.repo.codes(), [("pointer-dead-file", "plugins/beta/agents/checker.md")])

    def test_pointer_resolving_outside_the_distribution_fails_even_when_the_file_exists(self):
        self.repo.put("notes/outside.md", "# Outside\n")
        self.repo.put("plugins/alpha/skills/make/references/guide.md", GUIDE + "\nSee [outside](../../../../notes/outside.md).\n")
        self.assertEqual(self.repo.codes(), [("pointer-dead-file", "plugins/alpha/skills/make/references/guide.md")])

    def test_tokens_that_are_not_pointers_to_a_file_are_ignored(self):
        text = SKILL + (
            "\nExample path `references/<name>.md` and `${CLAUDE_SKILL_DIR}/references/[topic].md`.\n"
            "Directory `${CLAUDE_SKILL_DIR}/references/` and `references/` hold the files.\n"
            "Link [site](https://example.com/references/x.md) and [mail](mailto:a@b.c).\n"
            "```\nRead `references/inside-a-fence.md`.\n```\n"
        )
        self.repo.put("plugins/alpha/skills/make/SKILL.md", text)
        self.assertEqual(self.repo.codes(), [])

    def test_skill_dir_variable_and_bare_bundle_paths_in_an_agent_are_not_resolved(self):
        self.repo.put(
            "plugins/alpha/agents/checker.md",
            "---\nname: checker\ndescription: Checks.\n---\n\nEvaluated skills use `${CLAUDE_SKILL_DIR}/references/x.md` and `references/y.md`.\n",
        )
        self.assertEqual(self.repo.codes(), [])

    def test_fixtures_are_not_components(self):
        self.repo.put("plugins/alpha/skills/make/assets/fixtures/bad.md", "Read `references/gone.md` per ADR-0001.\n")
        self.repo.put("plugins/alpha/skills/make/assets/fixtures/broken/SKILL.md", "Read `references/gone.md` per ADR-0001.\n")
        self.repo.put("plugins/alpha/skills/make/assets/fixtures/broken/references/orphan.md", "# Orphan\n")
        self.assertEqual(self.repo.codes(), [])


class PointerSectionTests(RepoTestCase):
    def skill_with(self, line):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + f"\n{line}\n")

    def test_section_pointer_to_an_existing_heading_passes(self):
        self.skill_with("See `${CLAUDE_SKILL_DIR}/references/guide.md#usage` and [usage](references/guide.md#usage).")
        self.assertEqual(self.repo.codes(), [])

    def test_section_pointer_to_a_missing_heading_fails_in_code_span_and_link(self):
        self.skill_with("See `references/guide.md#nowhere` and [x](references/guide.md#also-nowhere).")
        self.assertEqual(
            self.repo.codes(),
            [("pointer-dead-section", "plugins/alpha/skills/make/SKILL.md")] * 2,
        )

    def test_same_file_anchor_resolves_against_the_files_own_headings(self):
        self.skill_with("Jump to [the plan](#plan).\n\n## Plan\n")
        self.assertEqual(self.repo.codes(), [])
        self.skill_with("Jump to [the plan](#plans).\n\n## Plan\n")
        self.assertEqual(self.repo.codes(), [("pointer-dead-section", "plugins/alpha/skills/make/SKILL.md")])

    def test_heading_slugs_follow_the_github_rules(self):
        self.repo.put(
            "plugins/alpha/skills/make/references/guide.md",
            "# Guide\n\n## 1. Detect `project` context!\n\n## Self-Verification (Phase 2)\n\n## Plan\n\n## Plan\n",
        )
        self.skill_with(
            "[a](references/guide.md#1-detect-project-context) [b](references/guide.md#self-verification-phase-2) "
            "[c](references/guide.md#plan) [d](references/guide.md#plan-1)"
        )
        self.assertEqual(self.repo.codes(), [])
        self.skill_with("[e](references/guide.md#plan-2) [f](references/guide.md#Detect)")
        self.assertEqual(self.repo.codes(), [("pointer-dead-section", "plugins/alpha/skills/make/SKILL.md")] * 2)

    def test_a_heading_inside_a_fenced_block_is_not_a_section(self):
        self.repo.put("plugins/alpha/skills/make/references/guide.md", "# Guide\n\n```\n## Hidden\n```\n")
        self.skill_with("See [h](references/guide.md#hidden).")
        self.assertEqual(self.repo.codes(), [("pointer-dead-section", "plugins/alpha/skills/make/SKILL.md")])

    def test_a_section_pointer_to_a_missing_file_reports_only_the_file(self):
        self.skill_with("See `references/gone.md#usage`.")
        self.assertEqual(self.repo.codes(), [("pointer-dead-file", "plugins/alpha/skills/make/SKILL.md")])

    def test_anchors_into_non_markdown_files_are_not_checked(self):
        self.repo.put("plugins/alpha/skills/make/assets/templates/page.html", "<h1>x</h1>\n")
        self.skill_with("Use `assets/templates/page.html#top`.")
        self.assertEqual(self.repo.codes(), [])


class UnreferencedTests(RepoTestCase):
    def test_a_reference_the_skill_does_not_point_to_fails(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.assertEqual(self.repo.codes(), [("unreferenced-component", "plugins/alpha/skills/make/references/extra.md")])

    def test_a_template_the_skill_does_not_point_to_fails(self):
        self.repo.put("plugins/alpha/skills/make/assets/templates/out.md", "# Out\n")
        self.assertEqual(self.repo.codes(), [("unreferenced-component", "plugins/alpha/skills/make/assets/templates/out.md")])

    def test_a_template_the_skill_points_to_passes(self):
        self.repo.put("plugins/alpha/skills/make/assets/templates/out.md", "# Out\n")
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nFill `assets/templates/out.md`.\n")
        self.assertEqual(self.repo.codes(), [])

    def test_a_reference_pointed_to_by_an_agent_passes(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.repo.put(
            "plugins/alpha/agents/checker.md",
            "---\nname: checker\ndescription: Checks.\n---\n\nLoad `${CLAUDE_PLUGIN_ROOT}/skills/make/references/extra.md`.\n",
        )
        self.assertEqual(self.repo.codes(), [])

    def test_a_pointer_from_a_sibling_reference_does_not_count(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.repo.put("plugins/alpha/skills/make/references/guide.md", GUIDE + "\nSee [extra](extra.md).\n")
        self.assertEqual(self.repo.codes(), [("unreferenced-component", "plugins/alpha/skills/make/references/extra.md")])

    def test_a_pointer_from_another_skill_does_not_count(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.repo.put("plugins/alpha/skills/other/SKILL.md", "---\nname: other\ndescription: Other.\n---\n\n[extra](../make/references/extra.md)\n")
        self.assertEqual(self.repo.codes(), [("unreferenced-component", "plugins/alpha/skills/make/references/extra.md")])

    def test_an_agent_in_another_distribution_does_not_count(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.repo.put(
            "plugins/beta/agents/checker.md",
            "---\nname: checker\ndescription: Checks.\n---\n\nLoad `${CURSOR_PLUGIN_ROOT}/../alpha/skills/make/references/extra.md`.\n",
        )
        self.assertIn(("unreferenced-component", "plugins/alpha/skills/make/references/extra.md"), self.repo.codes())

    def test_a_section_pointer_counts_as_pointing_to_the_file(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n\n## Part\n")
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nSee `references/extra.md#part`.\n")
        self.assertEqual(self.repo.codes(), [])

    def test_unreferenced_files_in_a_pending_distribution_are_warnings(self):
        self.repo.put("plugins/alpha/skills/make/references/extra.md", "# Extra\n")
        self.repo.config["pending"] = ["alpha"]
        self.assertEqual([f.severity for f in self.repo.findings()], ["warning"])


class RepositoryOnlyNameTests(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.repo.put("docs/claude-code/skills.md", "# Skills\n")
        self.repo.put("docs/adr/0001-first.md", "# First\n")
        self.repo.put("docs/README.md", "# Docs\n")
        self.repo.put("wiki/knowledge/page.md", "# Page\n")
        self.repo.put("wiki/Welcome.md", "# Welcome\n")
        self.repo.put(".claude/skills/wiki-lint/SKILL.md", "# Wiki lint\n")

    def flag(self, line, rel="plugins/alpha/skills/make/references/guide.md"):
        self.repo.put(rel, GUIDE + f"\n{line}\n")
        return [c for c in self.repo.codes() if c[0] == "repository-only-name"]

    def test_a_path_into_the_docs_corpus_fails(self):
        self.assertEqual(self.flag("Source: `docs/claude-code/skills.md`."), [("repository-only-name", "plugins/alpha/skills/make/references/guide.md")])

    def test_a_relative_path_into_the_docs_corpus_fails(self):
        self.assertEqual(len(self.flag("See [skills](../../../../docs/adr/0001-first.md).")), 1)

    def test_a_docs_path_that_the_repository_does_not_have_is_a_project_example(self):
        self.assertEqual(self.flag("Put notes in `docs/TESTING.md` or `docs/` or `src/docs/adr/x.md`."), [])

    def test_a_file_at_the_top_of_a_corpus_root_fails_too(self):
        self.assertEqual(len(self.flag("Read `docs/README.md` and `wiki/Welcome.md`.")), 2)

    def test_an_adr_identifier_fails(self):
        self.assertEqual(len(self.flag("Decided in ADR-0007.")), 1)

    def test_prose_that_is_not_an_adr_identifier_passes(self):
        self.assertEqual(self.flag("Write an ADR when the decision is hard to reverse; BADR-1 is not one."), [])

    def test_a_wiki_path_fails(self):
        self.assertEqual(len(self.flag("Background in `wiki/knowledge/page.md`.")), 1)

    def test_a_wiki_path_the_repository_does_not_have_passes(self):
        self.assertEqual(self.flag("Publish to `wiki/Home.md`."), [])

    def test_a_maintainer_meta_skill_path_or_command_fails(self):
        self.assertEqual(len(self.flag("Run `.claude/skills/wiki-lint/SKILL.md` or /wiki-lint.")), 2)

    def test_a_project_skill_path_that_is_not_a_repository_meta_skill_passes(self):
        self.assertEqual(self.flag("Skills live in `.claude/skills/my-skill/SKILL.md`; run /my-skill or /review."), [])

    def test_the_docs_corpus_phrase_fails_case_insensitively(self):
        self.assertEqual(len(self.flag("Grounded in the Docs Corpus and the documentation corpus.")), 2)

    def test_the_check_covers_skills_agents_and_templates_including_frontmatter(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL.replace("Makes things.", "Makes things from the docs corpus."))
        self.repo.put("plugins/alpha/agents/checker.md", "---\nname: checker\ndescription: Checks.\n---\n\nSee ADR-0002.\n")
        self.repo.put("plugins/alpha/skills/make/assets/templates/out.md", "<!-- from `wiki/knowledge/page.md` -->\n")
        self.repo.put("plugins/alpha/skills/make/references/guide.md", GUIDE + "\nSee `assets/templates/out.md`.\n")
        flagged = sorted(f for _, f in [c for c in self.repo.codes() if c[0] == "repository-only-name"])
        self.assertEqual(
            flagged,
            [
                "plugins/alpha/agents/checker.md",
                "plugins/alpha/skills/make/SKILL.md",
                "plugins/alpha/skills/make/assets/templates/out.md",
            ],
        )

    def test_files_outside_the_components_are_not_scanned(self):
        self.repo.put("plugins/alpha/README.md", "Built from `docs/claude-code/skills.md` per ADR-0001.\n")
        self.assertEqual(self.repo.codes(), [])

    def test_the_finding_names_the_line_and_what_was_found(self):
        self.repo.put("plugins/alpha/skills/make/references/guide.md", GUIDE + "\nDecided in ADR-0007.\n")
        finding = next(f for f in self.repo.findings() if f.code == "repository-only-name")
        self.assertEqual(finding.line, 7)
        self.assertIn("ADR-0007", finding.message)


class ParityTests(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.repo.config["parity"] = [{"under": ["plugins/alpha/skills/*/references", "skills/*/references"], "names": ["guide.md"]}]
        self.add_skill("plugins/alpha/skills/fix")
        self.add_skill("skills/make")

    def add_skill(self, directory, guide=GUIDE):
        name = directory.rsplit("/", 1)[1]
        self.repo.put(f"{directory}/SKILL.md", f"---\nname: {name}\ndescription: Does {name}.\n---\n\nRead `references/guide.md`.\n")
        self.repo.put(f"{directory}/references/guide.md", guide)

    def test_identical_copies_pass(self):
        self.assertEqual(self.repo.codes(), [])

    def test_the_odd_copy_out_is_the_one_reported(self):
        self.repo.put("plugins/alpha/skills/fix/references/guide.md", GUIDE + "extra\n")
        findings = self.repo.findings()
        self.assertEqual([(f.code, f.file, f.distribution) for f in findings], [("parity-diverged", "plugins/alpha/skills/fix/references/guide.md", "alpha")])
        self.assertIn("plugins/alpha/skills/make/references/guide.md", findings[0].message)

    def test_a_single_trailing_byte_is_a_divergence(self):
        self.repo.put("skills/make/references/guide.md", GUIDE.rstrip("\n"))
        self.assertEqual([c for c in self.repo.codes() if c[0] == "parity-diverged"], [("parity-diverged", "skills/make/references/guide.md")])

    def test_with_no_majority_the_first_copy_is_the_baseline(self):
        self.repo.remove("skills/make/references/guide.md")
        self.repo.remove("skills/make/SKILL.md")
        self.repo.put("plugins/alpha/skills/fix/references/guide.md", GUIDE + "extra\n")
        self.assertEqual(self.repo.codes(), [("parity-diverged", "plugins/alpha/skills/make/references/guide.md")])

    def test_a_diverged_copy_is_attributed_to_its_own_distribution(self):
        self.repo.put("skills/make/references/guide.md", GUIDE + "extra\n")
        self.repo.config["pending"] = ["std"]
        self.assertEqual([(f.distribution, f.severity) for f in self.repo.findings()], [("std", "warning")])
        self.repo.config["pending"] = ["alpha"]
        self.assertEqual([(f.distribution, f.severity) for f in self.repo.findings()], [("std", "error")])

    def test_files_outside_the_declared_names_may_differ(self):
        self.repo.put("plugins/alpha/skills/fix/references/other.md", "# One\n")
        self.repo.put("skills/make/references/other.md", "# Two\n")
        self.repo.put("plugins/alpha/skills/fix/SKILL.md", "---\nname: fix\ndescription: Does fix.\n---\n\nRead `references/guide.md` and `references/other.md`.\n")
        self.repo.put("skills/make/SKILL.md", "---\nname: make\ndescription: Does make.\n---\n\nRead `references/guide.md` and `references/other.md`.\n")
        self.assertEqual(self.repo.codes(), [])

    def test_a_family_with_a_single_copy_passes(self):
        self.repo.remove("plugins/alpha/skills/fix/references/guide.md")
        self.repo.remove("plugins/alpha/skills/fix/SKILL.md")
        self.repo.remove("skills/make/references/guide.md")
        self.repo.remove("skills/make/SKILL.md")
        self.assertEqual(self.repo.codes(), [])

    def test_a_declared_name_that_matches_no_file_fails_even_for_a_pending_distribution(self):
        self.repo.config["parity"].append({"under": ["plugins/alpha/skills/*/references"], "names": ["ghost.md"]})
        self.repo.config["pending"] = ["alpha", "beta", "std"]
        findings = self.repo.findings()
        self.assertEqual([(f.code, f.file, f.severity) for f in findings], [("parity-family-empty", "scripts/plugin_lint.json", "error")])
        self.assertIn("ghost.md", findings[0].message)

    def test_templates_can_belong_to_a_family(self):
        self.repo.config["parity"] = [{"under": ["plugins/alpha/skills/*/assets/templates"], "names": ["out.md"]}]
        for skill in ("make", "fix"):
            self.repo.put(f"plugins/alpha/skills/{skill}/assets/templates/out.md", f"# {skill}\n")
            self.repo.put(f"plugins/alpha/skills/{skill}/SKILL.md", f"---\nname: {skill}\ndescription: Does {skill}.\n---\n\nRead `references/guide.md` and `assets/templates/out.md`.\n")
        self.assertEqual(self.repo.codes(), [("parity-diverged", "plugins/alpha/skills/make/assets/templates/out.md")])


class FrontmatterTestCase(RepoTestCase):
    SKILL_PATH = "plugins/alpha/skills/make/SKILL.md"

    def skill(self, frontmatter, path=None):
        self.repo.put(path or self.SKILL_PATH, f"---\n{frontmatter}\n---\n\nRead `references/guide.md`.\n")

    def frontmatter_findings(self):
        return [f for f in self.repo.findings() if f.code.startswith("frontmatter-")]

    def frontmatter_codes(self):
        return [(f.code, f.file) for f in self.frontmatter_findings()]

    def assertValid(self, frontmatter, path=None):
        self.skill(frontmatter, path)
        self.assertEqual(self.frontmatter_codes(), [])

    def assertRejected(self, frontmatter, code, path=None):
        self.skill(frontmatter, path)
        self.assertEqual(self.frontmatter_codes(), [(code, path or self.SKILL_PATH)])


class SkillFrontmatterTests(FrontmatterTestCase):
    def test_name_and_description_are_enough(self):
        self.assertValid("name: make\ndescription: Makes things.")

    def test_unknown_fields_are_left_to_the_platform(self):
        self.assertValid("name: make\ndescription: Makes things.\nargument-hint: [file]\ncustom-field: yes")

    def test_a_skill_without_frontmatter_fails(self):
        self.repo.put(self.SKILL_PATH, "# Make\n\nRead `references/guide.md`.\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-missing", self.SKILL_PATH)])

    def test_frontmatter_must_open_on_the_first_line(self):
        self.repo.put(self.SKILL_PATH, "\n---\nname: make\ndescription: Makes.\n---\n\nRead `references/guide.md`.\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-missing", self.SKILL_PATH)])

    def test_unclosed_frontmatter_fails(self):
        self.repo.put(self.SKILL_PATH, "---\nname: make\ndescription: Makes.\n\nRead `references/guide.md`.\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-unparseable", self.SKILL_PATH)])

    def test_name_must_match_the_skill_directory(self):
        self.assertRejected("name: build\ndescription: Makes things.", "frontmatter-field")

    def test_name_must_be_lowercase_words_joined_by_hyphens(self):
        for bad in ("Make", "make_it", "make--it", "-make", "make-", "a" * 65):
            with self.subTest(name=bad):
                self.assertRejected(f"name: {bad}\ndescription: Makes things.", "frontmatter-field")

    def test_name_and_description_are_required(self):
        self.assertRejected("description: Makes things.", "frontmatter-field")
        self.assertRejected("name: make", "frontmatter-field")
        self.assertRejected('name: make\ndescription: ""', "frontmatter-field")
        self.assertRejected("name: make\ndescription:", "frontmatter-field")

    def test_description_must_be_text(self):
        self.assertRejected("name: make\ndescription: [a, b]", "frontmatter-field")

    def test_an_unquoted_colon_in_a_plain_value_is_a_yaml_error(self):
        self.skill("name: make\ndescription: Use when: the user asks")
        findings = self.frontmatter_findings()
        self.assertEqual([(f.code, f.line) for f in findings], [("frontmatter-unparseable", 3)])

    def test_quoted_values_may_contain_colons_and_quotes(self):
        self.assertValid('name: make\ndescription: "Use when: the user says \\"make\\"."')
        self.assertValid("name: make\ndescription: 'Use when: it''s asked.'")

    def test_unterminated_quotes_fail(self):
        self.assertRejected('name: make\ndescription: "Makes things.', "frontmatter-unparseable")
        self.assertRejected("name: make\ndescription: 'Makes things.", "frontmatter-unparseable")

    def test_text_after_a_closing_quote_fails(self):
        self.assertRejected('name: make\ndescription: "Makes things." and more', "frontmatter-unparseable")

    def test_a_line_that_is_not_a_key_fails(self):
        self.assertRejected("name: make\ndescription:Makes things.", "frontmatter-unparseable")

    def test_reserved_indicators_cannot_start_a_plain_value(self):
        for start in ("@make", "`make`", "*make", "&make", "!make", "%make"):
            with self.subTest(start=start):
                self.assertRejected(f"name: make\ndescription: {start}", "frontmatter-unparseable")

    def test_unbalanced_flow_brackets_fail(self):
        self.assertRejected("name: make\ndescription: Makes.\ntools: [Read, Grep", "frontmatter-unparseable")

    def test_block_scalars_and_wrapped_values_are_valid(self):
        self.assertValid("name: make\ndescription: >\n  Makes things.\n  Use when making.")
        self.assertValid('name: make\ndescription: "Makes things\n  across two lines."')
        self.assertValid("name: make\ndescription: Makes things\n  across two lines.")

    def test_trailing_comments_are_ignored(self):
        self.assertValid("name: make # the skill\ndescription: Makes things. # why")

    def test_windows_line_endings_are_accepted(self):
        self.repo.put(self.SKILL_PATH, "---\r\nname: make\r\ndescription: Makes.\r\n---\r\n\r\nRead `references/guide.md`.\r\n")
        self.assertEqual(self.frontmatter_codes(), [])

    def test_a_cursor_skill_is_held_to_the_same_name_rules(self):
        path = "plugins/beta/skills/make/SKILL.md"
        self.repo.put("plugins/beta/skills/make/references/guide.md", GUIDE)
        self.assertValid("name: make\ndescription: Makes things.", path)
        self.assertRejected("name: other\ndescription: Makes things.", "frontmatter-field", path)

    def test_a_standalone_skill_is_checked_too(self):
        path = "skills/make/SKILL.md"
        self.repo.put("skills/make/references/guide.md", GUIDE)
        self.assertRejected("name: make", "frontmatter-field", path)


class AgentFrontmatterTests(FrontmatterTestCase):
    CLAUDE_AGENT = "plugins/alpha/agents/checker.md"
    CURSOR_AGENT = "plugins/beta/agents/checker.md"

    def agent(self, path, frontmatter):
        self.repo.put(path, f"---\n{frontmatter}\n---\n\nBody.\n")

    def test_a_claude_agent_with_the_usual_fields_passes(self):
        self.agent(self.CLAUDE_AGENT, "name: checker\ndescription: Checks things.\ntools: Read, Grep\nmodel: sonnet\nmaxTurns: 15")
        self.assertEqual(self.frontmatter_codes(), [])

    def test_a_claude_agent_with_only_name_and_description_passes(self):
        self.agent(self.CLAUDE_AGENT, "name: checker\ndescription: Checks things.")
        self.assertEqual(self.frontmatter_codes(), [])

    def test_tools_may_be_a_list(self):
        self.agent(self.CLAUDE_AGENT, "name: checker\ndescription: Checks things.\ntools:\n  - Read\n  - Grep")
        self.assertEqual(self.frontmatter_codes(), [])
        self.agent(self.CLAUDE_AGENT, "name: checker\ndescription: Checks things.\ntools: [Read, Grep]")
        self.assertEqual(self.frontmatter_codes(), [])

    def test_max_turns_must_be_an_integer(self):
        self.agent(self.CLAUDE_AGENT, "name: checker\ndescription: Checks things.\nmaxTurns: many")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CLAUDE_AGENT)])

    def test_a_claude_agent_needs_a_name_and_a_description(self):
        self.agent(self.CLAUDE_AGENT, "description: Checks things.")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CLAUDE_AGENT)])
        self.agent(self.CLAUDE_AGENT, "name: checker")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CLAUDE_AGENT)])

    def test_an_agent_without_frontmatter_fails(self):
        self.repo.put(self.CLAUDE_AGENT, "Body only.\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-missing", self.CLAUDE_AGENT)])

    def test_a_cursor_agent_may_be_read_only_or_not(self):
        for value in ("true", "false"):
            self.agent(self.CURSOR_AGENT, f"name: checker\ndescription: Checks things.\nmodel: inherit\nreadonly: {value}\nis_background: false")
            self.assertEqual(self.frontmatter_codes(), [])

    def test_cursor_booleans_must_be_true_or_false(self):
        for field in ("readonly", "is_background"):
            for value in ("yes", '"true"', "1", "[true]"):
                with self.subTest(field=field, value=value):
                    self.agent(self.CURSOR_AGENT, f"name: checker\ndescription: Checks things.\n{field}: {value}")
                    self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CURSOR_AGENT)])

    def test_a_cursor_agent_name_follows_the_lowercase_hyphen_rule(self):
        self.agent(self.CURSOR_AGENT, "name: Checker\ndescription: Checks things.")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CURSOR_AGENT)])

    def test_every_problem_in_one_file_is_reported(self):
        self.agent(self.CLAUDE_AGENT, "name: Checker\nmaxTurns: many")
        self.assertEqual(len(self.frontmatter_findings()), 3)


class TemplateFrontmatterTests(FrontmatterTestCase):
    SKILL_TEMPLATE = "plugins/alpha/skills/make/assets/templates/skill-md.md"
    RULE_TEMPLATE = "plugins/alpha/skills/make/assets/templates/rule-file.md"
    CURSOR_RULE = "plugins/beta/skills/make/assets/templates/cursor-rule-always.mdc"

    def template(self, path, text):
        self.repo.put(path, text)
        skill_dir = path.split("/assets/")[0]
        name = skill_dir.rsplit("/", 1)[1]
        self.repo.put(f"{skill_dir}/SKILL.md", f"---\nname: {name}\ndescription: Does {name}.\n---\n\nRead `references/guide.md` and `{path.split(skill_dir + '/')[1]}`.\n")
        self.repo.put(f"{skill_dir}/references/guide.md", GUIDE)

    def test_a_skill_template_with_placeholders_passes(self):
        self.template(self.SKILL_TEMPLATE, '---\nname: [skill-name-kebab-case]\ndescription: "[What it does.]"\n---\n\n# [Title]\n')
        self.assertEqual(self.frontmatter_codes(), [])

    def test_a_skill_template_missing_a_required_field_fails(self):
        self.template(self.SKILL_TEMPLATE, '---\nname: [skill-name]\n---\n\n# [Title]\n')
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.SKILL_TEMPLATE)])

    def test_a_template_whose_kind_needs_frontmatter_but_has_none_fails(self):
        self.template(self.SKILL_TEMPLATE, "# [Title]\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-missing", self.SKILL_TEMPLATE)])

    def test_template_frontmatter_may_follow_a_leading_html_comment(self):
        self.template(self.SKILL_TEMPLATE, '<!-- TEMPLATE\n  guidance\n-->\n---\nname: [skill-name]\ndescription: "[What.]"\n---\n')
        self.assertEqual(self.frontmatter_codes(), [])

    def test_a_template_with_a_real_value_is_checked_against_the_schema(self):
        self.template(self.SKILL_TEMPLATE, '---\nname: make\ndescription: Use when: it breaks\n---\n')
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-unparseable", self.SKILL_TEMPLATE)])

    def test_a_claude_rule_template_needs_paths(self):
        self.template(self.RULE_TEMPLATE, '---\npaths:\n  - "[glob]"\n---\n\n# [Topic]\n')
        self.assertEqual(self.frontmatter_codes(), [])
        self.template(self.RULE_TEMPLATE, "---\ndescription: x\n---\n\n# [Topic]\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.RULE_TEMPLATE)])

    def test_a_cursor_rule_template_checks_alwaysapply_is_a_boolean(self):
        self.template(self.CURSOR_RULE, '---\nalwaysApply: true\ndescription: "[Summary.]"\n---\n\n- [Bullet]\n')
        self.assertEqual(self.frontmatter_codes(), [])
        self.template(self.CURSOR_RULE, '---\nalwaysApply: "true"\ndescription: "[Summary.]"\n---\n')
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-field", self.CURSOR_RULE)])

    def test_a_cursor_rule_template_accepts_globs_as_text_or_list(self):
        for globs in ('globs: ["[PATTERN]", "[PATTERN]"]', "globs: src/**/*.ts", "globs:\n  - src/**/*.ts"):
            with self.subTest(globs=globs):
                self.template(self.CURSOR_RULE, f"---\n{globs}\nalwaysApply: false\n---\n")
                self.assertEqual(self.frontmatter_codes(), [])

    def test_a_template_with_frontmatter_but_no_declared_kind_fails(self):
        path = "plugins/alpha/skills/make/assets/templates/mystery.md"
        self.template(path, "---\nname: x\n---\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-unmapped-template", path)])

    def test_a_template_without_frontmatter_and_without_a_kind_is_left_alone(self):
        self.template("plugins/alpha/skills/make/assets/templates/notes.md", "# Notes\n\n- item\n")
        self.assertEqual(self.frontmatter_codes(), [])

    def test_a_kind_the_platform_has_no_schema_for_fails(self):
        path = "plugins/beta/skills/make/assets/templates/rule-file.md"
        self.template(path, "---\npaths:\n  - x\n---\n")
        self.assertEqual(self.frontmatter_codes(), [("frontmatter-unmapped-template", path)])

    def test_references_are_not_checked_for_frontmatter(self):
        self.repo.put("plugins/alpha/skills/make/references/guide.md", "---\nnot: [valid\n---\n" + GUIDE)
        self.assertEqual(self.frontmatter_codes(), [])


class PendingTests(RepoTestCase):
    def setUp(self):
        super().setUp()
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/gone.md`.\n")

    def test_finding_in_a_pending_distribution_is_a_warning(self):
        self.repo.config["pending"] = ["alpha"]
        findings = self.repo.findings()
        self.assertEqual([(f.code, f.severity, f.distribution) for f in findings], [("pointer-dead-file", "warning", "alpha")])

    def test_finding_in_a_distribution_off_the_list_is_an_error(self):
        findings = self.repo.findings()
        self.assertEqual([(f.code, f.severity, f.distribution) for f in findings], [("pointer-dead-file", "error", "alpha")])

    def test_a_pending_distribution_does_not_hide_another_distributions_error(self):
        self.repo.config["pending"] = ["beta"]
        self.assertEqual([f.severity for f in self.repo.findings()], ["error"])


class CliTests(RepoTestCase):
    def run_cli(self, *extra):
        self.repo.write_config()
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "plugin_lint.py"), "--root", str(self.repo.root), *extra],
            capture_output=True,
            text=True,
        )

    def test_a_clean_repository_exits_zero(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0)
        self.assertIn("0 error(s), 0 warning(s)", result.stdout)

    def test_an_error_exits_one_and_is_printed(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/gone.md`.\n")
        result = self.run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("ERROR", result.stdout)
        self.assertIn("pointer-dead-file", result.stdout)

    def test_warnings_alone_are_printed_and_exit_zero(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/gone.md`.\n")
        self.repo.config["pending"] = ["alpha"]
        result = self.run_cli()
        self.assertEqual(result.returncode, 0)
        self.assertIn("WARNING", result.stdout)
        self.assertIn("0 error(s), 1 warning(s)", result.stdout)

    def test_pending_option_overrides_the_configured_list(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/gone.md`.\n")
        self.repo.config["pending"] = ["alpha"]
        self.assertEqual(self.run_cli().returncode, 0)
        self.assertEqual(self.run_cli("--pending", "").returncode, 1)
        self.assertEqual(self.run_cli("--pending", "alpha,beta").returncode, 0)

    def test_lint_reads_the_repository_configuration_when_none_is_passed(self):
        self.repo.put("plugins/alpha/skills/make/SKILL.md", SKILL + "\nRead `references/gone.md`.\n")
        self.repo.config["pending"] = ["alpha"]
        self.repo.write_config()
        self.assertEqual([f.severity for f in plugin_lint.lint(self.repo.root)], ["warning"])
        self.repo.config["pending"] = []
        self.repo.write_config()
        self.assertEqual([f.severity for f in plugin_lint.lint(self.repo.root)], ["error"])

    def test_missing_config_exits_with_a_message(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "plugin_lint.py"), "--root", str(self.repo.root)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("plugin_lint.json", result.stderr)


class RewrittenSkillPairTests(unittest.TestCase):
    SKILL_PAIR_AND_AGENT_PATHS = (
        "plugins/agent-customizer/skills/create-skill/",
        "plugins/agent-customizer/skills/improve-skill/",
        "plugins/agent-customizer/agents/skill-evaluator.md",
        "plugins/agent-customizer/agents/artifact-analyzer.md",
    )

    def test_the_skill_pair_and_its_agents_have_no_lint_findings(self):
        findings = plugin_lint.lint(SCRIPTS.parent)
        self.assertEqual(
            [f.render() for f in findings if f.file.startswith(self.SKILL_PAIR_AND_AGENT_PATHS)],
            [],
        )


class CheckSensitivityTests(unittest.TestCase):
    CHECKS = {
        "_pointer_findings": ("pointer-dead-file", (PointerFileTests, PointerSectionTests)),
        "_unreferenced_findings": ("unreferenced-component", (UnreferencedTests,)),
        "_repository_only_findings": ("repository-only-name", (RepositoryOnlyNameTests,)),
        "_parity_findings": ("parity-diverged", (ParityTests,)),
        "_frontmatter_findings": ("frontmatter-field", (SkillFrontmatterTests, AgentFrontmatterTests, TemplateFrontmatterTests)),
    }

    def suite_passes_with(self, check, stub, test_cases):
        loader = unittest.TestLoader()
        suite = unittest.TestSuite(loader.loadTestsFromTestCase(case) for case in test_cases)
        with mock.patch.object(plugin_lint, check, stub):
            return unittest.TextTestRunner(stream=io.StringIO()).run(suite).wasSuccessful()

    def test_a_check_that_finds_nothing_fails_its_tests(self):
        for check, (_, test_cases) in self.CHECKS.items():
            with self.subTest(check=check):
                self.assertFalse(self.suite_passes_with(check, lambda ws: [], test_cases))

    def test_a_check_that_flags_every_component_fails_its_tests(self):
        for check, (code, test_cases) in self.CHECKS.items():
            flag_everything = lambda ws, code=code: [plugin_lint.Finding(code, c.rel, 1, "stub", c.distribution.name) for c in ws.components]
            with self.subTest(check=check):
                self.assertFalse(self.suite_passes_with(check, flag_everything, test_cases))

    def test_the_real_checks_pass_their_own_tests(self):
        for check, (_, test_cases) in self.CHECKS.items():
            with self.subTest(check=check):
                self.assertTrue(self.suite_passes_with(check, getattr(plugin_lint, check), test_cases))


if __name__ == "__main__":
    unittest.main()
