# Ship and merge

The `heman-dev` core owns delivery approval. Work from the job branch and
confirm the target base. Use the repository's required checks and review gates.

For explicitly authorized autonomous tasks, apply [autonomous delivery](autonomous-delivery.md) in addition to these gates. Recorded authorization can satisfy the merge authorization requirement only for eligible ordinary changes. Recheck the exact head after every update.

## Ship

- Verify every plan item and map spec requirements to passing checks. Retain existing tests, coverage floors, hooks and security scans.
- Run the full suite and applicable type, lint, dependency, security and secret scans. Record actual commands and follow up on failures before opening a ready PR.
- Follow the [independent review procedure](independent-review.md). Missing or stale independent approvals block shipping and merge.
- After independent approval, push the job branch and create the pull request with risk, review notes and evidence. Record the PR in session state.

## Merge and cleanup

- Revalidate independent approval against the current target, base and head. Confirm explicit merge authorization, required CI, eligible review state and repository protection rules. High-risk changes need a human to merge. Never bypass CI or review.
- Confirm the provider says the recorded PR merged. Local ancestry alone cannot establish a squash or rebase merge. Require the merged PR's submitted head to match the recorded head.
- Run the cleanup helper from a surviving checkout. It rejects changed worktrees and mismatching branch tips. Remote branch deletion is conditional on the verified tip. Missing already-retired resources are expected during retry.
- Use the host controls for a host-owned workspace after verifying it is safe to retire. If cleanup is blocked, report the exact blocked operation and preserve the affected resources.

Apply the same cleanup to direct GitHub, squash, rebase and merge-commit
merges. Record the PR immediately on publication. If the client is offline,
the next coding start reconciles recorded sessions using the workspace guide.
