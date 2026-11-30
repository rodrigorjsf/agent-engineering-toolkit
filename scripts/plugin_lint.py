#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

CONFIG_PATH = Path("scripts/plugin_lint.json")
SKIP_PARTS = {"fixtures", "node_modules", "dist", ".git"}

CODE_SPAN = re.compile(r"`([^`\n]+)`")
LINK_TARGET = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)\)")
VARIABLE_PREFIX = re.compile(r"^\$\{(CLAUDE_SKILL_DIR|CLAUDE_PLUGIN_ROOT|CURSOR_PLUGIN_ROOT)\}/")
BUNDLE_PREFIXES = ("references/", "assets/", "scripts/")
URL_SCHEME = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//)")
PLACEHOLDER = re.compile(r"[<>\[\]{}*]|\.\.\.|\s")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
LINK_TEXT = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
SECTION_SUFFIXES = {".md", ".mdc"}
CORPUS_ROOTS = ("docs", "wiki")
META_SKILLS_DIR = Path(".claude/skills")
KEY_LINE = re.compile(r"^([A-Za-z_][\w.-]*):(?:[ \t]+(.*))?$")
PLAIN_COLON = re.compile(r":(?:\s|$)")
INLINE_COMMENT = re.compile(r"[ \t]#")
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESERVED_PLAIN_START = "@`*&!%"
SCALAR_KINDS = ("plain", "quoted", "block")

SKILL_SCHEMA = {"required": ("name", "description"), "types": {"name": "name", "description": "text"}}
SCHEMAS = {
    "claude-code": {
        "skill": SKILL_SCHEMA,
        "subagent": {
            "required": ("name", "description"),
            "types": {"name": "name", "description": "text", "tools": "text-or-list", "model": "text", "maxTurns": "integer"},
        },
        "claude-rule": {"required": ("paths",), "types": {"paths": "text-or-list"}},
    },
    "cursor": {
        "skill": SKILL_SCHEMA,
        "subagent": {
            "required": ("name", "description"),
            "types": {"name": "name", "description": "text", "model": "text", "readonly": "boolean", "is_background": "boolean"},
        },
        "cursor-rule": {
            "required": (),
            "types": {"description": "text", "alwaysApply": "boolean", "globs": "text-or-list"},
        },
    },
}


@dataclass(frozen=True)
class Finding:
    code: str
    file: str
    line: int
    message: str
    distribution: str | None = None
    severity: str = "error"

    def render(self):
        return f"{self.severity.upper():7} {self.code:24} {self.file}:{self.line}  {self.message}"


@dataclass(frozen=True)
class Distribution:
    name: str
    root: Path
    platform: str


@dataclass(frozen=True)
class Component:
    kind: str
    path: Path
    rel: str
    distribution: Distribution
    skill_dir: Path | None
    text: str


@dataclass(frozen=True)
class Pointer:
    line: int
    raw: str
    target: Path
    anchor: str | None


@dataclass(frozen=True)
class Value:
    kind: str
    text: str
    line: int


@dataclass(frozen=True)
class Workspace:
    root: Path
    config: dict
    distributions: tuple
    components: tuple


def _read(path):
    return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")


def _shipped(path):
    return not SKIP_PARTS & set(path.parts)


def _files_under(directory):
    if not directory.is_dir():
        return []
    return sorted(p for p in directory.rglob("*") if p.is_file() and _shipped(p.relative_to(directory)))


def _distribution_components(root, dist):
    def component(kind, path, skill_dir):
        return Component(kind, path, path.relative_to(root).as_posix(), dist, skill_dir, _read(path))

    found = []
    for skill in sorted(dist.root.rglob("SKILL.md")):
        if not _shipped(skill.relative_to(dist.root)):
            continue
        skill_dir = skill.parent
        found.append(component("skill", skill, skill_dir))
        found += [component("reference", path, skill_dir) for path in _files_under(skill_dir / "references")]
        found += [component("template", path, skill_dir) for path in _files_under(skill_dir / "assets" / "templates")]
    found += [component("agent", path, None) for path in _files_under(dist.root / "agents") if path.suffix == ".md"]
    return found


def _components(root, distributions):
    return [c for dist in distributions if dist.root.is_dir() for c in _distribution_components(root, dist)]


def _workspace(root, config):
    distributions = tuple(
        Distribution(name, root / spec["root"], spec["platform"]) for name, spec in config["distributions"].items()
    )
    return Workspace(root, config, distributions, tuple(_components(root, distributions)))


def _prose_lines(text):
    in_fence = False
    for lineno, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield lineno, line


def _is_file_reference(path_text):
    return bool(path_text) and not PLACEHOLDER.search(path_text) and not path_text.endswith("/") and Path(path_text).suffix != ""


