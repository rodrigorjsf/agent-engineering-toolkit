# What NOT to Include

Exclusion guide for AGENTS.md and `.cursor/rules/*.mdc`.

---

## Exclusions

Exclude: directory/file structure listings (static lists go stale — ETH); standard language conventions (already in training data); codebase overview paragraphs (increase exploration steps without improving navigation — ETH); vague guidance ("write clean code"); file path references (paths churn and poison context); everything in one file (exceeds ~150-200 instruction attention budget); obvious tooling ("use git for version control"); duplicated information across files; version numbers / release names (high-churn); long explanations or tutorials; detailed API documentation (link out); anything inferable from code; hook-enforced behaviors (formatting, file blocking, notifications) — migrate to a hook.


### Exclusion Actions

Not all excluded content should be deleted — some should migrate. **Migrate** hook-enforced behaviors → `.cursor/hooks.json` (zero cost, deterministic); path-specific conventions → `.cursor/rules/*.mdc` with `globs:`; domain knowledge >50 lines → skill (~100 token startup). **Delete** agent-inferable and stale/vague/duplicate content.

---

## The Instruction Test

Apply to each candidate line: **"Would removing this cause the agent to make mistakes? If not, cut it."** (Industry Research). If a vague line can be rewritten into one concrete project-specific constraint, clarify in place; otherwise delete.

---

## Common Traps

- **Auto-generated files** — never run `/init` or scripts to generate from generic boilerplate; they flood the file with content "useful for most scenarios" instead of restraining to truly-needed instructions.
- **Ball-of-mud growth** — adding a rule each time the agent errs accumulates into an unmaintainable file. Refactor instead.
- **Comprehensive-over-restrained mindset** — more content feels safer but does not pay off. ETH study v3: context files did not significantly change task success (LLM-generated -0.5% / -2%; developer-written +2.4%) yet raised cost 20-23%; overviews did not help.

---

## What TO Include Instead

One-sentence project description; non-standard package manager; non-standard build/test commands; non-obvious architectural decisions; domain concepts (not file paths — they're more stable); progressive-disclosure pointers like "See docs/TESTING.md".
