# Migrate to Heman Dev v3

1. Finish an active v2 job on its current branch or preserve its commits and pending edits before changing the installed skill. Existing `.cursor/work.md` notes and v2 workspaces need manual reconciliation. Keep those notes until the old job is resolved.
2. Run `python3 skills/heman-dev/scripts/install.py install` from a stable checkout. Resolve any reported conflict by inspecting the existing link or directory. The installer preserves it. Run the same script with `doctor` and confirm that the target client can actually invoke the skill.
3. Start fresh coding jobs in session worktrees. Use the host adapter when a fresh linked workspace is supplied. For repositories without configured remote default metadata, pass the explicit base.
4. Use compact `status` and the session ID for recovery. Explicitly approve the proposal or plan you intend to advance. Use `resume` to inspect interrupted work.
5. For GitHub cleanup, record the pull request and its exact submitted head at ship time. Only clean up after merge is verified. Fork PRs or host-owned workspace retirement require host or operator handling.

Read [workspace operations](../skills/heman-dev/references/workspace.md) for the command reference. Check Cursor's existing worktree setup before using it with a private repository. Its legacy environment bootstrap is a repository-local setting.