def _code_span_pointer(component, token):
    variable = VARIABLE_PREFIX.match(token)
    if variable:
        name, rest = variable.group(1), token[variable.end():]
        if name == "CLAUDE_SKILL_DIR":
            base = component.skill_dir
        else:
            base = component.distribution.root
    elif token.startswith(BUNDLE_PREFIXES):
        base, rest = component.skill_dir, token
    else:
        return None
    if base is None:
        return None
    path_text, _, anchor = rest.partition("#")
    if not _is_file_reference(path_text):
        return None
    return base, path_text, anchor or None


def _link_pointer(component, target):
    if URL_SCHEME.match(target):
        return None
    path_text, _, anchor = target.partition("#")
    if not path_text:
        return component.path.parent, component.path.name, anchor or None
    if not _is_file_reference(path_text):
        return None
    return component.path.parent, path_text, anchor or None


def _pointers(component):
    found = []
    for lineno, line in _prose_lines(component.text):
        candidates = [_code_span_pointer(component, m.group(1)) for m in CODE_SPAN.finditer(line)]
        candidates += [_link_pointer(component, m.group(1)) for m in LINK_TARGET.finditer(line)]
        for candidate in candidates:
            if candidate is None:
                continue
            base, path_text, anchor = candidate
            target = Path(os.path.normpath(base / path_text))
            found.append(Pointer(lineno, path_text, target, anchor))
    return found


def _slug(heading):
    text = LINK_TEXT.sub(r"\1", heading).lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def _anchors(text):
    seen, anchors = {}, set()
    for _, line in _prose_lines(text):
        heading = HEADING.match(line)
        if not heading:
            continue
        slug = _slug(heading.group(1))
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def _pointer_findings(ws):
    out = []
    anchors_by_path = {}
    for component in ws.components:
        dist = component.distribution
        for pointer in _pointers(component):
            inside = pointer.target.is_relative_to(dist.root)
            if not inside or not pointer.target.is_file():
                reason = "resolves outside its distribution" if not inside else "does not exist (write an example path with a <placeholder>)"
                out.append(Finding("pointer-dead-file", component.rel, pointer.line, f"{pointer.raw} {reason}", dist.name))
                continue
            if pointer.anchor is None or pointer.target.suffix not in SECTION_SUFFIXES:
                continue
            if pointer.target not in anchors_by_path:
                anchors_by_path[pointer.target] = _anchors(_read(pointer.target))
            if pointer.anchor.lower() not in anchors_by_path[pointer.target]:
                out.append(Finding("pointer-dead-section", component.rel, pointer.line, f"{pointer.raw}#{pointer.anchor} has no matching heading", dist.name))
    return out


def _unreferenced_findings(ws):
    pointed = {}
    for component in ws.components:
        if component.kind == "skill":
            pointed.setdefault(("skill", component.skill_dir), set()).update(p.target for p in _pointers(component))
        elif component.kind == "agent":
            pointed.setdefault(("agent", component.distribution.name), set()).update(p.target for p in _pointers(component))
    out = []
    for component in ws.components:
        if component.kind not in ("reference", "template"):
            continue
        by_skill = pointed.get(("skill", component.skill_dir), set())
        by_agent = pointed.get(("agent", component.distribution.name), set())
        if component.path not in by_skill | by_agent:
            out.append(Finding("unreferenced-component", component.rel, 1, f"no {component.kind} pointer from its SKILL.md or an agent", component.distribution.name))
    return out


def _subdirectories(directory):
    if not directory.is_dir():
        return []
    return sorted(p.name for p in directory.iterdir() if p.is_dir())


def _alternation(names):
    return "|".join(re.escape(name) for name in names)


def _repository_only_patterns(root):
    patterns = [
        (re.compile(r"\bADR-\d+\b"), "ADR identifier"),
        (re.compile(r"(?i)\b(?:docs|documentation) corpus\b"), "docs corpus"),
    ]
    for corpus_root in CORPUS_ROOTS:
        names = _subdirectories(root / corpus_root)
        if names:
            patterns.append((re.compile(rf"(?<![\w-])(?<!\w/){corpus_root}/(?:{_alternation(names)})(?![\w-])"), f"{corpus_root} path"))
    meta_skills = _subdirectories(root / META_SKILLS_DIR)
    if meta_skills:
        names = _alternation(meta_skills)
        patterns.append((re.compile(rf"{re.escape(META_SKILLS_DIR.as_posix())}/(?:{names})(?![\w-])"), "maintainer meta-skill"))
        patterns.append((re.compile(rf"(?<![\w/.:-])/(?:{names})(?![\w-])"), "maintainer meta-skill"))
    return patterns


