# Bulk recompile

Use this when many sources changed at once (a mirror re-sync, a currency audit) and most wiki pages cite one of them. The single-source process still defines what a good page edit is; this file adds the fan-out around it.

## Steps

1. **Map pages to changed sources.** List changed and deleted files with `git diff --name-status <base> -- docs` plus `git ls-files -o --exclude-standard docs`, then match each page's `**Sources**:` line against them. Done when every page is in one of three sets: cites a changed source, cites a deleted source, untouched. A page whose main source was deleted is a candidate for deletion; ask the user before deleting it.

2. **Give every page an owner.** Group pages into clusters of about five that share sources, one agent per cluster, so no file has two writers. Pages outside the clusters (routing, compliance, hub pages) still get an owner; "nobody owns it" is how a stale page survives a recompile. `index.md` and `log.md` belong to the orchestrator only. Done when each page is named in exactly one brief.

3. **Write one shared brief** in the scratchpad and point each agent at it, with only its page list and the per-cluster notes in the prompt. The brief carries:
   - what changed and where the summaries of the change live;
   - the edit rules: correct to the source, quote figures exactly, cite every claim, mark a claim with no `docs/` source `(needs verification: no source in docs/)` rather than inventing one;
   - the scope rule: edit only the named pages, never `docs/`, `index.md`, `log.md` or `wiki/CLAUDE.md`, and report anything else;
   - the finish: re-read your own edited pages before reporting, and report per page in a fixed word budget.

4. **Check scope after the agents finish.** `find . -newer <brief> -type f -not -path './.git/*' -not -path './wiki/knowledge/*'` must list nothing an agent touched. Done when every file outside the page lists is accounted for.

5. **Reconcile, then index and log.** Read the reports for cross-page claims two agents wrote differently and check each against its source. Then update `index.md` one-liners for pages whose summary moved, and append one `log.md` entry with the real page counts.

6. **Run `python3 scripts/wiki_lint.py`**, then `/wiki-lint` for the reasoning checks. Done when the script exits 0.
