# Plugin component bodies are plain Markdown; the tag convention and shipped HTML routing are retired

**Status**: accepted (2026-11-29). Supersedes the skill-body tag convention of [ADR-0007](0007-skill-body-semantic-tag-convention.md) and its Artifact format routing inside distributed skills.

ADR-0007 made a closed vocabulary of semantic tags (`<TRIGGER>`, `<BEHAVIOUR>`, `<HARD_RULES>`,
`<PROCESS>`, `<PHASE>`) mandatory in every skill and subagent body, and made `create-skill` route
human-facing output to HTML. Its stated benefit was structural validation, not better execution,
and no run ever measured a behaviour difference. A 2026-11-29 inventory of the four generator
plugins found that half of the covered files never adopted the tags (both `cursor-initializer`
skills, three of four `agents-initializer` skills, `improve-hook`, `improve-rule`, and every
`agent-customizer` agent), so the plugins failed their own validation criteria. The convention
also cost about 60 lines per skill-generating skill to teach and check, and it was imposed on the
skills those plugins generate for end users.

We retire it. A plugin component body is Markdown with headings. Tags are allowed where an author
finds one useful, and nothing validates them. Skills that generate skills no longer teach or check
the vocabulary, and `create-skill` no longer carries the HTML routing table or skeleton: the
person creating a skill chooses its output format.

## Considered alternatives

- **Migrate every body to the tags.** Rejected: it adds markup to the half that works without it,
  with no evidence the markup changes what a skill produces.
- **Decide by a paired run** (one skill in both forms, same content). This was the recommended
  option; the owner chose to retire the mandate outright. The cost on record for this option was
  doubling the pilot for that skill.
- **Keep a reduced routing table** (about 16 lines) in `create-skill`. This was the recommended
  option; the owner chose full removal.

## Consequences

- ADR-0007's status line changes to superseded in the same change that updates
  `.claude/rules/plugin-skills.md`, `cursor-plugin-skills.md`, `standalone-skills.md`, the review
  instructions under `.github/instructions/`, and `wiki/knowledge/skill-body-convention.md`.
  Until then those files still cite it.
- The four quality-gate skills lose their tag-check category. Mechanical checks move to lint
  scripts under `scripts/`; the gates keep scenario runs.
- Bodies outside the rewrite (`orchestrate`, `cursor-code-documentation`) keep their tags; they
  are no longer required to.
- ADR-0007's default of HTML for this repository's own PRDs and plans was not revisited here.
