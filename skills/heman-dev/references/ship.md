# Ship and merge

The `heman-dev` core owns delivery approval. Work from the job branch and
confirm the target base. Use the repository's required checks and review gates.

For explicitly authorized autonomous tasks, apply [autonomous delivery](autonomous-delivery.md) in addition to these gates. Recorded authorization can satisfy the merge authorization requirement only for eligible ordinary changes. For owner-sensitive-v1 also require the separate signed task and current operator evidence before each write. Recheck the exact head after every update.

## Ship

- Verify every plan item and map spec requirements to passing checks. Retain existing tests, coverage floors, hooks and security scans.
- Run the full suite locally except for the reviewed root README and confirmed guide profiles in [delivery performance](workflow.md#delivery-performance). Always run applicable type, lint, dependency, security and secret scans. Record actual commands and follow up on failures before opening a ready PR.
- Follow the [independent review procedure](independent-review.md). Missing or stale independent approvals block shipping and merge.
- After independent approval, push the job branch and create the pull request with risk, review notes and evidence. Record the PR in session state.

## Merge and cleanup

- Revalidate independent approval against the current target, base and head. Confirm explicit merge authorization, required CI, eligible review state and repository protection rules. High-risk changes outside that signed application route need a human to merge. Never bypass CI or review.
- Confirm the provider says the recorded PR merged. Local ancestry alone cannot establish a squash or rebase merge. Require the merged PR's submitted head to match the recorded head.
- Run the cleanup helper from a surviving checkout. It rejects changed worktrees and mismatching branch tips. Remote branch deletion is conditional on the verified tip. Missing already-retired resources are expected during retry.
- Use the host controls for a host-owned workspace after verifying it is safe to retire. If cleanup is blocked, report the exact blocked operation and preserve the affected resources.

Apply the same cleanup to direct GitHub, squash, rebase and merge-commit
merges. Record the PR immediately on publication. If the client is offline,
the next coding start reconciles recorded sessions using the workspace guide.

## Capability and interruption checks

Check the live repository profile before promising an endpoint. Local-only
environments can verify locally. Authorized PR repositories can publish
and monitor with the required ship gates. Without counted review and verified
server-side destination enforcement, retain human merge. Green CI, a head pin
or enabling a repository option cannot substitute for that enforcement.
Reconcile interrupted writes before retrying. If the user withdraws permission,
restrict the operation immediately and reconcile pending provider actions.

Verify the merged commit and expected content for the actual merge method.
Track submitted head, remote retirement, workspace and branch separately.
An attached worktree may be manually managed. Preserve ambiguous ownership
and unique history. Report outstanding cleanup separately from a successful
merge. Retry blocked retirement only after changed evidence or direct request.

## Publication evidence

For initial and replacement publication, enter verify and check the final
committed candidate. After the lead runs the suite, use
`session.py coordinate ID REV verified suite BASE_SHA HEAD_SHA ENV`.
Verify the selected base against the live target before recording evidence.
Resolve active workers and recheck the exact proposed commit before push
and PR recording. A local journal records the lead's attestation. Retain
the command results and independent review separately.

## Verified recovery in 4.0.3

For a lead repair, check remediation authority while shipped. Reserve a PR
attempt with `coordinate ID REV retry DEFECT APPROACH` in the same session.
Append `review` for review corrections. Return to build, reproduce and fix
the defect, then run full verification before committing. Record the
verify transition on that clean commit to bind the reservation. Obtain
fresh independent review, recheck publication authority, push once and
record the matching PR head. If interrupted, inspect the provider before
retrying. Never transfer an existing binding to a changed commit.

The operator adapter reserves in that same journal and consumes its separate
SQLite allowance as an additional limit. Keep the job identity across paths.
Use [recovery](recovery.md) if a push succeeds but recording is interrupted.
An unresolved repair blocks further publication, merge and retirement.

Before retiring even a host-managed checkout verify the provider's merge
commit on the live target and reconstruct the intended integrated tree with
the cleanup helper. It records the verified result and tree before returning
a host ownership gate. Require both before requesting host retirement.
Missing Git merge-tree support, unresolved conflicts, ambiguous rewritten
history or mismatched evidence preserve the work. Recheck after recovery.

On abort and after merge, inspect the branch reflog and the worktree's own
HEAD reflog before retirement. Preserve any unique detached history. A
durable local branch, tag or archive ref may retain a detached commit.
Never discard a branch rewind, assume a remote tracking ref is permanent
or expire reflogs to pass cleanup. Apply the same checks for host handoff.

## Confirmed guide delivery

Only after separate owner enrollment in trusted instructions and operator
installation, use this route for a new heman-skills main hotfix to ordinary
prose in one existing situational README for meeting-followup, exec-summary
or star-story-bank with only its exact SKILL.md version update. Never split
work. Authorization, security, operator, CI, policy, instructions, sensitive
or uncertain changes remain manual, including adoption of this route.

Start with `--scope "selected-confirmed-v1 EXACT_TASK" --operation publish --operation remediate --eligible-merge --expect-endpoint merge`.
Check grant and next immediately. Obtain fresh independent approval of the
exact main base, head and tree before using the focused guide checks in
[delivery performance](workflow.md#delivery-performance). Require full local
verification otherwise. Always require all security checks and full GitHub CI. Follow the
trusted selected operator procedure with mode confirmed. Attest before
publication, check after CI, then deliver once at monitor-and-check-merge
with exclusive main. The owner personally reviews the diff and chooses
**Approve and merge** on the Mac. Never answer for them. Stop on cancellation,
drift or missing evidence. Reconcile any interruption without repeating a
started job. Verify counted approval, gate, squash parent, tree and receipt
before branch retirement, session cleanup and watcher verification.
