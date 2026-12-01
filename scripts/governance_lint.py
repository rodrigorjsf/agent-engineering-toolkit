#!/usr/bin/env python3
"""Governance lint: live files must not lean on superseded ADRs, every
rule/instruction ID in the normative source matrix must point at a real file,
and every docs-drift manifest must match the references on disk and cite
sources that exist.

A line that cites a superseded ADR passes only when it also names the
successor ADR or the word "supersed" (it is describing the change, not using
the old decision as authority). History is not scanned: docs/adr/, PRPs,
.specs/, compliance reports and the wiki log.
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ADR_ID = re.compile(r"ADR-(\d{4})")
ADR_FILE = re.compile(r"\b(\d{4})-[a-z][a-z0-9-]*\.md")
MATRIX = Path("docs/compliance/normative-source-matrix.md")
MATRIX_ROW = re.compile(r"^\| `((?:rule|instr):[a-z0-9-]+)` \| `([^`]+)` \|", re.M)

LIVE = [
    "*.md",
    ".claude/rules/**/*.md",
    ".claude/skills/**/*.md",
    ".github/instructions/**/*.md",
    "plugins/**/*.md",
    "plugins/**/*.mdc",
    "skills/**/*.md",
    "wiki/knowledge/*.md",
    "docs/compliance/*.md",
    "docs/README.md",
    "docs/CLAUDE.md",
]
HISTORY = ("wiki/knowledge/log.md",)
SKIP_PARTS = {"node_modules", "dist", ".git"}


@dataclass(frozen=True)
class Finding:
    code: str
    file: str
    line: int
    message: str

    def render(self):
        return f"ERROR   {self.code:20} {self.file}:{self.line}  {self.message}"


def _superseded(root):
    """Map each superseded ADR number to the set of ADR numbers that replace it."""
    adrs = {p.name[:4]: p.read_text() for p in sorted((root / "docs/adr").glob("[0-9][0-9][0-9][0-9]-*.md"))}
    superseded = {}
    for num, text in adrs.items():
        status = next((l for l in text.splitlines() if "Status" in l), "")
        tail = re.split(r"(?i)\bsuperseded\b", status, maxsplit=1)
        if len(tail) == 2:
            superseded[num] = set(ADR_ID.findall(tail[1])) - {num}
    for num, text in adrs.items():
        for old in superseded:
            if old != num and any(_declares_successor(line, old, num) for line in text.splitlines()):
                superseded[old].add(num)
    return superseded


def _declares_successor(line, old, num):
    """True when ADR `num` says, about itself, that it supersedes ADR `old`."""
    if not re.search(rf"(?i)supersed(?:es|ing) ADR-{old}\b|ADR-{old}\b is superseded", line):
        return False
    others = set(re.findall(r"(?i)by ADR-(\d{4})", line)) - {num}
    return not others


def _describes_supersession(line, old):
    """True when the same clause pairs the old ADR with the word 'supersed'."""
    return bool(re.search(rf"(?i)ADR-{old}\b[^.;]*supersed|supersed[^.;]*ADR-{old}\b", line))


def _cited_adrs(line):
    return set(ADR_ID.findall(line)) | set(ADR_FILE.findall(line))


def _ignored(root):
    """Paths git ignores; empty when root is not a git work tree."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--others", "--ignored", "--exclude-standard"],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return set()
    return set(out.splitlines())


def _live_files(root):
    ignored = _ignored(root)
    seen = set(ignored)
    for pattern in LIVE:
        for path in root.glob(pattern):
            rel = path.relative_to(root).as_posix()
            if path.is_file() and rel not in HISTORY and not SKIP_PARTS & set(path.parts) and rel not in seen:
                seen.add(rel)
                yield rel, path


def _adr_findings(root):
    superseded = _superseded(root)
    out = []
    for rel, path in _live_files(root):
        for lineno, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
            for old in sorted(_cited_adrs(line) & superseded.keys()):
                successors = superseded[old]
                if _describes_supersession(line, old) or _cited_adrs(line) & successors:
                    continue
                hint = ", ".join(f"ADR-{s}" for s in sorted(successors)) or "its successor"
                out.append(Finding("superseded-adr", rel, lineno, f"cites superseded ADR-{old}; cite {hint} instead"))
    return out


