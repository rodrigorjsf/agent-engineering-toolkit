#!/usr/bin/env python3
"""Deterministic lint for wiki/knowledge/: the mechanical half of /wiki-lint.

Errors break lookup and fail the run (exit 1). Warnings degrade quality and are
reported without failing. Reasoning checks (contradictions, concept gaps) stay
in the /wiki-lint skill.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

FENCE = re.compile(r"^```.*?^```", re.M | re.S)
LINK = re.compile(r"\[\[([^\]|#\\]*)")
ANCHOR = re.compile(r"\[\[([^\]|#\\]*)#([^\]|\\]+)")
CITATION = re.compile(r"\(sources?: ([^)]*)\)")
SKIP_DIRS = {".git", "node_modules", "wiki", ".codegraph"}
SPECIAL = {"index", "log"}


@dataclass(frozen=True)
class Finding:
    severity: str  # "error" | "warning"
    code: str
    file: str
    line: int
    message: str

    def render(self):
        return f"{self.severity.upper():7} {self.code:22} {self.file}:{self.line}  {self.message}"


def _blank_fences(text):
    """Replace fenced code with blank lines so line numbers survive."""
    return FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def _links(text):
    for lineno, line in enumerate(_blank_fences(text).split("\n"), 1):
        for target in LINK.findall(line):
            yield lineno, target.strip()


def lint(wiki_dir, repo_root):
    wiki_dir = Path(wiki_dir)
    pages = {p.stem: p.read_text() for p in sorted(wiki_dir.glob("*.md"))}
    content = {n: t for n, t in pages.items() if n not in SPECIAL}
    findings = []
    for name, text in pages.items():
        if name == "log":
            continue
        for lineno, target in _links(text):
            if target and target not in pages:
                findings.append(Finding("error", "dangling-link", f"{name}.md", lineno, f"[[{target}]] has no page"))
    known = _known_files(Path(repo_root))
    for name, text in content.items():
        findings += _format(name, text)
        findings += _citations(name, text, known)
        findings += _anchors(name, text, pages)
    findings += _index(pages.get("index", ""), content)
    findings += _orphans(content)
    return findings


def _known_files(root):
    """Relative posix paths of every file outside SKIP_DIRS."""
    known = set()
    for path in root.rglob("*"):
        rel = path.relative_to(root)
        if path.is_file() and not SKIP_DIRS & set(rel.parts):
            known.add(rel.as_posix())
    return known


def _resolves(token, known):
    """A bare name matches any file with that name; a path must match a path suffix."""
    if "/" not in token:
        return any(k == token or k.endswith("/" + token) for k in known)
    return token in known or any(k.endswith("/" + token) for k in known)


def _cited(text):
    for lineno, line in enumerate(_blank_fences(text).split("\n"), 1):
        for group in CITATION.findall(line):
            for item in re.split(r"[,;]", group):
                token = item.strip().split(" ")[0].strip("`")
                if "://" in token:
                    continue
                token = re.sub(r"(:[0-9][0-9-]*)+$", "", token)
                if token.endswith((".md", ".pdf")):
                    yield lineno, token


def _citations(name, text, known):
    out = []
    sources = re.search(r"^\*\*Sources\*\*:(.*)$", text, re.M)
    listed = {item.strip().split(" ")[0].strip("`").rsplit("/", 1)[-1] for item in re.split(r"[,;]", sources.group(1) if sources else "")}
    for lineno, cited in _cited(text):
        if not _resolves(cited, known):
            out.append(Finding("error", "missing-source", f"{name}.md", lineno, f"cites {cited}, which is not in the repo"))
        elif cited.rsplit("/", 1)[-1] not in listed:
            out.append(Finding("warning", "source-drift", f"{name}.md", lineno, f"cites {cited} but **Sources** does not list it"))
    return out


def _slug(heading):
    heading = re.sub(r"[^a-z0-9 _-]", "", heading.strip().lower())
    return heading.replace(" ", "-")


def _headings(text):
    """Heading slugs, with the -1, -2 suffixes renderers give repeated headings."""
    seen, slugs = {}, set()
    for heading in re.findall(r"^#+ (.+)$", _blank_fences(text), re.M):
        slug = _slug(heading)
        count = seen.get(slug, 0)
        slugs.add(f"{slug}-{count}" if count else slug)
        seen[slug] = count + 1
    return slugs


def _anchors(name, text, pages):
    out = []
    for lineno, line in enumerate(_blank_fences(text).split("\n"), 1):
        for target, anchor in ANCHOR.findall(line):
            target = target.strip() or name
            if target in pages and _slug(anchor) not in _headings(pages[target]):
                out.append(Finding("error", "dangling-anchor", f"{name}.md", lineno, f"[[{target}#{anchor}]] has no such heading"))
    return out


def _orphans(content):
    inbound = {n: 0 for n in content}
    for name, text in content.items():
        for _, target in _links(text):
            if target in inbound and target != name:
                inbound[target] += 1
    return [Finding("warning", "orphan", f"{n}.md", 1, "no other page links here") for n, c in inbound.items() if c == 0]


REQUIRED = ("**Summary**:", "**Sources**:", "**Last updated**:")


def _format(name, text):
    out = []
    if not text.startswith("# "):
        out.append(Finding("error", "format", f"{name}.md", 1, "first line is not a '# Title'"))
    for field in REQUIRED:
        if field not in text:
            out.append(Finding("error", "format", f"{name}.md", 1, f"missing {field}"))
    after_title = [l for l in text.split("\n")[1:] if l.strip() and not l.startswith("**")]
    if not after_title or after_title[0].strip() != "---":
        out.append(Finding("error", "format", f"{name}.md", 1, "missing '---' separator after the frontmatter"))
    related = re.search(r"^## Related pages\n(.*)", text, re.M | re.S)
    if not related:
        out.append(Finding("error", "format", f"{name}.md", 1, "missing '## Related pages'"))
    elif not LINK.search(related.group(1)):
        out.append(Finding("error", "format", f"{name}.md", 1, "'## Related pages' has no [[link]]"))
    return out


def _index(index_text, content):
    out = []
    listed = {t.strip() for _, t in _links(index_text)}
    for name in sorted(content):
        if name not in listed:
            out.append(Finding("error", "not-in-index", f"{name}.md", 1, "page is not listed in index.md"))
    count = re.search(r"Total pages: \*\*(\d+)\*\*", index_text)
    if count and int(count.group(1)) != len(content):
        out.append(Finding("error", "index-count", "index.md", 1, f"says {count.group(1)} pages, found {len(content)}"))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root")
    args = parser.parse_args(argv)
    root = Path(args.root)
    findings = lint(root / "wiki" / "knowledge", root)
    for f in findings:
        print(f.render())
    errors = sum(f.severity == "error" for f in findings)
    print(f"{errors} error(s), {len(findings) - errors} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
