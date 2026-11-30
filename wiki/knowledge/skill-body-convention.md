# Skill Body Convention

**Summary**: Retired on 2026-11-29. The project once required every `SKILL.md` and subagent body to wrap its blocks in a closed vocabulary of semantic XML tags, and routed generated artifacts to HTML. ADR-0019 ended both for plugin components: a body is plain Markdown with headings, and nothing validates tags. ADR-0007's default of HTML for this repository's own PRDs and plans stands.
**Sources**: docs/adr/0019-plugin-component-bodies-are-plain-markdown.md, docs/adr/0007-skill-body-semantic-tag-convention.md
**Last updated**: 2026-11-29

---

## Status

The skill-body tag convention is retired. [ADR-0019](../../docs/adr/0019-plugin-component-bodies-are-plain-markdown.md) supersedes the tag convention of ADR-0007 and its Artifact format routing inside distributed skills (source: 0019-plugin-component-bodies-are-plain-markdown.md).

## Why it was retired

The convention's stated benefit was structural validation, not better execution, and no run measured a behaviour difference. Half of the covered files never adopted the tags, so the plugins failed their own validation criteria. The convention also cost about 60 lines per skill that generates skills, and it was imposed on the skills those plugins generate for end users (source: 0019-plugin-component-bodies-are-plain-markdown.md).

## What applies now

| Surface | Rule |
| --- | --- |
| `SKILL.md` and agent bodies in plugins and the standalone distribution | Markdown with headings. Tags are allowed where an author finds one useful; nothing requires or checks them |
| Skills that generate skills | They neither teach nor check a tag vocabulary; the person creating a skill chooses its output format |
| `orchestrate` and `cursor-code-documentation` bodies | They keep the tags they carry; they are no longer required to |
| This repository's own PRDs and plans | HTML by default; the retirement does not revisit that default (source: 0019-plugin-component-bodies-are-plain-markdown.md) |
| Agent-loaded and tooling-locked files (`SKILL.md`, `AGENTS.md`, `CLAUDE.md`, rules, ADRs, wiki pages, READMEs, commit and PR bodies) | Markdown |

The path-scoped rules, the review instructions and the four quality gates no longer mandate a tag vocabulary, a behaviour block, a persuasion constraint or a self-validation phase. Frontmatter limits, delegation to registered plugin agents and one-level-deep references remain policy.

## Related pages

- [[html-artifact-effectiveness]]
- [[claude-code-skills]]
- [[claude-code-subagents]]
- [[cursor-skills]]
- [[cursor-subagents]]
- [[agent-skills-standard]]
- [[skill-authoring]]
- [[progressive-disclosure]]
