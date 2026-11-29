# Claude Code Worktrees

**Summary**: CLI-native git-worktree isolation in Claude Code: the --worktree/-w flag, base-branch selection (worktree.baseRef, PR/MR worktrees), .worktreeinclude, resuming worktree sessions, isolation enforcement, subagent worktree isolation, change-aware cleanup, and non-git VCS hooks.
**Sources**: parallel-sessions-worktrees.md, creating-custom-subagents.md
**Last updated**: 2026-11-29
---

A git worktree is a separate working directory with its own files and branch that shares the same repository history and remote as the main checkout (source: parallel-sessions-worktrees.md). Running each Claude Code session in its own worktree means edits in one session never touch files in another, so Claude can build a feature in one terminal while fixing a bug in a second (source: parallel-sessions-worktrees.md). Everything on this page assumes a git repository; for other version control systems, see [Non-git version control](#non-git-version-control) (source: parallel-sessions-worktrees.md).

## File isolation versus work coordination

Worktrees are deliberately distinct from [[claude-code-subagents]], [[claude-code-agent-teams]], and cross-session messaging: worktrees isolate **file edits**, while subagents split work up inside one session and cross-session messaging lets Claude pass findings between the sessions in your worktrees (source: parallel-sessions-worktrees.md). The two approaches compose rather than compete — subagents can run inside worktrees — but they solve different problems, so reach for worktrees when the concern is files colliding and for subagents/teams when the concern is who does which task (source: parallel-sessions-worktrees.md). These parallel-execution patterns are the file-isolation substrate underneath the orchestration approaches described in [[agent-workflows]] (source: parallel-sessions-worktrees.md).

## Start Claude in a worktree

Pass `--worktree` or `-w` to create an isolated worktree and start Claude in it (source: parallel-sessions-worktrees.md). By default the worktree is created under `.claude/worktrees/<value>/` at the repository root, on a new branch named `worktree-<value>` (source: parallel-sessions-worktrees.md).

```bash
claude --worktree feature-auth
```

Running the command again with a different name in another terminal starts a second isolated session (source: parallel-sessions-worktrees.md). If the name is omitted, Claude generates one such as `bright-running-fox` (source: parallel-sessions-worktrees.md).

```bash
claude --worktree
```

During a session you can also ask Claude to "work in a worktree" and it creates one with the `EnterWorktree` tool (source: parallel-sessions-worktrees.md). Once in a worktree, Claude can switch directly to another one under `.claude/worktrees/` by calling `EnterWorktree` with the target path, and the previous worktree stays on disk untouched (source: parallel-sessions-worktrees.md). The `EnterWorktree`/`ExitWorktree` tools are how Claude moves between isolated checkouts during a session (source: parallel-sessions-worktrees.md). Entering a path outside the repository's `.claude/worktrees/` directory asks for your approval first, and neither an `EnterWorktree` permission rule nor "don't ask again" suppresses that prompt; only `bypassPermissions` mode does (source: parallel-sessions-worktrees.md). If `permissions.blockWritesOutsideWorkingDirectories` is on, Claude Code removes both worktree tools; start the session with `claude --worktree` (or a background session with `claude --bg --worktree`) instead (source: parallel-sessions-worktrees.md). Hooks keep `${CLAUDE_PROJECT_DIR}` at the project root after Claude enters a worktree; the hook input's `cwd` field follows Claude into the worktree (source: parallel-sessions-worktrees.md).

Interactive runs require workspace trust: if you haven't run `claude` in the directory before, `--worktree` exits with an error prompting you to run it once and accept the trust dialog (source: parallel-sessions-worktrees.md). Non-interactive runs with `-p` skip the trust check, so `claude -p --worktree` proceeds without it; this corrects the earlier claim that the error also applied with `-p` (source: parallel-sessions-worktrees.md). A worktree is a fresh checkout, so install dependencies or run the project's setup there (source: parallel-sessions-worktrees.md). Adding `.claude/worktrees/` to `.gitignore` keeps worktree contents from appearing as untracked files in the main checkout (source: parallel-sessions-worktrees.md).

## Choose the base branch

Worktrees branch from the repository's default branch, so they start from a clean tree matching the remote (source: parallel-sessions-worktrees.md). The default `"fresh"` base fetches the default branch when the repository hasn't been fetched in the last 24 hours, capped at five seconds, and uses the cached ref if the fetch fails; the fetch never waits for a password or passphrase (source: parallel-sessions-worktrees.md). If no remote is configured, or `origin/HEAD` isn't cached and can't be fetched, the worktree falls back to the current local `HEAD` (source: parallel-sessions-worktrees.md).

To always branch from local `HEAD` instead, set `worktree.baseRef` to `"head"` in settings (source: parallel-sessions-worktrees.md). Setting `baseRef` to `"head"` makes new worktrees carry unpushed commits and feature-branch state, which is useful when isolating subagents that need to operate on in-progress work (source: parallel-sessions-worktrees.md). The setting accepts only `"fresh"` (the default) or `"head"`, not branch names; inside a worktree `"head"` resolves to that worktree's `HEAD` (source: parallel-sessions-worktrees.md). To start from a specific existing branch, create the worktree with git directly (source: parallel-sessions-worktrees.md).

```json
{
  "worktree": {
    "baseRef": "head"
  }
}
```

To branch from a specific pull request or merge request, pass the number prefixed with `#`, a GitHub pull request URL, or a GitLab merge request URL (source: parallel-sessions-worktrees.md). Claude Code ignores the host in a URL and picks the fetch path by `origin`'s host (`pull/<number>/head` on github.com, `merge-requests/<number>/head` on gitlab.com), then creates the worktree at `.claude/worktrees/pr-<number>` (source: parallel-sessions-worktrees.md). Quote the argument so the shell doesn't treat `#` as a comment (source: parallel-sessions-worktrees.md).

```bash
claude --worktree "#1234"
```

For full control over how worktrees are created, configure a `WorktreeCreate` hook, which replaces the default `git worktree` logic entirely (source: parallel-sessions-worktrees.md). See [[claude-code-hooks]] for the worktree hook events.

## Copy gitignored files into worktrees

A worktree is a fresh checkout, so untracked files like `.env` or `.env.local` from the main repository are not present (source: parallel-sessions-worktrees.md). To copy them automatically when Claude creates a worktree, add a `.worktreeinclude` file to the project root (source: parallel-sessions-worktrees.md).

The file uses `.gitignore` syntax, and only files that match a pattern and are also gitignored are copied, so tracked files are never duplicated (source: parallel-sessions-worktrees.md).

```text
.env
.env.local
config/secrets.json
```

This applies to worktrees created with `--worktree`, to subagent worktrees, and to parallel sessions in the desktop app (source: parallel-sessions-worktrees.md). Note the important exception: when a `WorktreeCreate` hook replaces the default git logic, `.worktreeinclude` is **not** processed, so local config files must be copied inside the hook script instead (source: parallel-sessions-worktrees.md).

## Isolate subagents with worktrees

Subagents can run in their own worktrees so parallel edits don't conflict (source: parallel-sessions-worktrees.md). Ask Claude to "use worktrees for your agents", or set it permanently on a custom subagent by adding `isolation: worktree` to the frontmatter (source: parallel-sessions-worktrees.md). Each subagent gets a temporary worktree; when it finishes, Claude Code checks it with git and can remove it right away if `git status` is clean with no new commits, while a worktree with changed files, untracked files, or new commits stays until it qualifies for the periodic sweep (source: parallel-sessions-worktrees.md). A subagent in its own worktree takes its starting instruction files from the main conversation, and for a worktree in the default `.claude/worktrees/` location it does not load the worktree root's `CLAUDE.md` or `.claude/rules/` even if they differ on that branch (source: parallel-sessions-worktrees.md). A subagent's `Bash`/`PowerShell` commands that resolve to the main checkout fail, and Claude Code blocks commands that redirect git into it (source: creating-custom-subagents.md). A fork spawned through the Agent tool can also pass `isolation: "worktree"` (source: creating-custom-subagents.md). See [[claude-code-subagents]] for the full frontmatter contract.

Subagent worktrees use the same base branch as `--worktree`, so they branch from the repository's default branch unless `worktree.baseRef` is set to `"head"` (source: parallel-sessions-worktrees.md).

## Clean up worktrees

Cleanup on exit depends on whether you made changes (source: parallel-sessions-worktrees.md):

- Claude checks for changed or untracked files, uncommitted work inside checked-out submodules, and new commits; gitignored files such as `.env` do not count, so copy out any you need before exiting (source: parallel-sessions-worktrees.md).
- With a **clean worktree**, an unnamed session has the worktree and its branch removed automatically; a named session prompts instead so you can keep the worktree for later (source: parallel-sessions-worktrees.md).
- If Claude Code finds **another session in the worktree**, the worktree and branch stay even if you choose removal; if the worktree is on a different branch with commits past its starting commit, or its state can't be verified, Claude prompts you (source: parallel-sessions-worktrees.md).
- With **uncommitted changes, untracked files, or new commits**, Claude prompts you to keep or remove the worktree — keeping preserves the directory and branch, while removing deletes the directory and branch and discards those uncommitted changes, untracked files, and commits (source: parallel-sessions-worktrees.md).
- For **non-interactive runs**, worktrees created with `--worktree` alongside `-p` are not cleaned up because there is no exit prompt, and their creation-time lock stays until a later sweep; remove them with `git worktree remove`, running `git worktree unlock` first if git refuses (source: parallel-sessions-worktrees.md).

The asymmetry between automatic and never-automatic cleanup is the load-bearing distinction. Worktrees that Claude created for subagents and background sessions **are** removed by a periodic sweep once they are older than the `cleanupPeriodDays` setting, provided they hold no changed or untracked files, no unpushed commits, and no dirty submodule (v2.1.274+) (source: parallel-sessions-worktrees.md). Worktrees from a `--worktree` session you haven't backgrounded are never swept, and neither are worktrees you made with `git worktree add` outside `.claude/worktrees/` (source: parallel-sessions-worktrees.md). Backgrounding a `--worktree` session turns its worktree into a sweepable background-session worktree (source: parallel-sessions-worktrees.md). Claude Code takes a `git worktree lock` on worktrees it creates for agents and background sessions; the sweep releases locks of dead sessions but never a lock you set yourself (source: parallel-sessions-worktrees.md).

## Reuse a worktree name and resume a session

If a worktree with the name you pass to `--worktree` already exists, Claude Code opens it instead of creating a new one (source: parallel-sessions-worktrees.md). With the default `"fresh"` base, a reopened worktree resets to the default branch only when the sandbox isn't restricting writes, the worktree has no uncommitted or untracked files, it is still on its own branch, and it has no commits of its own or its PR/MR was merged with the remote branch deleted; otherwise it reopens at its old tip (source: parallel-sessions-worktrees.md).

To return to a kept worktree, run `claude --worktree <name> --resume <session-id>` from the main checkout (source: parallel-sessions-worktrees.md). Resuming a session that ended isolated in a worktree returns it to that worktree, for interactive resumes, `--continue`/`--resume` with `-p`, and the Agent SDK; before v2.1.212 a non-interactive resume stayed in the starting directory (source: parallel-sessions-worktrees.md). Claude Code verifies the worktree is still a separate checkout and declines to re-enter one that fails the check; if the directory was deleted it resumes in the launch directory and clears the binding (source: parallel-sessions-worktrees.md).

## How Claude Code enforces isolation

While a session is isolated in a worktree (started with `--worktree` but not `--tmux`, or moved by `EnterWorktree`), Claude Code applies four checks, and the same enforcement covers every subagent spawned from that session (source: parallel-sessions-worktrees.md): it blocks `Edit`/`Write`/`NotebookEdit` targeting the main checkout; blocks Bash, PowerShell, or Monitor commands whose working directory resolves to the main checkout or can't be verified; blocks commands that redirect git into the main checkout via `git -C`, `--git-dir`, `GIT_DIR`/`GIT_WORK_TREE`, or a `cd`; and blocks commands whose text doesn't let it verify that any git stays inside the worktree, a check you cannot turn off (source: parallel-sessions-worktrees.md). The checks read paths and command text and do not track which files a shell command writes, so `cp` or a redirect into the main checkout is governed only by ordinary permissions and sandboxing (source: parallel-sessions-worktrees.md).

## What worktrees share with the main checkout

A worktree shares the repository's `.git` directory, project-scope plugins, and "don't ask again" permission approvals (saved to the main checkout's `.claude/settings.local.json`, so they apply to every worktree and survive its removal) (source: parallel-sessions-worktrees.md). When the worktree has no `.claude/skills` directory at its root, Claude Code loads the main checkout's project skills, agents, and commands (skills read-through requires v2.1.277+) (source: parallel-sessions-worktrees.md). With the sandbox enabled, `git commit` works from the worktree root but fails with an `index.lock` error from a subdirectory by default (source: parallel-sessions-worktrees.md).

## Manage worktrees manually

For full control over worktree location and branch configuration, create worktrees with Git directly, which is useful when you need to check out a specific existing branch or place the worktree outside the repository (source: parallel-sessions-worktrees.md).

```bash
git worktree add ../project-feature-a -b feature-a   # new branch
git worktree add ../project-bugfix bugfix-123        # existing branch
cd ../project-feature-a && claude                     # start Claude there
git worktree list                                     # list worktrees
git worktree remove ../project-feature-a              # remove when done
```

Remember to initialize the development environment in each new worktree: install dependencies, set up virtual environments, or run whatever the project's setup requires (source: parallel-sessions-worktrees.md). This per-worktree setup discipline mirrors the guidance for Cursor's worktree feature in [[cursor-tools]], even though the two platforms use different cleanup mechanisms (source: parallel-sessions-worktrees.md).

## Non-git version control

Worktree isolation uses git by default (source: parallel-sessions-worktrees.md). For SVN, Perforce, Mercurial, or other systems, configure `WorktreeCreate` and `WorktreeRemove` hooks to provide custom creation and cleanup logic (source: parallel-sessions-worktrees.md). Because the hook replaces the default git behavior, `.worktreeinclude` is not processed when you use `--worktree`, so you must copy any local configuration files inside your hook script instead (source: parallel-sessions-worktrees.md).

A `WorktreeCreate` hook can read the worktree name from stdin, check out a fresh working copy (for example via `svn checkout`), and print the directory path so Claude Code uses it as the session's working directory (source: parallel-sessions-worktrees.md). Pair it with a `WorktreeRemove` hook to clean up when the session ends (source: parallel-sessions-worktrees.md). See [[claude-code-hooks]] for the input schema and worktree hook event details.

## Related pages

- [[cursor-tools]]
- [[claude-code-subagents]]
- [[claude-code-agent-teams]]
- [[claude-code-hooks]]
- [[agent-workflows]]
- [[claude-code-memory]]