def _matrix_findings(root):
    path = root / MATRIX
    if not path.exists():
        return []
    out = []
    text = path.read_text()
    for match in MATRIX_ROW.finditer(text):
        ident, target = match.groups()
        if not (root / target).exists():
            lineno = text[: match.start()].count("\n") + 1
            out.append(Finding("matrix-missing-file", MATRIX.as_posix(), lineno, f"{ident} maps to {target}, which does not exist"))
    return out


# Plugins whose references are first-party procedure, not distilled from docs/,
# so there is no source to drift from and no manifest is required.
NO_MANIFEST = {"orchestrate"}

REPO_PATH = re.compile(r"`((?:docs|plugins|skills|\.claude|\.github)/[^`\s]+)`")


def _manifests(root):
    for path in [root / "skills/docs-drift-manifest.md", *sorted(root.glob("plugins/*/docs-drift-manifest.md"))]:
        if path.exists():
            base = path.parent / "skills" if path.parent.parent.name == "plugins" else path.parent
            yield path, base


def _manifest_findings(root):
    """Every reference on disk is registered, every row names a real reference, every source exists."""
    out = []
    for path, base in _manifests(root):
        rel = path.relative_to(root).as_posix()
        skills = {d.name for d in base.iterdir() if d.is_dir()} if base.is_dir() else set()
        registered, skill = {}, None
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError as exc:
            out.append(Finding("manifest-unreadable", rel, 1, f"not valid UTF-8: {exc}"))
            continue
        for lineno, line in enumerate(lines, 1):
            heading = re.match(r"^#{2,4} `?([^\s`]+)`?", line)
            if heading:
                skill = heading.group(1) if heading.group(1) in skills else None
            if not line.startswith("|"):
                continue
            cells = line.strip().strip("|").split("|")
            first = re.findall(r"`([^`]+)`", cells[0])
            if first and "references/" in first[0] and not first[0].startswith(("docs/", "plugins/", "skills/")):
                if first[0].startswith("references/") and skill is None:
                    out.append(Finding("manifest-no-skill-context", rel, lineno, f"{first[0]} sits under no skill heading; use the `<skill>/references/...` form"))
                    continue
                ref = f"{skill}/{first[0]}" if first[0].startswith("references/") else first[0]
                registered[ref] = lineno
            for source in REPO_PATH.findall(line):
                if any(ch in source for ch in "*?{["):
                    continue
                if not (root / source.rstrip("/")).exists():
                    out.append(Finding("manifest-missing-source", rel, lineno, f"cites {source}, which does not exist"))
        ignored = _ignored(root)
        on_disk = {p.relative_to(base).as_posix() for p in base.glob("*/references/*.md") if p.relative_to(root).as_posix() not in ignored}
        for ref in sorted(on_disk - registered.keys()):
            out.append(Finding("manifest-unregistered", rel, 1, f"{ref} is on disk but not registered"))
        for ref in sorted(registered.keys() - on_disk):
            out.append(Finding("manifest-orphan-row", rel, registered[ref], f"{ref} is registered but not on disk"))
    ignored_all = _ignored(root)
    plugins = sorted(p for p in (root / "plugins").iterdir() if p.is_dir()) if (root / "plugins").is_dir() else []
    for plugin in plugins:
        has_refs = any(p.relative_to(root).as_posix() not in ignored_all for p in plugin.glob("skills/*/references/*.md"))
        if has_refs and plugin.name not in NO_MANIFEST and not (plugin / "docs-drift-manifest.md").exists():
            out.append(Finding("manifest-absent", plugin.relative_to(root).as_posix(), 1, "plugin has skill references but no docs-drift-manifest.md"))
    return out


def lint(repo_root):
    root = Path(repo_root)
    return _adr_findings(root) + _matrix_findings(root) + _manifest_findings(root)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".", help="repository root")
    args = parser.parse_args(argv)
    findings = lint(args.root)
    for f in findings:
        print(f.render())
    print(f"{len(findings)} error(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
