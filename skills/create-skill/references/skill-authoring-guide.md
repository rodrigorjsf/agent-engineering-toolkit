# Skill Authoring Guide

Evidence-based guidance for creating effective agent skills (SKILL.md files).

---

## Contents

- Core principles (conciseness, degrees of freedom, multi-model testing)
- Skill structure (frontmatter fields, naming, descriptions)
- Progressive disclosure patterns (references, assets, on-demand loading)
- Anti-patterns (what to avoid in skill authoring)

---

## Core Principles

**Conciseness is the primary principle.** The context window is a shared resource. At startup, only `name` + `description` are loaded for all skills. SKILL.md loads when triggered; supporting files load only on demand.

Challenge each piece of content:

- "Does the agent really need this explanation?"
- "Can I assume the agent knows this already?"
- "Does this paragraph justify its token cost?"

> "The model is already very capable — only add context it doesn't have."
> — skill-authoring-best-practices.md

**Behavioral discipline** — every skill should make assumptions explicit, prefer the simplest complete path, keep changes surgical, and define clear validation targets before concluding.

**Safe persuasion** — use warm-up phases, curated references, explicit limits, and cited standards to improve compliance with legitimate work. Never use persuasion framing to bypass safeguards, refusals, or scope boundaries.

**Degrees of freedom** — match specificity to task fragility:

| Degree | Use When | Format |
|--------|----------|--------|
| High | Multiple valid approaches; decisions depend on context | Text instructions |
| Medium | A preferred pattern exists; variation acceptable | Pseudocode or parameterized scripts |
| Low | Operations are fragile; consistency critical | Exact scripts, no parameters |

Analogy: the agent as a robot on a path — narrow bridge (low freedom) vs. open field (high freedom).

**Test with all models you plan to use:**

| Model | Testing Consideration |
|-------|----------------------|
| Smaller models | Provide enough guidance? (may need more detail) |
| Mid-size models | Clear and efficient? (balanced) |
| Largest models | Avoid over-explaining? (may need less) |


---

## Skill Structure and Frontmatter

Every skill is a directory with `SKILL.md` as the entry point:

```
my-skill/
├── SKILL.md           # Main instructions (required)
├── references/        # Reference docs loaded on demand
├── assets/templates/  # Output templates
└── scripts/           # Scripts the agent can execute
```

**Frontmatter fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Recommended | Lowercase, numbers, hyphens; max 64 chars; matches directory name |
| `description` | Recommended | What it does + when to use it; max 1024 chars; third person |
| `license` | No | License name or path to a bundled license file |
| `compatibility` | No | Max 500 chars; environment requirements |
| `metadata` | No | Map of string keys to string values (author, version, etc.) |
| `allowed-tools` | No | Space-separated list of pre-approved tools (experimental) |


---

## Naming and Descriptions

**Naming** — prefer gerund form (`processing-pdfs`, `analyzing-data`). Avoid: `helper`, `utils`, `tools`, `data`, `files`.

**Descriptions** — always write in third person (injected into system prompt):

- Good: "Processes Excel files and generates reports"
- Bad: "I can help you process Excel files"
- Bad: "You can use this to process Excel files"

Include: (1) what it does, (2) when to use it, (3) specific trigger terms for matching.


---

## Progressive Disclosure Patterns

SKILL.md is the index; detailed content lives in supporting files loaded on demand.

**Pattern 1 — High-level guide with references:**

```markdown
## Phase 1: Analyze
Read the bundled reference material for detailed context.
```

**Pattern 2 — Phased loading:**
Load only the references needed for each phase, not all at once.

Keep SKILL.md under 500 lines. Move detailed reference material to separate files. Reference supporting files explicitly so the agent knows what they contain.


---

## Anti-Patterns

| Anti-Pattern | Problem | Fix |
|-------------|---------|-----|
| Explaining what the agent already knows | Wastes tokens; dilutes attention | Delete it |
| Generic descriptions ("helps with data") | Poor skill discovery | Be specific about what + when |
| Inlining all reference content in SKILL.md | Context bloat on every invocation | Move to `references/` subdirectory |
| Hardcoded absolute paths | Goes stale | Use relative `references/` paths for bundled files |
| Over-explaining for Opus | Patronizing + token waste | Trust the model; provide minimal scaffolding |
| Contradictions between phases | The agent picks one arbitrarily | Review all phases for consistency |

