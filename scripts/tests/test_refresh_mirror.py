"""Behavior tests for scripts/refresh_mirror.py transform() (offline; fetch is not tested)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import refresh_mirror  # noqa: E402

OLD = """# Hooks reference

> Source: https://code.claude.com/docs/en/hooks.md — mirrored 2026-10-11 (previous capture ~2026-05-01).
> Mirror note: upstream split this page.

> Reference for hook events.

Old body line.
"""

CLAUDE_FETCH = """> ## Documentation Index
> Fetch the complete documentation index at: https://code.claude.com/docs/llms.txt

# Hooks reference

> Reference for hook events.

New body line.
"""

CURSOR_FETCH = """# Rules

New rules body.

## Related

- [Rules help](https://cursor.com/help/customization/rules.md)


---

## Sitemap

[Overview of all docs pages](/llms.txt)
"""


class TransformTests(unittest.TestCase):
    def test_header_is_kept_and_redated_and_body_replaced(self):
        text, warnings = refresh_mirror.transform(OLD, CLAUDE_FETCH, "https://code.claude.com/docs/en/hooks.md", "2026-11-29")
        self.assertEqual(
            text,
            "# Hooks reference\n\n"
            "> Source: https://code.claude.com/docs/en/hooks.md — mirrored 2026-11-29 (previous captures 2026-10-11, ~2026-05-01).\n"
            "> Mirror note: upstream split this page.\n\n"
            "> Reference for hook events.\n\n"
            "New body line.\n",
        )
        self.assertEqual(warnings, [])

    def test_cursor_sitemap_footer_is_stripped(self):
        old = "# Rules\n\n> Source: https://cursor.com/docs/rules — mirrored 2026-11-11 (previous capture 2026-10-11).\n\nOld.\n"
        text, _ = refresh_mirror.transform(old, CURSOR_FETCH, "https://cursor.com/docs/rules", "2026-11-29")
        self.assertNotIn("Sitemap", text)
        self.assertTrue(text.endswith("- [Rules help](https://cursor.com/help/customization/rules.md)\n"))

    def test_file_without_a_source_line_is_refused(self):
        with self.assertRaises(ValueError):
            refresh_mirror.transform("# A snapshot\n\nBody.\n", CLAUDE_FETCH, "https://code.claude.com/x.md", "2026-11-29")

    def test_changed_title_and_large_shrink_are_warned(self):
        old = OLD + "\n".join(f"line {i}" for i in range(50)) + "\n"
        fetched = "# Hooks guide\n\nShort.\n"
        _, warnings = refresh_mirror.transform(old, fetched, "https://code.claude.com/docs/en/hooks.md", "2026-11-29")
        self.assertEqual(len(warnings), 2)
        self.assertTrue(any("title" in w for w in warnings))
        self.assertTrue(any("shrank" in w for w in warnings))


class ReviewRegressionTests(unittest.TestCase):
    def test_fetched_page_without_a_title_is_refused(self):
        with self.assertRaises(ValueError):
            refresh_mirror.transform(OLD, "<html>oops</html>\n", "https://code.claude.com/docs/en/hooks.md", "2026-11-29")

    def test_multi_line_mirror_note_is_kept(self):
        old = OLD.replace("> Mirror note: upstream split this page.", "> Mirror note: upstream split this page,\n> and this file mirrors the successor.")
        text, _ = refresh_mirror.transform(old, CLAUDE_FETCH, "https://code.claude.com/docs/en/hooks.md", "2026-11-29")
        self.assertIn("> and this file mirrors the successor.\n", text)
        self.assertEqual(text.count("Reference for hook events"), 1)

    def test_previous_capture_history_is_kept(self):
        old = OLD.replace("(previous capture ~2026-05-01)", "(previous captures 2026-08-01, ~2026-05-01)")
        text, _ = refresh_mirror.transform(old, CLAUDE_FETCH, "https://code.claude.com/docs/en/hooks.md", "2026-11-29")
        self.assertIn("mirrored 2026-11-29 (previous captures 2026-10-11, 2026-08-01, ~2026-05-01).", text)


class RequestUrlTests(unittest.TestCase):
    def test_supported_hosts_map_to_their_markdown_url(self):
        self.assertEqual(refresh_mirror.request_url("https://cursor.com/docs/rules"), "https://cursor.com/docs/rules.md")
        self.assertEqual(refresh_mirror.request_url("https://code.claude.com/docs/en/hooks.md"), "https://code.claude.com/docs/en/hooks.md")

    def test_unsupported_host_is_refused(self):
        with self.assertRaises(ValueError):
            refresh_mirror.request_url("https://platform.claude.com/docs/en/x")


if __name__ == "__main__":
    unittest.main()