def _repository_only_findings(ws):
    patterns = _repository_only_patterns(ws.root)
    out = []
    for component in ws.components:
        for lineno, line in enumerate(component.text.split("\n"), 1):
            for pattern, label in patterns:
                for match in sorted({m.group(0) for m in pattern.finditer(line)}):
                    out.append(Finding("repository-only-name", component.rel, lineno, f"names the repository-only {label} {match!r}", component.distribution.name))
    return out


def _distribution_name(ws, path):
    for dist in ws.distributions:
        if path.is_relative_to(dist.root):
            return dist.name
    return None


def _parity_findings(ws):
    out = []
    for group in ws.config.get("parity", []):
        for name in group["names"]:
            members = sorted({p for under in group["under"] for p in ws.root.glob(f"{under}/{name}") if p.is_file()})
            if not members:
                out.append(Finding("parity-family-empty", CONFIG_PATH.as_posix(), 1, f"parity family {name} matches no file under {', '.join(group['under'])}"))
                continue
            digests = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in members}
            baseline = Counter(digests[p] for p in members).most_common(1)[0][0]
            reference = next(p for p in members if digests[p] == baseline).relative_to(ws.root).as_posix()
            for path in members:
                if digests[path] != baseline:
                    out.append(Finding("parity-diverged", path.relative_to(ws.root).as_posix(), 1, f"differs from {reference} in parity family {name}", _distribution_name(ws, path)))
    return out


def _frontmatter_block(text, allow_leading_comments):
    lines = text.lstrip("\ufeff").split("\n")
    index = 0
    while allow_leading_comments and index < len(lines):
        stripped = lines[index].strip()
        if not stripped:
            index += 1
        elif stripped.startswith("<!--"):
            while index < len(lines) and "-->" not in lines[index]:
                index += 1
            index += 1
        else:
            break
    if index >= len(lines) or lines[index].rstrip() != "---":
        return None
    for end in range(index + 1, len(lines)):
        if lines[end].rstrip() == "---":
            return index + 2, lines[index + 1:end]
    return index + 2, None


def _entries(body, start_line):
    entries, problems = [], []
    for offset, raw in enumerate(body):
        lineno = start_line + offset
        continuation = raw[:1] in (" ", "\t") or raw.startswith("- ") or raw == "-" or raw.startswith("#") or not raw.strip()
        if continuation:
            if entries:
                entries[-1][3].append(raw)
            elif raw.strip() and not raw.startswith("#"):
                problems.append((lineno, f"unexpected line before any key: {raw.strip()!r}"))
            continue
        match = KEY_LINE.match(raw)
        if not match:
            problems.append((lineno, f"line is not 'key: value': {raw.strip()!r}"))
            continue
        entries.append([match.group(1), (match.group(2) or "").strip(), lineno, []])
    return entries, problems


def _closing_quote(text):
    quote = text[0]
    index = 1
    while index < len(text):
        char = text[index]
        if quote == '"' and char == "\\":
            index += 2
            continue
        if char == quote:
            if quote == "'" and text[index + 1:index + 2] == "'":
                index += 2
                continue
            return index
        index += 1
    return None


def _closing_bracket(text):
    depth, quote, index = 0, None, 0
    while index < len(text):
        char = text[index]
        if quote:
            if char == "\\" and quote == '"':
                index += 1
            elif char == quote:
                quote = None
        elif char in "\"'":
            quote = char
        elif char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
            if depth == 0:
                return index
        index += 1
    return None


def _value(rest, continuation, lineno):
    pieces = [line.strip() for line in continuation if line.strip() and not line.strip().startswith("#")]
    if not rest:
        if not pieces:
            return Value("empty", "", lineno), None
        return Value("list" if pieces[0].startswith("-") else "map", " ".join(pieces), lineno), None
    if rest[0] in "|>":
        return Value("block", " ".join(pieces), lineno), None
    if rest[0] in "\"'[{":
        joined = " ".join([rest, *pieces])
        end = _closing_quote(joined) if rest[0] in "\"'" else _closing_bracket(joined)
        if end is None:
            what = "unterminated quoted string" if rest[0] in "\"'" else "unbalanced brackets"
            return None, what
        trailing = joined[end + 1:].strip()
        if trailing and not trailing.startswith("#"):
            return None, f"text after the closing {joined[end]!r}: {trailing!r}"
        kind = "quoted" if rest[0] in "\"'" else "flow"
        text = joined[1:end] if kind == "quoted" else joined[:end + 1]
        return Value(kind, text.replace('\\"', '"').replace("''", "'") if kind == "quoted" else text, lineno), None
    if rest[0] in RESERVED_PLAIN_START or rest.startswith(("- ", "? ")):
        return None, f"a plain value cannot start with {rest[0]!r}; quote it"
    plain = " ".join(INLINE_COMMENT.split(piece, 1)[0].rstrip() for piece in [rest, *pieces])
    if PLAIN_COLON.search(plain):
        return None, "a plain value cannot contain ': '; quote it"
    return Value("plain", plain, lineno), None


