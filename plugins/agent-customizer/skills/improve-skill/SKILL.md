---
name: improve-skill
description: Evaluates an existing Claude Code skill against what the platform accepts and recommends one change per finding, each with its reason and a before and after excerpt. Use when the user asks to improve, review or audit a skill.
---

# Improve Skill

Evaluate the skill, recommend changes, and apply only what the user approves.

1. **Find the skill.** Use the path the user gave, or `<name>/SKILL.md` under `.claude/skills/` or a plugin's `skills/`. If there is none, tell the user and point to `/agent-customizer:create-skill`. Stop.

2. **Evaluate.** Delegate to the `skill-evaluator` agent with the path. It returns findings and observations.

3. **Recommend.** For every finding and observation write one recommendation:

   - a number and a short title;
   - the kind: `failure`, `advisory` or `plugin policy`;
   - where it is, as `file:lines`;
   - why, in one or two sentences, from the evaluator's reason;
   - the before and after text of the edit, as short excerpts. For a move into a supporting file, show the pointer left behind and the head of the new file.

   Order failures first, then advisory findings, then plugin policy. A plugin policy departure is the plugin's preference, not a defect: say so. When the evaluator reports nothing, say that no change is recommended and stop.

4. **Approve and apply.** Ask which recommendations to apply: numbers, `all` or `none`. Apply exactly those to the files in place, then list what changed, file by file, and what was left alone.
