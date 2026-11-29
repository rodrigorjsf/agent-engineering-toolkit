# Agent Skills Standard

**Summary**: The open specification for extending AI agents with portable, version-controlled skill packages — defining SKILL.md structure, YAML frontmatter requirements, progressive disclosure loading, bundled file conventions, and the directory format adopted by Claude Code, Cursor, Codex, and other compliant agents.
**Sources**: agentskills-specification.md, agentskills-what-are-skills.md, skills-standard/README.md, state-of-practice-2026-10.md, agentskills-best-practices.md
**Last updated**: 2026-11-29

---

## What Is a Skill?

A lightweight, open format for extending AI agent capabilities with specialized knowledge and workflows. Skills are:

- **Portable** — Just files; easy to edit, version, share
- **Self-documenting** — Human-readable SKILL.md
- **Extensible** — From text instructions to executable code

Canonical reference: [agentskills.io](https://agentskills.io). The standalone "What are skills?" page no longer exists: it redirects to the site's home page, "Agent Skills Overview", which is what the local mirror holds (the file name `agentskills-what-are-skills.md` is historical) (source: skills-standard/README.md). The standard is essentially unchanged since the May capture; the October re-mirror found only the edits noted below (source: skills-standard/README.md, "What changed between the two captures").

## Directory Structure

```
skill-name/
├── SKILL.md           (required — metadata + instructions)
├── scripts/           (optional — executable code)
├── references/        (optional — documentation)
└── assets/            (optional — templates, resources)
```

## YAML Frontmatter

| Field           | Required | Constraints                                                         |
| --------------- | -------- | ------------------------------------------------------------------- |
| `name`          | Yes      | 1–64 chars, lowercase letters, digits (`a-z`, `0-9`) + hyphens, no `--`, must match directory name |
| `description`   | Yes      | 1–1024 chars, what + when                                           |
| `license`       | No       | Short identifier or filename                                        |
| `compatibility` | No       | 1–500 chars, environment requirements                               |
| `metadata`      | No       | Map from string keys to string values                               |
| `allowed-tools` | No       | Space-separated string of pre-approved tools (Experimental)         |

### Name Validation Rules

- Unicode lowercase alphanumeric (`a-z`, `0-9`) + hyphens only
- Must NOT start or end with hyphen
- Must NOT contain consecutive hyphens (`--`)
- Must match parent directory name

### Description Best Practices

- Describe both WHAT the skill does and WHEN to use it
- Include keywords for agent discovery
- Good: "Extracts text and tables from PDF files, fills forms, merges PDFs. Use when working with PDFs."
- Bad: "Helps with PDFs."

## Progressive Disclosure

| Phase          | Loaded When                | Budget                                     |
| -------------- | -------------------------- | ------------------------------------------ |
| **Discovery**  | Session start              | ~100 tokens (name + description only)      |
| **Activation** | Task matches description   | <5,000 tokens (full SKILL.md)              |
| **Execution**  | Explicitly loaded by skill | On-demand (references/, scripts/, assets/) |

The spec recommends keeping `SKILL.md` under 500 lines and 5,000 tokens (source: agentskills-best-practices.md). The progressive-disclosure explanation now lives in the specification page; other pages link to `/specification#progressive-disclosure` instead of the removed what-are-skills page (source: skills-standard/README.md).

This three-phase loading keeps context efficient — only metadata loads at startup.

## Bundled File References

Use relative paths from skill root:

- `references/api-errors.md`
- `scripts/extract.py`
- `assets/templates/output.md`

One level deep from SKILL.md; avoid deeply nested chains.

## Validation

Use `skills-ref validate ./my-skill` to check frontmatter validity and naming conventions.

## Skills over MCP

Since 2026-09-13 an official MCP extension (`io.modelcontextprotocol/skills`, SEP-2640, status Final) discovers and reads Agent Skills from MCP servers, building on this standard's `SKILL.md` format; client support is still partial (source: skills-standard/README.md; state-of-practice-2026-10.md). See [[state-of-practice]].

## Platform Adoption

| Platform      | Skill Discovery Dirs                       |
| ------------- | ------------------------------------------ |
| Claude Code   | `.claude/skills/`, plugin `skills/`        |
| Cursor        | `.agents/skills/`, `.cursor/skills/`       |
| Codex         | `.codex/skills/`                           |
| Compatibility | Cross-discovers from other platforms' dirs |

The home page lists many more adopting clients (for example Gemini CLI, OpenCode, OpenHands, GitHub, VS Code, Goose, Roo Code, Spring AI) (source: agentskills-what-are-skills.md). Three site pages are not mirrored locally: Client Showcase, Quickstart, and "How to add skills support to your agent" (source: skills-standard/README.md).

## Related pages

- [[skill-authoring]]
- [[claude-code-skills]]
- [[cursor-skills]]
- [[progressive-disclosure]]
- [[state-of-practice]]
