# Skill Format Reference

Technical specification for SKILL.md format, directory structure, and progressive disclosure.

---

## Contents

- Frontmatter fields (open standard)
- Name validation rules
- Bundled file references
- Directory structure
- Progressive disclosure loading model
- Skill discovery

---

## Frontmatter Fields

### Agent Skills Open Standard (portable across AI tools)

| Field | Required | Constraints |
|-------|----------|-------------|
| `name` | Recommended* | Max 64 chars; lowercase letters, numbers, hyphens only |
| `description` | Recommended* | Max 1024 chars; what it does + when to use it |
| `license` | No | License name or path to LICENSE file |
| `compatibility` | No | Max 500 chars; environment requirements |
| `metadata` | No | Arbitrary key-value map (author, version, etc.) |
| `allowed-tools` | No | Space-delimited list of pre-approved tools (experimental) |

*Clients may fall back to the directory name or first paragraph when these are omitted; always provide both.*

---

## Name Validation Rules

- 1–64 characters
- Only lowercase `a-z`, numbers, and hyphens (`-`)
- Must NOT start or end with `-`
- Must NOT contain consecutive `--`
- Must match the parent directory name


---

## Bundled File References

**Critical**: Use relative paths from the skill root (e.g. `references/guide.md`) to reference bundled files (portable across all agents); not hardcoded absolute paths. Keep references one level deep from SKILL.md.

```
Read references/guide.md for detailed context.
```


---

## Directory Structure

```
my-skill/
├── SKILL.md                # Required: metadata + instructions (entry point)
├── references/             # Optional: reference docs loaded on demand
│   └── guide.md
├── assets/
│   └── templates/          # Optional: output templates
│       └── template.md
├── examples.md             # Optional: usage examples
└── scripts/                # Optional: executable scripts (not loaded, executed)
    └── helper.py
```

**Loading behavior:**

- `SKILL.md` loads when skill activates
- `references/` files load only when skill phases explicitly read them
- `scripts/` files are executed, not loaded into context


---

## Progressive Disclosure Loading Model

| Level | What loads | When |
|-------|-----------|------|
| Startup | `name` + `description` (~100 tokens) | At startup, for every available skill |
| Trigger | Full SKILL.md body | When the skill is activated |
| On-demand | Supporting files in `references/`, `assets/` | Only when skill phases read them |

Keep SKILL.md under **500 lines**. Move detailed reference material to `references/` subdirectory. Explicitly reference supporting files from SKILL.md so the agent knows what to load and when.


---

## Skill Discovery

Clients discover skills from client-defined directories and scan them for subdirectories containing a `SKILL.md`. Each skill is a self-contained directory; the `name` must match its parent directory. Where and in what priority a client searches is defined by the client, not by the standard.

