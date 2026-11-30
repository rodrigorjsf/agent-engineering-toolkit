---
name: improve-agents
description: Evaluates the AGENTS.md files of a project and proposes one change per finding, each with its reason and a before/after excerpt. Applies only the changes you approve.
---

# Improve AGENTS.md

Every change is a recommendation the user approves or rejects. Content that passes evaluation stays byte-identical.

## Step 1: Analyze

Run the `codebase-analyzer` agent on the working directory. Its output is the evidence for every claim the files make about the repository.

## Step 2: Evaluate

Run the `file-evaluator` agent with the analysis and this instruction: "Evaluate the AGENTS.md files. Recommend changes inside AGENTS.md files and docs files only."

## Step 3: Present

Number the findings and observations the agent returned. Show each as a card: location, problem, the recommended change, the reason, before and after. Findings come first, observations after them, marked as plugin preferences.

Ask the user to approve or reject each card. When the agent returned no findings or observations, say the files need no change and stop.

Wait for the answer.

## Step 4: Apply

Apply the approved cards only, and change no file other than AGENTS.md files and docs files. Content moved out of a file goes to `docs/<TOPIC>.md`, and the file keeps a one-line pointer to it.

Check that every path and pointer in the changed files resolves, and that no two instructions contradict each other. Report each card as applied or rejected, and each file's line count before and after.
