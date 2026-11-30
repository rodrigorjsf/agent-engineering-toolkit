---
name: analyze-project
description: "Reports the build, test and lint commands of a project with the file that proves each. Use when you need a quick overview before writing rules or AGENTS.md."
---

# Analyze Project

Reports the commands an agent needs to work in this project and the facts behind them that no manifest states.

## Phase 1: Find the manifests

Run `scripts/list-manifests.sh` from the project root. It prints every build manifest and CI workflow with its path.

## Phase 2: Read the commands

Open each manifest the script printed. Note the build, test and lint commands, and the file that defines each.

Delegate wide reads to the `explore` subagent when the project has more than ten manifests.

## Phase 3: Report

Write a report of at most 40 lines:

- one line per command, followed by the file that proves it
- one section for settings that differ from the tool's default, with the file and key
- one section for anything the manifests contradict each other on

Leave out what a reader learns from the file names alone.
