#!/usr/bin/env python3
"""Re-sync a vendor-documentation mirror under docs/ from the URL on its
`> Source:` line, keeping the mirror header (Source, Mirror note) and dating the
previous capture.

Usage: python3 scripts/refresh_mirror.py docs/claude-code/hooks/claude-hook-reference-doc.md [...]
       add --dry-run to print warnings without writing.

Supported hosts: code.claude.com and cursor.com (both serve raw markdown).
A non-200 response or a redirect to another page fails the file; a changed
title or a body that shrinks by more than a third is written but warned.
"""

import argparse
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

HOSTS = {"code.claude.com", "cursor.com"}
SOURCE = re.compile(r"^> Source: (\S+) — mirrored (\S+?)(?:\s*\((.*)\))?\.?$")
HEADER_PREFIXES = ("> Source:", "> Mirror note")
CURSOR_FOOTER = re.compile(r"\n+---\n+## Sitemap\n.*\Z", re.S)
SHRINK = 2 / 3


def request_url(source_url):
    """The URL that serves the page's raw markdown; refuses unsupported hosts."""
    host = urlparse(source_url).netloc
    if host not in HOSTS:
        raise ValueError(f"unsupported host {host!r}: refresh {source_url} by hand")
    return source_url if source_url.endswith(".md") else source_url + ".md"


def _split(text):
    """Return (h1, header_lines, body_lines) of a mirror file."""
    lines = text.split("\n")
    h1 = _title_index(lines)
    i, header = h1 + 1, []
    while i < len(lines):
        line = lines[i]
        continues = header and line.startswith("> ") and lines[i - 1] != ""
        if line.startswith(HEADER_PREFIXES) or continues:
            header.append(line)
        elif line != "":
            break
        i += 1
    return lines[h1], header, lines[i:]


def _title_index(lines):
    index = next((i for i, l in enumerate(lines) if l.startswith("# ")), None)
    if index is None:
        raise ValueError("no '# Title' line: not a markdown page")
    return index


def transform(old_text, fetched_md, url, today):
    """Build the refreshed mirror text. Returns (text, warnings)."""
    old_title, header, old_body = _split(old_text)
    source_idx = next((k for k, l in enumerate(header) if SOURCE.match(l)), None)
    if source_idx is None:
        raise ValueError("no '> Source: <url> — mirrored <date>' line under the title")
    match = SOURCE.match(header[source_idx])
    previous, note = match.group(2), match.group(3) or ""
    history = re.sub(r"^previous captures?\s*", "", note) if note.startswith("previous capture") else ""
    dates = f"{previous}, {history}" if history else previous
    label = "previous captures" if history else "previous capture"
    header[source_idx] = f"> Source: {url} — mirrored {today} ({label} {dates})."

    fetched = CURSOR_FOOTER.sub("\n", fetched_md)
    lines = fetched.split("\n")
    h1 = _title_index(lines)
    title, body = lines[h1], lines[h1 + 1:]
    while body and body[0] == "":
        body.pop(0)

    warnings = []
    if title != old_title:
        warnings.append(f"title changed: {old_title!r} -> {title!r}")
    if len(body) < SHRINK * len(old_body):
        warnings.append(f"body shrank from {len(old_body)} to {len(body)} lines")
    text = "\n".join([title, ""] + header + [""] + body).rstrip() + "\n"
    return text, warnings


def fetch(url):
    req_url = request_url(url)
    request = urllib.request.Request(req_url, headers={"User-Agent": "docs-mirror"})
    with urllib.request.urlopen(request, timeout=30) as resp:
        if resp.status != 200:
            raise ValueError(f"{req_url} returned HTTP {resp.status}")
        if resp.geturl() != req_url:
            raise ValueError(f"{req_url} redirected to {resp.geturl()}: the page moved, update the Source line by hand")
        return resp.read().decode("utf-8")


def refresh(path, dry_run=False, today=None):
    text = Path(path).read_text()
    match = next((SOURCE.match(l) for l in text.split("\n") if SOURCE.match(l)), None)
    if not match:
        raise ValueError(f"{path}: no '> Source:' line")
    url = match.group(1)
    new_text, warnings = transform(text, fetch(url), url, today or date.today().isoformat())
    if not dry_run:
        Path(path).write_text(new_text)
    return warnings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    failed = 0
    for path in args.files:
        try:
            warnings = refresh(path, args.dry_run)
            print(f"OK      {path}" + "".join(f"\n  WARN  {w}" for w in warnings))
        except (ValueError, OSError) as exc:
            failed += 1
            print(f"FAILED  {path}: {exc}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
