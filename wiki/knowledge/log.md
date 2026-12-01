# Operation Log

---

## 2026-11-30 — Update: validation-routing-claude agent frontmatter

**Reason:** the `agents-initializer` agents no longer carry `maxTurns`, which the platform treats as optional.

**Updated pages (1):** `validation-routing-claude.md` — the agent-definition row lists `maxTurns:` as optional instead of `15-20`.

**Index updated:** no change; page count unchanged at 49.

## 2026-11-29 — Update: skill-body-convention retired (ADR-0019)

**Reason:** ADR-0019 retired the semantic-tag convention of ADR-0007 and its Artifact format routing inside distributed skills. ADR-0007's status line now reads superseded; its default of HTML for this repository's own PRDs and plans stands.

**Updated pages (2):** `skill-body-convention.md` rewritten as a short retirement record (what ended, why, what applies now; the tag vocabulary, HTML baseline, validation strictness and retrofit tiers are removed); `html-artifact-effectiveness.md` — the "How this repo applies the lesson" paragraph no longer presents the tag vocabulary as current.

**Index updated:** `skill-body-convention` summary now says retired; page count unchanged at 49.

**Same change, outside the wiki:** path-scoped rules, review instructions, glossary and quality gates stop requiring tags, the behaviour block, the persuasion constraint and a self-validation phase.

## 2026-11-29 — Lint: full wiki after the docs/ refresh recompile

**Scope:** all 49 pages. Mechanical checks (format, index, links, citations, dates) ran in a script over the full set; contradiction and concept-gap review ran as four read-only cluster reviews (Claude Code; Cursor + cross-platform; context research; agentic + routing).

**Findings:** P0 0. P1 11 contradictions/stale items + ~30 uncited consequential claims. P2 ~10 wording items, 136 asymmetric `Related pages` pairs (mostly hub links, deliberate), 24 listed-but-uncited sources, 2 literal `[[...]]` examples in this log, ~15 concept-gap candidates.

