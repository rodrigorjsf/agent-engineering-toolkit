---
name: init-agents
description: Creates AGENTS.md files for a project that has none. Detects the commands the repository proves, asks up to five skippable questions about what the code does not show, and writes only what was detected or what you said.
---

# Initialize AGENTS.md

An AGENTS.md earns its place with what an agent cannot find by reading the repository. Write only what was detected with evidence or supplied by the user. A short file, or no file, is a valid result.

## Preflight

When `AGENTS.md` exists in the working directory, tell the user "AGENTS.md already exists in this project. Switching to the improve workflow to optimize your existing configuration.", invoke the `improve-agents` skill, and stop.

## Step 1: Detect

Run the `codebase-analyzer` and `scope-detector` agents in parallel on the working directory.

Show the user what they found:

- a table of detected items: item, value, the file that proves it;
- the scopes found, or "no scopes".

## Step 2: Ask

Ask up to five questions in one numbered message. Take them from the analysis's Open list, then from what only a maintainer knows and no file shows: constraints, behaviour that looks like a bug but is intended, conventions the code does not enforce, setup outside the repository, areas agents must leave alone. Skip any topic the analysis already answered. Tell the user each question can be skipped.

Wait for the answers.

## Write

Compose from the detected items and the answers, and from nothing else:

- Root `AGENTS.md`: the repository-wide detected items, then the user's lines, one section per kind. Omit a section with no lines.
- One `AGENTS.md` in each scope that has commands or constraints of its own, holding only what differs from the root. The root points to it in one line.
- A user's answer becomes one instruction in the user's own terms.

When every question was skipped and nothing was detected, write nothing and say why.

Show each file in full, marking each line `detected: <file>` or `from you` in the chat. Write the files only after the user confirms the draft shown. An instruction given before the draft was shown is not confirmation.
