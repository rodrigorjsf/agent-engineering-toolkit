"""Behavior tests for scripts/wiki_lint.py, driven through lint() and the CLI."""

import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

import wiki_lint  # noqa: E402


def page(title, body="", sources="a.md", related="- [[other]]"):
    head = f"# {title}\n\n**Summary**: A page.\n**Sources**: {sources}\n**Last updated**: 2026-11-29\n\n---\n\n"
    return head + body + "\n\n## Related pages\n\n" + related + "\n"


class Repo:
    """A throwaway repo with docs/ and wiki/knowledge/."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "docs").mkdir()
        (self.root / "docs" / "a.md").write_text("# A\n")
        self.wiki = self.root / "wiki" / "knowledge"
        self.wiki.mkdir(parents=True)
        self.write("index.md", "# Wiki Index\n\nTotal pages: **2**\n\n| [[page]] | x |\n| [[other]] | y |\n")
        self.write("log.md", "# Operation Log\n\nUse [[link]] syntax in pages.\n")
        self.write("other.md", page("Other", "See [[page]] (source: a.md).", related="- [[page]]"))

    def write(self, name, text):
        (self.wiki / name).write_text(text)

    def codes(self):
        return sorted({f.code for f in wiki_lint.lint(self.wiki, self.root)})

    def errors(self):
        return [f for f in wiki_lint.lint(self.wiki, self.root) if f.severity == "error"]

    def close(self):
        self._tmp.cleanup()


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_dangling_link_is_an_error(self):
        self.repo.write("page.md", page("Page", "See [[missing-page]] (source: a.md).", related="- [[other]]"))
        errors = self.repo.errors()
        self.assertEqual([f.code for f in errors], ["dangling-link"])
        self.assertEqual(errors[0].file, "page.md")
        self.assertIn("missing-page", errors[0].message)

    def test_legitimate_link_forms_pass(self):
        body = textwrap.dedent(
            """\
            Alias [[other|the other page]] (source: a.md).

            | Col | Link |
            |-----|------|
            | x | [[other\\|escaped in a table]] |

            Anchor [[other#related-pages|section]] and self [[#related-pages]].

            ```
            [[not-a-link-inside-a-fence]]
            ```
            """
        )
        self.repo.write("page.md", page("Page", body, related="- [[other]]"))
        self.assertEqual(self.repo.errors(), [])

    def test_log_examples_are_not_checked(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md).", related="- [[other]]"))
        self.assertNotIn("dangling-link", self.repo.codes())


class FormatAndIndexTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()

    def tearDown(self):
        self.repo.close()

    def test_well_formed_indexed_page_passes(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md).", related="- [[other]]"))
        self.assertEqual(self.repo.errors(), [])

    def test_missing_frontmatter_field_is_an_error(self):
        broken = page("Page", "Text (source: a.md).").replace("**Last updated**: 2026-11-29\n", "")
        self.repo.write("page.md", broken)
        self.assertEqual([f.code for f in self.repo.errors()], ["format"])

    def test_missing_related_pages_is_an_error(self):
        broken = page("Page", "Text (source: a.md).").split("## Related pages")[0]
        self.repo.write("page.md", broken)
        self.assertEqual([f.code for f in self.repo.errors()], ["format"])

    def test_page_absent_from_index_is_an_error(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md)."))
        self.repo.write("extra.md", page("Extra", "Text (source: a.md)."))
        errors = self.repo.errors()
        self.assertIn(("not-in-index", "extra.md"), [(f.code, f.file) for f in errors])
        self.assertNotIn(("not-in-index", "page.md"), [(f.code, f.file) for f in errors])

    def test_wrong_page_count_is_an_error(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md)."))
        index = (self.repo.wiki / "index.md").read_text().replace("**2**", "**3**")
        self.repo.write("index.md", index)
        self.assertEqual([f.code for f in self.repo.errors()], ["index-count"])


class CitationAndAnchorTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        (self.repo.root / "docs" / "b.md").write_text("# B\n")
        (self.repo.root / "CONTEXT.md").write_text("# Glossary\n")

    def tearDown(self):
        self.repo.close()

    def test_citation_forms_that_resolve_pass(self):
        body = (
            "One (source: a.md). Two (sources: a.md, docs/b.md). "
            "Line ref (source: b.md:161). Root file (source: CONTEXT.md). "
            "URL (source: https://example.com/x.md)."
        )
        self.repo.write("page.md", page("Page", body, sources="a.md, b.md, CONTEXT.md"))
        self.assertEqual(self.repo.errors(), [])
        self.assertNotIn("source-drift", self.repo.codes())

    def test_citation_of_a_file_that_does_not_exist_is_an_error(self):
        self.repo.write("page.md", page("Page", "Claim (source: ghost.md).", sources="a.md, ghost.md"))
        self.assertEqual([f.code for f in self.repo.errors()], ["missing-source"])

    def test_cited_but_unlisted_source_is_a_warning(self):
        self.repo.write("page.md", page("Page", "Claim (source: b.md).", sources="a.md"))
        warnings = [f for f in wiki_lint.lint(self.repo.wiki, self.repo.root) if f.severity == "warning"]
        self.assertEqual([f.code for f in warnings], ["source-drift"])
        self.assertEqual(self.repo.errors(), [])

    def test_anchor_to_a_missing_heading_is_an_error(self):
        self.repo.write("page.md", page("Page", "See [[other#no-such-heading|x]] (source: a.md)."))
        self.assertEqual([f.code for f in self.repo.errors()], ["dangling-anchor"])

    def test_page_nothing_links_to_is_an_orphan_warning(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md)."))
        self.repo.write("other.md", page("Other", "No links (source: a.md).", related="- [[index]]"))
        warnings = [(f.code, f.file) for f in wiki_lint.lint(self.repo.wiki, self.repo.root) if f.severity == "warning"]
        self.assertIn(("orphan", "page.md"), warnings)
        self.assertNotIn(("orphan", "other.md"), warnings)


class ReviewRegressionTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repo()
        (self.repo.root / "docs" / "sub").mkdir()
        (self.repo.root / "docs" / "sub" / "README.md").write_text("# R\n")

    def tearDown(self):
        self.repo.close()

    def test_path_qualified_citation_must_exist_at_that_path(self):
        self.repo.write("page.md", page("Page", "Claim (source: docs/gone/README.md).", sources="docs/gone/README.md"))
        self.assertEqual([f.code for f in self.repo.errors()], ["missing-source"])

    def test_source_drift_uses_exact_names(self):
        (self.repo.root / "docs" / "rules.md").write_text("# R\n")
        self.repo.write("page.md", page("Page", "Claim (source: rules.md).", sources="cursor-rules.md, a.md"))
        warnings = [f.code for f in wiki_lint.lint(self.repo.wiki, self.repo.root) if f.severity == "warning"]
        self.assertIn("source-drift", warnings)

    def test_anchor_to_a_repeated_heading_resolves(self):
        body = "## Examples\n\nOne.\n\n## Examples\n\nTwo (source: a.md)."
        self.repo.write("other.md", page("Other", body, related="- [[page]]"))
        self.repo.write("page.md", page("Page", "See [[other#examples-1|second]] (source: a.md)."))
        self.assertEqual(self.repo.errors(), [])

    def test_missing_separator_after_frontmatter_is_an_error(self):
        self.repo.write("page.md", page("Page", "Text (source: a.md).").replace("\n---\n", "\n", 1))
        self.assertEqual([f.code for f in self.repo.errors()], ["format"])


class CliTests(unittest.TestCase):
    def test_exit_code_reflects_errors(self):
        repo = Repo()
        try:
            repo.write("page.md", page("Page", "Text (source: a.md).", related="- [[other]]"))
            ok = subprocess.run([sys.executable, str(SCRIPTS / "wiki_lint.py"), "--root", str(repo.root)], capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            repo.write("page.md", page("Page", "[[nope]] (source: a.md).", related="- [[other]]"))
            bad = subprocess.run([sys.executable, str(SCRIPTS / "wiki_lint.py"), "--root", str(repo.root)], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("dangling-link", bad.stdout)
        finally:
            repo.close()


if __name__ == "__main__":
    unittest.main()