def _parse_frontmatter(body, start_line):
    entries, problems = _entries(body, start_line)
    fields = {}
    for key, rest, lineno, continuation in entries:
        value, problem = _value(rest, continuation, lineno)
        if problem:
            problems.append((lineno, f"{key}: {problem}"))
        else:
            fields[key] = value
    return fields, problems


def _field_problem(key, value, type_name, expected_name, in_template):
    if in_template and value.kind == "flow" and type_name in ("name", "text", "integer", "boolean"):
        return None
    is_scalar = value.kind in SCALAR_KINDS
    if type_name == "text" and not (is_scalar and value.text.strip()):
        return f"field {key!r} must be non-empty text"
    if type_name == "name":
        if not (is_scalar and NAME_PATTERN.fullmatch(value.text) and len(value.text) <= 64):
            return f"field {key!r} must be lowercase words joined by hyphens, at most 64 characters"
        if expected_name and value.text != expected_name:
            return f"field {key!r} is {value.text!r} but its directory is {expected_name!r}"
    if type_name == "integer" and not (value.kind == "plain" and value.text.isdigit()):
        return f"field {key!r} must be an integer"
    if type_name == "boolean" and not (value.kind == "plain" and value.text in ("true", "false")):
        return f"field {key!r} must be true or false"
    if type_name == "text-or-list":
        usable = (is_scalar and value.text.strip()) or value.kind in ("flow", "list")
        if not usable:
            return f"field {key!r} must be text or a list"
    return None


def _frontmatter_findings(ws):
    out = []
    template_kinds = ws.config.get("template_kinds", {})
    for component in ws.components:
        dist = component.distribution
        if component.kind == "reference":
            continue
        in_template = component.kind == "template"
        if in_template:
            kind = template_kinds.get(component.path.name)
        else:
            kind = "skill" if component.kind == "skill" else "subagent"
        block = _frontmatter_block(component.text, in_template)
        if kind is None:
            if block is not None:
                out.append(Finding("frontmatter-unmapped-template", component.rel, block[0] - 1, "template has frontmatter but no kind in template_kinds", dist.name))
            continue
        schema = SCHEMAS.get(dist.platform, {}).get(kind)
        if schema is None:
            out.append(Finding("frontmatter-unmapped-template", component.rel, 1, f"no {kind} frontmatter schema for platform {dist.platform}", dist.name))
            continue
        if block is None:
            out.append(Finding("frontmatter-missing", component.rel, 1, f"{kind} needs frontmatter opening on its first line", dist.name))
            continue
        start, body = block
        if body is None:
            out.append(Finding("frontmatter-unparseable", component.rel, start - 1, "frontmatter is never closed by a '---' line", dist.name))
            continue
        fields, problems = _parse_frontmatter(body, start)
        for lineno, message in problems:
            out.append(Finding("frontmatter-unparseable", component.rel, lineno, message, dist.name))
        if problems:
            continue
        expected_name = component.skill_dir.name if component.kind == "skill" else None
        for key in schema["required"]:
            if key not in fields:
                out.append(Finding("frontmatter-field", component.rel, start - 1, f"missing required field {key!r}", dist.name))
        for key, type_name in schema["types"].items():
            if key in fields:
                problem = _field_problem(key, fields[key], type_name, expected_name if key == "name" else None, in_template)
                if problem:
                    out.append(Finding("frontmatter-field", component.rel, fields[key].line, problem, dist.name))
    return out


def _read_config(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lint(root, config=None):
    root = Path(root).resolve()
    config = _read_config(root / CONFIG_PATH) if config is None else config
    ws = _workspace(root, config)
    findings = [*_pointer_findings(ws), *_unreferenced_findings(ws), *_repository_only_findings(ws), *_parity_findings(ws), *_frontmatter_findings(ws)]
    pending = set(config.get("pending", []))
    findings = [replace(f, severity="warning") if f.distribution in pending else f for f in findings]
    return sorted(findings, key=lambda f: (f.file, f.line, f.code, f.message))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Mechanical lint over the shipped plugin components")
    parser.add_argument("--root", default=".", help="repository root")
    parser.add_argument("--config", help=f"lint configuration (default: <root>/{CONFIG_PATH.as_posix()})")
    parser.add_argument("--pending", help="comma-separated distributions whose findings are warnings; overrides the configuration")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    config_path = Path(args.config) if args.config else root / CONFIG_PATH
    if not config_path.is_file():
        parser.error(f"configuration not found: {config_path}")
    config = _read_config(config_path)
    if args.pending is not None:
        config["pending"] = [name for name in args.pending.split(",") if name]
    findings = lint(root, config)
    for finding in findings:
        print(finding.render())
    errors = sum(1 for f in findings if f.severity == "error")
    print(f"{errors} error(s), {len(findings) - errors} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
