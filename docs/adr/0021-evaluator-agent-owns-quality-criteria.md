# The evaluator agent owns the quality criteria; plugin policy binds generation only

**Status**: accepted (2026-11-29)

Each artifact type's quality criteria were written three times: in the evaluator agent, in an
evaluation-criteria reference, and in a validation-criteria reference that the create skill read
to check its own draft. The copies had drifted (the `agent-customizer` hook evaluator listed 5
blocking events where the validation reference listed 10), and the generator was grading its own
output. The same criteria also applied **Plugin policy** to artifacts the user wrote: the
`cursor-customizer` subagent evaluator auto-failed any subagent without `readonly: true`, a value
Cursor does not require.

Three rules replace this:

1. **One source.** In the plugins, the evaluator agent body holds the criteria for its artifact
   type. A create skill hands its draft to that evaluator instead of validating it itself. The
   evaluation-criteria and validation-criteria references are removed. The standalone
   distribution has no agents, so each standalone skill keeps one criteria reference.
2. **Policy binds generation, not evaluation.** Plugin policy lives in the create skill and its
   template. The evaluator has one behaviour: it judges against **Platform facts** and lists
   departures from plugin policy as observations. A create skill fixes the observations on its
   own draft; an improve skill only presents them. This holds for all four plugins, including the
   initializers' `file-evaluator`.
3. **Numbers are advisory.** An artifact type has one target where the vendor publishes a number
   (200 lines for `CLAUDE.md`, 500 for a Cursor rule or a `SKILL.md`), and no number otherwise.
   There are no minimums. Automatic failure is reserved
   for what the platform rejects: invalid frontmatter, malformed JSON, an event or handler type
   that does not exist.

Claude Code plugin agents keep `model: sonnet`. Cursor plugin agents keep `model: inherit`:
Cursor accepts `inherit` or a specific model ID and has no tier alias to pin.

## Considered alternatives

- **The reference is the source, handed to a short evaluator.** Rejected: it depends on a plugin
  agent reading a file inside a skill directory, which is unverified on Cursor.
- **Keep three copies in sync.** Rejected: they had already diverged, and parity checks cover
  byte-identical copies, not restatements.
- **`model: inherit` for Claude Code evaluators**, so the judge is never weaker than the author.
  Not chosen; `sonnet` keeps the cost on the user's side predictable.

## Consequences

- Every create run spawns one more subagent.
- Plugin policy is written in two places per artifact type: the template that applies it and the
  evaluator's observation list.
- An improve skill no longer has a line count that says "bloated" by itself; that call becomes
  the evaluator's judgement against the advisory target.
- An evaluator on Sonnet may judge below a stronger session model. Accepted with the cost choice
  above.
- `.claude/rules/plugin-skills.md` and `cursor-plugin-skills.md` drop the clause that requires a
  self-validation phase reading `*validation-criteria.md`.
