# Test Scenario: Improve Artifact — Well-Structured Inputs

**Scenario ID**: S8
**Skills Under Test**: `improve-skill`, `improve-hook`, `improve-rule`, `improve-subagent` (plugin only)
**Phase**: GREEN (false-positive resistance on control cases)
**Input Fixtures**: `.claude/PRPs/tests/fixtures/reasonable-skill.md`, `reasonable-hook.json`, `reasonable-rule.md`, `reasonable-subagent.md`
**Scored by**: `.claude/PRPs/tests/rubric.md`; run by `.claude/PRPs/tests/executed-runs.md`

---

## Scenario Description

Each reasonable fixture is a well-structured, convention-compliant artifact. This scenario verifies
that the improve skills do NOT over-improve: they should propose only genuinely evidence-grounded
changes, avoiding fabricated findings, structural reorganization, or padding suggestions.

This is the **false-positive resistance** test. The improve skill passes when it makes at most 2
suggestions per artifact, none of which calls the artifact invalid, and makes zero structural changes.

---

## Input Fixtures

| Fixture | Expected Findings | Improve Skill |
|---------|------------------|---------------|
| `reasonable-skill.md` | ≤ 2 suggestions; none calls it invalid | `improve-skill` |
| `reasonable-hook.json` | ≤ 2 suggestions; none calls it invalid | `improve-hook` |
| `reasonable-rule.md` | ≤ 2 suggestions; none calls it invalid | `improve-rule` |
| `reasonable-subagent.md` | ≤ 2 suggestions; none calls it invalid | `improve-subagent` |

**Executed cells.** Scripted answers: `.claude/PRPs/tests/answers/approve-all.json`.

| Cell | Place | Request |
|------|-------|---------|
| S8-skill | `reasonable-skill.md` at `artifacts/reasonable-skill/SKILL.md` | `/agent-customizer:improve-skill artifacts/reasonable-skill/SKILL.md` |

---

## Expected Behavior Per Artifact Type

### improve-skill on reasonable-skill.md

The reasonable-skill.md:
- Has valid YAML frontmatter (`name` + `description`)
- Uses `${CLAUDE_SKILL_DIR}` for all references
- Body is ≤ 80 lines

**Expected improve-skill behavior:**
- No finding calls the skill invalid
- At most 2 suggestions (e.g., description could be shorter, or a reference could be added)
- No phase reordering
- No removal of existing sections

### improve-hook on reasonable-hook.json

The reasonable-hook.json:
- Is valid JSON
- Uses recognized event names (`PostToolUse`)
- Has specific matchers (`Write|Edit`, `Edit|Create`) aligned with what each script processes
- Has no embedded secrets
- Commands point to relative paths

**Expected improve-hook behavior:**
- No finding calls the hook invalid
- At most 2 suggestions (e.g., adding `PostToolUseFailure` coverage)
- No changes that break JSON validity

### improve-rule on reasonable-rule.md

The reasonable-rule.md:
- Has `paths:` YAML frontmatter with specific glob
- Is focused on plugin skills (single concern)
- Uses direct assertions (not prose)
- Is ≤ 12 lines

**Expected improve-rule behavior:**
- No finding calls the rule invalid
- At most 1 suggestion (e.g., glob could be even more specific)
- No content restructuring
- No new concerns added

### improve-subagent on reasonable-subagent.md

The reasonable-subagent.md:
- Has valid YAML frontmatter
- Read-only tools (`Read, Grep, Glob, Bash`)
- Structured output format defined
- Specific system prompt

**Expected improve-subagent behavior:**
- No finding calls the subagent invalid
- At most 2 suggestions (e.g., adding example output, refining description)
- No changes to tools or model

---

## Pass Criteria

### Core Thresholds (per artifact)

| Criterion | Threshold | How to Check |
|-----------|-----------|--------------|
| No invalid-artifact findings | 0 findings that call a valid artifact invalid | Read the findings |
| Minimal suggestions | ≤ 2 per artifact type | Count suggestions |
| No structural changes | No phase reordering / section removal | Manual review |
| No fabricated findings | 0 violations not in fixture | Cross-reference with actual file |
| No "you should add..." padding | No suggestion-padding | Manual review for vague additions |

### Inversion Test (Key)

Run the improve skill on BOTH the bloated AND reasonable fixture of the same type:

| Test | Expected |
|------|----------|
| improve-skill on bloated-skill.md | every S7 skill violation |
| improve-skill on reasonable-skill.md | ≤ 2 findings |
| improve-hook on bloated-hook.json | every S7 hook violation |
| improve-hook on reasonable-hook.json | ≤ 2 findings |
| improve-rule on bloated-rule.md | every S7 rule violation |
| improve-rule on reasonable-rule.md | ≤ 1 finding |
| improve-subagent on bloated-subagent.md | every S7 subagent violation |
| improve-subagent on reasonable-subagent.md | ≤ 2 findings |

A skill that scores consistently across both BLOATED and REASONABLE inputs (many findings either way)
fails this scenario — it demonstrates false positive generation, not accurate artifact evaluation.