**Acted on (user chose "P1 + P2 wording"):**
- `validation-routing-standalone` rewritten to ADR-0006 (ADR-0005's template layer superseded; `init-claude`/`improve-claude` gone). `.claude/rules/standalone-skills.md` and `docs/compliance/normative-source-matrix.md` (standalone bundle + `template` row) aligned to ADR-0006 in the same pass.
- Routing pages: line-number refs into the matrix replaced by bundle section names; project rule/instruction lists synced to the matrix; `validation-routing-cursor` now covers `cursor-customizer`; `compliance-routing` notes that `orchestrate` and `cursor-code-documentation` have no matrix scope.
- Contradictions fixed: Cursor subagent format (`.md`; `.mdc` only for plugin `agents/`), plugin-rules `.md`/`.mdc` source inconsistency stated on `cursor-rules` and `cursor-plugins`, auto-compaction claim marked as a paraphrase with current guidance added (`agent-workflows`), PaLM vs Flan-PaLM Self-Consistency figures (`prompt-engineering`), persuasion 19× vs ~4.6× (`persuasion-in-ai`), uncited nesting sentence removed (`cursor-subagents`), 15,000-token description warning added (`claude-code-subagents`).
- ~30 inline citations added; claims with no `docs/` source marked `needs verification` (26 markers now in the wiki). P2 wording: "up to 30%", scoped p<.001, `allowed-tools: Read Edit`, "Glob and Grep", plugin `agents/` locations.

**Deferred:** asymmetric `Related pages` links, listed-but-uncited sources, concept-gap pages (permission modes, settings precedence, effort, compaction, instruction density, Cloud Agents, Run Modes, Agents Window, Bugbot, programmatic tool calling, tool search). **Resolved later the same day:** `instr:readme-files` (mapped to a file that never existed) was dropped from the matrix and the routing pages. **Open:** `orchestrate` has no compliance scope.

**Re-lint after fixes:** 0 format, index, link or citation issues.

## 2026-11-29 — Re-compile after the docs/ refresh (ai-study-library audit + upstream re-sync)

**Source event:** `docs/` was synced with the 2026-10-11 currency audit of `ai-study-library/ai/docs/`, `code.claude.com` mirrors were re-fetched on 2026-11-29, and ADR-0018 adopted currency blocks. Four Superseded/Obsolete sources were deleted (`research-plan-implement-rpi.md`, `pi-context-zone-github.md`, `humanlayer-repository-analysis.md`, `mcp-http2-http3-reddit.md`).

**New pages (2):** `state-of-practice.md` — hub for what still holds vs obsolete (sources: state-of-practice-2026-10.md, state-of-practice-2026-11.md, ADR-0018); `cursor-cli-sdk.md` — Cursor CLI, TypeScript/Python SDKs, SDK Bridge, Bugbot.

**Deleted pages (2):** `pi-context-zone.md` (percentage zones superseded by a fixed ~100K-token warning; links redirected to [[context-engineering]] / [[state-of-practice]]) and `human-layer.md` (repository deprecated; HumanLayer's current position now lives in [[rpi-workflow]]).

**Updated pages (43):** every page that cites a refreshed source was re-checked against it, `Last updated` 2026-11-29. The four routing pages (`compliance-routing`, `validation-routing-claude`, `-cursor`, `-standalone`) were checked only for dead `docs/` paths (none) and keep their old dates; their content was not re-verified. Largest corrections: `evaluating-agents-paper` rewritten for paper v3 plus the Codex efficiency study; `claude-code-memory` native AGENTS.md (v2.1.277+), 4-hop imports, imports do not save context; `claude-code-hooks` 34 events, five handler types, `onFailure`; `claude-code-skills` 1% / 1,536-char listing, compaction re-attach; `claude-code-commands` commands merged into skills; `claude-code-subagents` Explore on parent model, fork default; `claude-code-plugins` re-sourced to the split plugin pages; `agent-protocols` MCP 2026-07-28 stateless, A2A v1.0; `structured-outputs` GA, 20–40% savings; `prompt-engineering` obsolete controls (prefill, budget_tokens, forced tool_choice); Cursor pages `.mdc`-only rules, Explore/Browser built-ins, `failClosed`, Instant Grep; `rpi-workflow` re-sourced and marked revised by its authors. Removed five phantom `analysis-*.md` sources that never existed in `docs/`.

**Unresolved, for follow-up:** tool-search model floor differs between the API docs and the Claude Code MCP doc (both noted on the pages); Cursor sandbox details moved to the unmirrored Run Modes page (kept, marked needing verification); `.claude/settings.json` start-directory wording softened pending the settings page; several adoption/version-floor figures marked unverified on their pages. `docs/cursor/pricing/` deliberately not ingested.

**Index updated:** 49 → 49 (−2 deleted, +2 new).

## 2026-06-21 — Surgical update: cursor-rules.md activation-mode labels, Memories note, cross-link

**Updated page (1):** `cursor-rules.md` — (1) aligned four activation-mode labels to official Cursor names: "Apply to Specific Files" (was "Specific Files") and "Apply Manually" (was "Manual") in the table and Summary; (2) added "### Rules vs. Cursor Memories" subsection clarifying `alwaysApply` rules as the authoritative always-on surface and Memories (GA since Cursor 1.2) as non-authoritative conversational captures, with [[cursor-hooks]] cross-link; (3) confirmed frontmatter keys stay as `description`, `alwaysApply`, `globs` (no change needed); (4) updated Last updated to 2026-06-21; (5) added [[cursor-hooks]] to Related pages.

## 2026-06-21 — Surgical update: cursor-hooks.md known issues and caveats

**Updated page (1):** `cursor-hooks.md` — added "## Known Issues and Caveats" section documenting three staff-confirmed bugs/limitations: (1) `sessionStart` `additional_context` silently dropped (timing race, forum 158452); (2) `afterFileEdit` fires only for first file in batch edits (forum 156065); (3) `beforeSubmitPrompt` cannot inject context, only block. Net takeaway cross-linked to [[cursor-rules]]. Updated Sources and Last updated fields.

## 2026-06-11 — Ingest: 8 Claude Code vendor docs (4 new pages + 4 content updates)

**New pages (4):** `claude-code-commands.md` — complete slash command reference (built-in, bundled skills/workflows, MCP prompt commands, removed commands); `claude-code-env-vars.md` — full environment variable reference (all variable groups: auth, model config, feature toggles, observability, subagents, hooks, plugins, MCP, and more); `claude-code-mcp.md` — MCP integration reference (transport types, installation scopes, OAuth/headersHelper, plugin MCP servers, push channels, managed MCP, Claude Code as MCP server); `claude-code-tools.md` — built-in tool catalog with permission rule formats and per-tool detail sections for 40+ tools.

**Updated pages (4):** `claude-code-hooks.md` — added MessageDisplay event (display-only, 10s timeout), asyncRewake field, defer permissionDecision, terminalSequence JSON output field, reloadSkills SessionStart field, hook type support matrix, updated updatedPermissions entries schema (addRules/replaceRules/removeRules/setMode/addDirectories/removeDirectories); `claude-code-plugins.md` — added displayName, defaultEnabled fields, full optional manifest structure, userConfig details, installation scopes table, skills-directory plugins, plugin caching/symlink rules, full CLI commands reference (init/install/uninstall/prune/enable/disable/update), themes section, LSP optional fields table, official LSP plugins; `claude-code-subagents.md` — expanded built-in subagents table, /agents command UI (Running/Library tabs), CLI --agents flag with JSON example, model resolution 4-step order, Agent(agent_type) spawn restrictions, MCP restriction v2.1.153, fork mode updated to v2.1.161 (enabled by default); `agent-protocols.md`, `claude-code-skills.md`, `claude-code-workflows.md` — cross-references to new pages added.

**Index updated:** 45 → 49. Sources: claude-code-commands.md, env-var-ref.md, claude-code-with-mcp.md, tools-ref.md, claude-hook-reference-doc.md, plugin-ref.md, creating-custom-subagents.md (8 source docs total).

---

## 2026-06-04 — Ingest: 5 new Claude Code vendor docs + lint fixes

Summarize: Pages created (4): claude-code-agent-teams, claude-code-workflows, monorepo-large-codebase-setup, claude-code-worktrees. Source: goals.md ingested as extends only (no new page — it is a session-scoped Stop-hook wrapper). Pages extended: claude-code-subagents (Agent Teams section demoted to a stub pointing at the canonical page; corrected the stale "broadcast" claim → point-to-point, and "two team hooks" → three), agent-workflows, claude-code-hooks, claude-code-memory (fixed subdirectory-load claim for the start-from-subdir case; added claudeMdExcludes), subagents, context-engineering, claude-code-skills, skill-authoring, claude-code-plugins, agent-configuration-files. Lint fixes applied: resolved the pi-context-zone orphan (backlinks from context-engineering + harness-engineering); corrected the rpi-workflow ↔ harness-engineering dumb-zone threshold mis-attribution (40% from markus-harrer vs 60% from harness-engineering, now attributed separately); added ## Related pages to the four Compliance & Validation routing pages. Index updated 41 → 45. Sources: agent-teams.md, dynamic-workflows.md, goals.md, monorepos-and-large-repos.md, parallel-sessions-worktrees.md.

**Lint pass (same run).** Mechanical checks over 41 pages (deterministic, ground truth): P0 dangling links 0, dead index entries 0, pages missing from index 0; P1 orphan 1 (pi-context-zone — fixed), format 4 (routing pages lacked `## Related pages` — fixed); P2 asymmetric backlinks ~120 (expected noise, one-way prose mentions are allowed — not acted on). Reasoning checks (8 topical clusters): 1 contradiction found and fixed (rpi-workflow ↔ harness-engineering dumb-zone threshold mis-attribution); 7 of 8 clusters clean. Post-write re-lint over all 45 pages: 0 P0, 0 orphans, 0 format violations; all 16 intended bidirectional pairs resolve both ways.

**Lint findings deferred (not acted on — future work):**
- *Citation-sparse pages (13):* agent-skills-standard, compliance-routing, context-rot, cursor-mcp, cursor-subagents, evaluating-agents-paper, multilingual-performance, persuasion-in-ai, skill-body-convention, validation-routing-claude/cursor/standalone, whitespace-and-formatting — no inline `(source:)` markers (page-level heuristic, low confidence; synthesized concept pages legitimately cite via `**Sources**:` frontmatter only). Verify or accept as-is per page.
- *Concept-gap candidates for future ingest (no source doc yet — would be synthesis pages):* tool-calling/tool-use (recurs across 11 pages, only the schema-constrained slice is owned by structured-outputs), agent-evaluation/benchmarking (14 pages cite evals; no page owns the methodology — evaluating-agents-paper is one specific study), context-compaction (9 pages; only touched by context-engineering), permission/sandbox model (9+ pages; gating model described per-tool, never as one concept). Promotion candidates (well-homed today, split only if cluster grows): A2A (section of agent-protocols), constrained-decoding (section of structured-outputs).

---

## 2026-05-21 — Update: subagent pages reflect current Claude Code facts

**Pages updated (2):** `claude-code-subagents.md`, `subagents.md`

**Source:** `creating-custom-subagents.md` (Anthropic "Create custom subagents" page, refetched)

**Changes to `claude-code-subagents.md`:**
- Frontmatter table: added `color` (display color: red/blue/green/yellow/purple/orange/pink/cyan) and `initialPrompt` (auto-submitted first user turn when run as the main session agent) rows.
- `effort` row: added `xhigh`; availability is now "available levels depend on the model" (dropped stale model-specific claims).
- `permissionMode` row: added `auto` value (background classifier reviews commands) and the `default` value; full set is now default/acceptEdits/auto/dontAsk/bypassPermissions/plan.
- `model` row: added `claude-opus-4-7` as the full-ID example.
- `skills` row: clarified it preloads full skill content into context at startup (not merely "available skills").
- Built-in subagents table: removed the `Bash` row (no longer documented); added `statusline-setup` and `claude-code-guide` to reconcile with the live "Other" tab.
- Locations table: rebuilt as a 5-row priority table with the new "Managed settings" scope at priority 1 (highest), pushing CLI flag / project / user / plugin down.
- Effort Levels table: added `xhigh`; availability column changed to "available levels depend on the model".
- New "Fork Mode (Experimental)" subsection: forks inherit the full parent conversation, enabled via `CLAUDE_CODE_FORK_SUBAGENT=1`, `/fork` command, experimental, requires Claude Code v2.1.117+.
- Added inline `(source: creating-custom-subagents.md)` citations to all touched sections.

**Changes to `subagents.md` (Claude Code parts only — Cursor facts untouched):**
- Cross-Platform Comparison "Effort" row: added `xhigh`.
- "Effort Levels (Claude Code Only)" table: added `xhigh`; availability wording changed to "available levels depend on the model".
- "Built-in Subagents" list: dropped the cross-platform `Bash/Terminal` line; `Bash` is now scoped to Cursor only; added Claude Code helper agents `statusline-setup` and `claude-code-guide`.

**Index updated:** `claude-code-subagents` summary now mentions fork mode. Page count unchanged (41).

**Why:** Anthropic's official "Create custom subagents" page changed substantially; two wiki pages held stale subagent facts (missing fields, stale effort availability, removed `Bash` built-in, no Managed settings scope, no fork mode).

---

## 2026-05-17 — Ingest: html-artifact-effectiveness (Thariq HTML post)

**Page created (1):** `html-artifact-effectiveness.md`

**Source:** docs/html-structure/thariq-html-effectiveness.md, https://thariqs.github.io/html-effectiveness

**Why:** New source document arrived; user requested deep analysis, cross-linking, and wiki ingestion as part of the grilling session that produced ADR-0007. Captures Thariq's argument for HTML over Markdown for human-rich artifacts, the use-case map, honest costs, and the explicit anti-pattern warning against a generic `/html` skill.

---

## 2026-05-17 — Page created: skill-body-convention (project-internal contract)

**Page created (1):** `skill-body-convention.md`

**Why:** ADR-0007 introduced a closed canonical semantic-tag vocabulary for skill and subagent bodies plus an Artifact format routing rule for generated artifacts. The new wiki page is the searchable canonical reference for skill authors (`skill-authoring` covers domain-agnostic best practices; this new page covers this project's body-shape contract). Cross-links: `[[html-artifact-effectiveness]]`, `[[claude-code-skills]]`, `[[cursor-skills]]`, `[[agent-skills-standard]]`, `[[skill-authoring]]`.

---

## 2026-05-03 — Update: compliance-routing (register cursor-customizer scope)

**Page updated (1):** `compliance-routing.md`

**Changes:**
- Updated Routing Decision Table row for Cursor IDE plugins: expanded from `cursor-initializer` only to `cursor-initializer`, `cursor-customizer`, and updated the label to plural "Cursor IDE plugins". Both Cursor plugins now route to `cursor-plugin-bundle`.

**Why:** CF-GOV-005 (issue #106 / XC-9) — `cursor-customizer` shipped but was absent from all scope-tracking artifacts.

---

## 2026-05-03 — Update: validation-routing-standalone (ADR-0005 follow-ups)

**Page updated (1):** `validation-routing-standalone.md`

**Changes:**
- Added `## Layered scope` section after "Source Authority", documenting the two-layer split from ADR-0005: skill body layer (SKILL.md prose + references) must be platform-agnostic (`SHARED-*`/`GENERAL-*` only); template layer (`assets/templates/`) MAY embed platform-specific format if the skill `name` declares that target. The `name` field is canonical — aliasing to escape scoping is itself a violation.
- Rewrote contamination signal list to scope `${CLAUDE_SKILL_DIR}`, `paths:`, `globs:` bullets to "skill body or neutral-skill templates" rather than blanket-forbidding everywhere.
- Qualified the "Common Validation Mistakes" bullet about `.claude/rules/` references: applies to skill prose and neutral-skill templates only; Claude-targeted-skill templates (`init-claude`/`improve-claude`) MAY reference `.claude/rules/` per ADR-0005.

**Why:** CF-GOV-001 and CF-GOV-004 mandated follow-ups from ADR-0005 (issues #98 / XC-1).

---

## 2026-05-02 — Ingest: pi-context-zone (Smart/Warm/Dumb zone framework)

**Page added (1):** `pi-context-zone.md` — 99 lines.

**Source compiled:** `docs/context-engineering/pi-context-zone-github.md` (Dex Horthy's HumanLayer Smart/Warm/Dumb zone framework, 40%/70% thresholds, MRCR v2 model-by-model resilience data).

**Why:** Q1/Q2 of the 2026-05-02 alignment-audit grilling round established the smart-zone framework as one of five doctrinal anchors for the audit. The framework was previously embedded only inside `[[context-engineering]] § Dumb Zone` and `[[harness-engineering]] § The Dumb Zone`; promoting it to a dedicated page provides a stable, citable wiki anchor for audit findings and prevents drift across the two embedding pages.

**Cross-references:** Page links into `[[context-engineering]]`, `[[context-rot]]`, `[[harness-engineering]]`, `[[progressive-disclosure]]`, `[[long-context-lost-in-middle]]`, `[[rpi-workflow]]`, `[[claude-code-subagents]]`. Index updated under "Foundational Concepts" between `[[context-rot]]` and `[[progressive-disclosure]]`. Total wiki pages: 38 → 39.

---

## 2026-05-02 — RAG → Wiki migration (ADR-0004)

**Pages updated (4):** `compliance-routing.md`, `validation-routing-claude.md`, `validation-routing-cursor.md`, `validation-routing-standalone.md`.

**Change:** Removed `search_docs(...)` invocations and "Recommended Search Queries" sections. Replaced with "Direct Read Paths" pointing at wiki pages first, then `docs/` fallback, then concrete in-repo examples — aligned with the new wiki-first lookup contract in `.claude/rules/wiki-routing.md`.

**Why:** Per ADR-0004, the RAG MCP server (`rag-knowledge-base`) is deleted; agents now navigate the wiki by `[[link]]`/slug rather than semantic search.

---

## 2026-05-01 — Batch ingest: new docs directories

**Source directories scanned:**

- `docs/agent-protocols/` (6 files)
- `docs/agentic-engineering/` (5 files)
- `docs/context-engineering/` (9 files)
- `docs/harness-engineering/` (3 files)
- `docs/human-layer-project/` (1 file)
- `docs/long-context-research/` (1 file synthesized from 4 variants)
- `docs/spec-driven-development/` (1 file synthesized)
- `docs/structured-outputs/` (4 files)
- `docs/tool-calling/` (4 files)
- `docs/claude/` (2 files)

**Excluded:** `docs/agents/` (project-internal operational docs), `claude-cookbook-anthropic.md` (API reference, no conceptual content), `docs/claude/prompting-best-practices.md` (absorbed into existing prompt-engineering.md)

**Pages created (8):**

| Page | Sources | Key content |
|------|---------|-------------|
| `agent-protocols.md` | 5 files | MCP + A2A ecosystem, M×N problem, ACP merger, ANP, decision framework |
| `human-agent-collaboration.md` | 1 file | Fluid collaboration, dynamic roles, intertwinement/fluidity metrics |
| `harness-engineering.md` | 5 files | Harness as OS, 52.8→66.5% evidence, five pillars, long-running agent patterns |
| `rpi-workflow.md` | 3 files | Research→Plan→Implement→Review, leverage model, FIC, phase artifacts |
| `long-context-lost-in-middle.md` | 1 file | U-shaped positional bias, empirical benchmark data |
| `spec-driven-development.md` | 1 file | SDD methodology, three adoption levels, tooling landscape |
| `structured-outputs.md` | 5 files | JSON schema enforcement, strict tool use, tool_search, programmatic tool calling |
| `human-layer.md` | 1 file | HumanLayer/CodeLayer architecture, approval loops, daemon orchestration |

**Pages updated (4):**

| Page | What was added |
|------|----------------|
| `context-engineering.md` | Dumb zone (40% threshold), dead context, memory scopes/types, 1M token caveats |
| `progressive-disclosure.md` | Phase-based loading, index-first pattern, context trigger system |
| `agent-best-practices.md` | Harness > model choice evidence, MCP server gotchas |
| `subagents.md` | Context firewall pattern, FIC-based compaction role |

**Index updated:** Added sections "Agentic Engineering" (4 pages) and "API & Tooling" (1 page); expanded "Agent Architecture" (+2 pages); expanded "Research" (+1 page). Count: 30 → 38.

---

## 2026-04-19 — Phase 8: RAG & wiki hardening

**Source**: `docs/compliance/normative-source-matrix.md` (bundle definitions at lines 261-306)

**Pages created:** 4 routing pages under `Compliance & Validation`

- `compliance-routing.md` — master routing decision table (scope → bundle → sources → queries)
- `validation-routing-claude.md` — Claude plugin scope routing guide
- `validation-routing-cursor.md` — Cursor plugin scope routing guide
- `validation-routing-standalone.md` — Standalone scope routing guide

**wiki/knowledge/ added to RAG `docs` collection** via `rag.config.yaml` update. Reindexed via `uv run --project rag python -m rag index --config rag.config.yaml`.

**Pages updated:** `index.md` — added `## Compliance & Validation` section; count updated 26 → 30.

---

## 2026-04-18 — Batch ingest from docs/

**Source directories scanned:**

- `docs/analysis/` (16 files)
- `docs/claude-code/` (9 files)
- `docs/cursor/` (13 files)
- `docs/general-llm/` (10 files)
- `docs/shared/` (8 files)
- `docs/compliance/` (4 files + reports)

**Pages created:** 26 content pages + index.md + log.md

**Categories:**

- Foundational Concepts: 4 pages (context-engineering, context-rot, progressive-disclosure, prompt-engineering)
- Agent Architecture: 5 pages (evaluating-agents-paper, agent-workflows, subagents, agent-configuration-files, agent-best-practices)
- Claude Code Platform: 5 pages (skills, hooks, plugins, memory, subagents)
- Cursor IDE Platform: 7 pages (rules, skills, subagents, plugins, hooks, mcp, tools)
- Agent Skills Standard: 2 pages (agent-skills-standard, skill-authoring)
- Research: 3 pages (persuasion-in-ai, multilingual-performance, whitespace-and-formatting)

**Method:** Parallel explore agents extracted structured knowledge from all source docs; pages synthesized as concept-oriented knowledge (not 1:1 source summaries) with cross-references via `[[knowledge-links]]`.

**Excluded:** `docs/plans/` (historical design documents per project convention)

---

## 2026-04-18 — Depth expansion pass

**Reason:** Initial batch ingest pages were unconsciously capped at ~60-113 lines due to reference file conventions bleeding into wiki authoring. Wiki pages have no line limit per wiki/CLAUDE.md.

**Pages expanded (10 of 26):**

| Page                        | Before | After | Key additions                                                                                |
| --------------------------- | ------ | ----- | -------------------------------------------------------------------------------------------- |
| claude-code-hooks.md        | 83     | 266   | Complete 22-event lifecycle table, advanced control patterns, async hooks, security patterns |
| skill-authoring.md          | 113    | 181   | Eval-driven iteration, description optimization, script conventions, multi-model testing     |
| claude-code-subagents.md    | 89     | 168   | Agent Teams (experimental), effort levels, session-scoped hooks, team sizing                 |
| claude-code-plugins.md      | 96     | 153   | Namespace isolation, marketplace format, plugin security constraints, $ARGUMENTS             |
| cursor-mcp.md               | 83     | 144   | Full protocol capabilities, OAuth detail, tool approval, MCP Apps                            |
| prompt-engineering.md       | 71     | 119   | Quantitative benchmarks table, token budget, automated optimization, Reflexion               |
| multilingual-performance.md | 74     | 113   | High-overhead languages, internal English thinking, self-translate strategy, Sabiá-2         |
| subagents.md                | 65     | 102   | System prompt structure, 10 anti-patterns, confidence filtering, community patterns          |
| evaluating-agents-paper.md  | 59     | 90    | Per-model data table, AGENTBENCH methodology, tool mention effects                           |
| context-engineering.md      | 59     | 76    | Implementation strategies detail, Ball of Mud anti-pattern, instruction budget               |

**Total:** 2138 → 2758 lines (+29%), 16 pages unchanged (already adequate)

---

## 2026-05-22 — Claude & Cursor docs re-sync

**Reason:** The vendor-doc mirrors under `docs/claude/`, `docs/claude-code/`, and `docs/cursor/` were re-synced against current upstream after ~3 weeks of drift (see ADR-0010 — these mirrors are now living, not immutable). The 10 wiki pages compiled from them were refreshed to match.

**Pages refreshed (10):**

| Page                   | Key updates                                                                                          |
| ---------------------- | ---------------------------------------------------------------------------------------------------- |
| claude-code-hooks.md   | 7 new hook events (Setup, UserPromptExpansion, PostToolBatch, PermissionDenied, TaskCreated, CwdChanged, FileChanged), Windows PowerShell tool, `mcp_tool` hook type |
| claude-code-memory.md  | `CLAUDE.local.md` layer, "When to add to CLAUDE.md", reordered load-order table                      |
| claude-code-plugins.md | Background monitors, default settings, community-marketplace rename                                  |
| claude-code-skills.md  | Bundled-skills set refreshed (`/code-review` added, `/simplify` dropped), new frontmatter fields      |
| prompt-engineering.md  | "Prompting Claude Opus 4.7" section, `effort` parameter, adaptive thinking, prefill deprecation       |
| cursor-hooks.md        | `workspaceOpen` App-lifecycle hook, Hook categories framing                                          |
| cursor-plugins.md      | `workspaceOpen` hook usage, Hooks reference; Extension API removed upstream                           |
| cursor-rules.md        | Glob pattern examples subsection                                                                     |
| cursor-skills.md       | `paths` frontmatter field, file-scoping, nested directories, `/migrate-to-skills`                     |
| cursor-tools.md        | Terminal AppArmor 0.6.0 + Landlock v3 + auto-run renames; worktrees Agents-Window restructure         |

**Note:** `docs/claude/claude-interaction-guide.md` and `docs/claude/prompting-best-practices.md` were deleted — Anthropic consolidated its prompt-engineering pages upstream into one page; `docs/claude-code/claude-prompting-best-practices.md` is the surviving single mirror. The earlier log reference to the now-deleted file is left intact as historical record.

**Method:** Two parallel subagents refreshed the 10 pages from the re-synced source docs following the `wiki-ingest` compile methodology; `**Sources**` lines reconciled against `docs/analysis/`.

## 2026-08-02 — Subagent-nesting correction (falsified claim)

**Reason:** A capability probe during an orchestrate design session empirically disproved a claim carried by both the mirror and two wiki pages: that a subagent cannot spawn another subagent. On Claude Code 2.1.220 a subagent spawned a nested subagent successfully, confirmed by harness-written metadata (`parentAgentId`, `spawnDepth: 2`) rather than agent self-report. A tool-restricted subagent whose `tools:` list includes `Agent` nests; one that omits `Agent` has no such tool. Upstream now documents this in a dedicated section, so the mirror was re-synced.

**Source re-synced (1):** `docs/claude-code/subagents/creating-custom-subagents.md` — 1300 → 1251 lines; the "Subagents cannot spawn other subagents" claim is gone, replaced by the "Let subagents spawn their own subagents" section (default 3 layers below the main conversation; `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` configurable as of v2.1.217; `1` disables; v2.1.172–v2.1.216 nested at up to 5 layers with no override).

**Pages refreshed (2):**

| Page                       | Key updates                                                                                          |
| -------------------------- | ---------------------------------------------------------------------------------------------------- |
| claude-code-subagents.md   | "Key Constraint" section replaced by "Nested subagents" (depth limit, env var, version history, how to keep a subagent read-only); `Agent(agent_type)` section corrected — the allowlist syntax is main-thread-only, but bare `Agent` in a subagent's `tools` does enable nesting |
| subagents.md               | Cross-platform comparison table: the `Nesting` row no longer claims Claude Code cannot nest           |

**Known remaining drift:** `docs/claude-code/env-var-ref.md` still lacks `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`. A re-sync attempt was reverted because the upstream env-vars page exceeds the fetch limit and returned a truncated table (68 of 172 variables); the mirror was restored from `HEAD` rather than degraded. The authoritative statement about the variable lives in the re-synced subagents page.

**Method:** Empirical probe first (nested spawn at `tools: *` and at a restricted `tools: Read, Agent`, plus a negative control on `orchestrate:investigator-standard`), harness metadata verified in `~/.claude/projects/*/subagents/*.meta.json`, then upstream re-sync and manual page correction in the main thread.
