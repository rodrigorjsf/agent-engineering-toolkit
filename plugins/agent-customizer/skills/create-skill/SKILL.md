---
name: create-skill
description: Creates a new Claude Code skill, a SKILL.md with any supporting files, fitted to the current project and reviewed before anything is written. Use when the user asks to create, write or scaffold a skill.
---

# Create Skill

Create the skill the user describes. Nothing is written until the user confirms.

1. **Check the name.** Use the name the user gave, or choose one that fits the request. Look for `<name>/SKILL.md` under `.claude/skills/` and under any `skills/` directory of a plugin in the project. If one exists, tell the user and point to `/agent-customizer:improve-skill`. Stop.

2. **Analyze the project.** Delegate to the `artifact-analyzer` agent:

   > Analyze this project for a new skill about: <the user's request>. Report existing skills and their naming style, where skills live, any skill close in purpose, whether the project is a monorepo (list each service or package directory), and the build, test and lint commands each package declares, with the file that declares them.

   Read the analyzer's report before drafting. Where the draft touches a package of a monorepo, name that package and use paths or globs relative to it.

3. **Draft.** Fill `${CLAUDE_SKILL_DIR}/assets/templates/skill-md.md` and apply the policy below. Ask the user only what the project cannot answer and the draft depends on; where the user says to choose, choose. Keep the draft in your reply. Do not write it to disk yet.

4. **Review.** Delegate to the `skill-evaluator` agent with the full text of every draft file and its intended path. Fix every failure, advisory finding and observation on the draft. If it reported a failure, run it once more on the fixed draft, and tell the user anything that still fails.

5. **Confirm and write.** Show the final files and ask for confirmation. Then write them under `.claude/skills/<name>/`, or under the plugin's `skills/<name>/` when the project is a plugin.

## Policy

- Description: third person, what the skill does, then `Use when` with the situations and words a user would use. Put the key use case first.
- A skill is a single `SKILL.md` unless some material is needed in only some runs. Put that material in a supporting file and load it at the step that needs it, through `${CLAUDE_SKILL_DIR}`.
- Each step ends on a condition that says it is done. Name the commands the project really uses.
- Leave out what a frontier model does by default and what the project's files already state.
- A skill with side effects (commit, deploy, send, delete) sets `disable-model-invocation: true`.
