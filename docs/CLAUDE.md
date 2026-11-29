# Orientations

`docs/` is the raw source layer (papers, vendor docs, posts). Search this directory **only as a last resort** — the curated `wiki/knowledge/` is the canonical knowledge surface (see root `CLAUDE.md` § Knowledge Lookup and `.claude/rules/wiki-routing.md`).

- **Vendor-documentation mirrors** (`docs/claude/`, `docs/claude-code/`, `docs/cursor/`) are *living mirrors* — re-synced against upstream when drift is material (see [ADR-0010](adr/0010-vendor-doc-mirrors-are-living.md)). Refresh a mirror with `python3 scripts/refresh_mirror.py <file>...` (it reads the `> Source:` URL, keeps the header, dates the previous capture, and refuses hosts it cannot fetch raw), not by hand-editing content.
- **Every other `docs/` artifact keeps its body** — never rewrite a snapshot to "fix" it. Mark currency instead, in the block under its H1 (see [ADR-0018](adr/0018-docs-snapshots-carry-currency-blocks.md)): a third-party snapshot gets a `Currency check` verdict, and our own synthesis gets a `Revision` block with inline `~~old~~ → new [source]` corrections. Read that block before relying on a file.
- **Start with the state of practice**: [`analysis/state-of-practice-2026-11.md`](analysis/state-of-practice-2026-11.md) says what still holds, and the October audit behind it is [`analysis/state-of-practice-2026-10.md`](analysis/state-of-practice-2026-10.md).
- When a `docs/` source is read often and the wiki lacks a corresponding page, run `/wiki-ingest <path>` to compile a wiki entry instead of repeatedly re-reading the raw file.
