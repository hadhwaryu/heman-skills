# Operations

## Install and verify

Follow the [installation guide](../README.md#install) from a stable checkout.
The links follow that checkout, so a merge on GitHub alone does not update a
pinned installation. Check for pending edits before updating the source.

```bash
python3 skills/heman-dev/scripts/install.py doctor
```

| Result | What to do |
| --- | --- |
| `ok` | The link resolves to this checkout. Confirm the client can invoke the skill in a fresh conversation. |
| `missing` | Run the installer from the intended checkout. Use `--agent codex`, `--agent claude` or `--agent cursor` to limit the target. |
| `conflict` | Inspect the destination and its source for local edits. A skill pinned to another checkout can work and still report a conflict. The installer preserves it. |

The core loads its own Karpathy guidelines. Keep them out of Cursor’s global rules.
For unfinished v2 jobs, preserve session notes and follow the [migration guide](migration-v3.md).

## Recover a coding session

Run the installed session helper from the affected repository, or pass
`--repo` before the command. Start with `list`, match the branch and workspace,
then use `status <id>` to inspect the session. Stop old writers before explicit
[v3 migration](../skills/heman-dev/references/session-v4.md). Never remove the
permanent regular file named lock. On coding resume reconcile from a surviving
checkout before resuming a still-active session. If rolling back to 3.x,
preserve all 4.0 journals and use a compatible helper to finish them. See the
[workspace guide](../skills/heman-dev/references/workspace.md).

## Ship, merge and recover

1. Run the repository checks and obtain [independent review](../skills/heman-dev/references/independent-review.md)
   for the current target, base and head before opening a PR against `main`.
2. Check GitHub’s `tests`, `security` and `secret-scan` results, resolve review
   threads and revalidate approvals. High-risk paths listed in [AGENTS.md](../AGENTS.md)
   require human review and merge. Bugbot is optional.
3. Confirm GitHub reports the recorded PR merged at the submitted head.
   For a host-owned workspace, check for local work and retire it through
   the host. Run cleanup from a surviving checkout. If interrupted, verify
   the recorded session and retry cleanup. Preserve changed workspaces.
4. To undo a released change, open a revert PR. Verify the stable checkout
   and run doctor again after updating it.

## Optional tools

| Script | Requirements |
| --- | --- |
| [Accessibility audit](../skills/extras/accessibility-engineering/scripts/audit-a11y.sh) | Bash and `npx`. The first run needs network access for pinned axe and pa11y packages. |
| [Idea setup](../skills/extras/idea-refine/scripts/idea-refine.sh) | Bash and write access to create `docs/ideas/` in the working directory. |

See [security](security.md) for credential handling and [the backlog](backlog.md)
for outstanding host checks.
