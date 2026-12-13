# Ship and merge

The `heman-dev` core owns delivery approval. Work from the job branch and
confirm the target base. Use the repository's required checks and review gates.

For explicitly authorized autonomous tasks, apply [autonomous delivery](autonomous-delivery.md) in addition to these gates. Recorded authorization can satisfy the merge authorization requirement only for eligible ordinary changes. Recheck the exact head after every update.

## Ship

- Verify every plan item and map spec requirements to passing checks. Retain existing tests, coverage floors, hooks and security scans.
- Run the full suite and applicable type, lint, dependency, security and secret scans. Record actual commands and follow up on failures before opening a ready PR.
- Review the diff against base and the intended scope. Use an independent reviewer when available. Bugbot is an optional reviewer. A fresh-context code review must cover correctness, failure cases, compatibility and security if Bugbot is unavailable. High-risk changes require independent and human review.
- Update living docs and archive the completed plan in the submitted branch. Commit only intended files. Push the job branch and create the pull request with risk, review notes and evidence. Record the PR in session state.

## Merge and cleanup

- Confirm explicit merge authorization, required CI, eligible review state and repository protection rules. High-risk changes need a human to merge. Never bypass CI or review.
- Confirm the provider says the recorded PR merged. Local ancestry alone cannot establish a squash or rebase merge. Require the merged PR's submitted head to match the recorded head.
- Run the cleanup helper from a surviving checkout. It rejects changed worktrees and mismatching branch tips. Remote branch deletion is conditional on the verified tip. Missing already-retired resources are expected during retry.
- Use the host controls for a host-owned workspace after verifying it is safe to retire. If cleanup is blocked, report the exact blocked operation and preserve the affected resources.
