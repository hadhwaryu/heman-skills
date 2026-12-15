# Session decisions and migration

Use the installed session helper. The lead records a decision only after
matching the trusted instruction to the job, repository, target and scope.
A journal is a local record, never proof of authority by itself. Keep the
source, objective, exclusions, endpoint and any later direct authorization in
the plan. Do not store credentials or copy raw messages into decisions.

## Read before changing

Inspect `status ID` for the current revision, starting at 1. A stale revision
rejects a decision. Stop affected work immediately on receiving a hold,
including work already dispatched. Reconcile external actions already in
flight before any retry. A lock conflict does not cancel the user's hold.
Suspend work immediately, then retry the decision after the writer releases
the lock and confirm it persisted. Check the current revision first. A
replacement push requires both publish and remediate through verification.

```sh
session.py decide ID hold --revision 1 --reason 'Pause requested during CI'
session.py decide ID restrict --revision 2 --operation merge-request --reason 'Leave PR open'
session.py decide ID release --revision 3 --reason 'User resumed PR work only'
```

- `hold` suspends the job, including cleanup. Neither status nor resume lifts it.
  While held, record a confirmed worker termination with
  `coordinate ID REV stop KEY` at the current revision. This closes the
  assignment without accepting its result or resuming the job.
  Use `release` only on explicit resumption. It cannot clear restrictions.
- `restrict` removes one automatic operation for the job. For local-only work
  use `decide ID local-only --revision N --reason 'User requested local only'`
  to block publish, remediate, merge-request and remote retirement atomically.
  Recheck `next` and `check-delivery` before acting. Never
  treat a raw delivery_authorization record as effective permission.
- `note` records resolved decisions or an in-scope clarification. It adds no
  authority. Use `narrow` when a material scope change invalidates the
  automatic grant. This conservatively disables all automatic delivery on
  the job. Follow the direct instruction path only when explicitly authorized
  anew. Do not reset expiry, remove history or start a second session.
- Each decision advances the journal revision. Notes and delivery restrictions
  leave local assignments intact. On a partial change use `narrow --affected
  mobile`, repeating --affected for each impacted assignment key. Without keys
  all active assignments become stale. The restriction on automatic delivery
  applies to the whole job in either case. Finish unaffected work at its original
  assignment revision or the current journal revision. A hold invalidates all
  active work even after release. Confirm each worker stopped before recording
  stop at the current revision and reissuing authorized work under fresh IDs.
- Before verified or reuse, refresh the relevant base tracking ref if applicable.
  Both operations require a clean worktree and match local Git HEAD and the
  selected base ref. Older records without a selected ref require unambiguous
  local evidence. These local checks cannot attest a live provider target or
  validate the operator's environment label. Recheck both independently.

The reason must be printable, nonblank and at most 1000 characters. A write
that would exceed the one MiB journal limit fails without replacing the
record. Stop the affected operation if a restriction cannot be saved.

## Reuse after a clarification

Use `note` only for a clarification that leaves the tested requirements
unchanged. A changed requirement is never grounds for reuse. When `next`
or `local_status` says `reuse-candidate`, inspect the intervening notes
and original suite. Confirm identical requirements, checks, dependencies,
environment and target, and refresh the base. If uncertain or fresh tests
are required, run them. Otherwise use the current revision and original
values with `coordinate ID REV reuse suite BASE_SHA HEAD_SHA ENV`, then
inspect `next`. This confirms prior results without claiming a new run.
It cannot restore permissions or replace independent review.

A hold, scope change, restriction, new assignment or retry breaks this
shortcut. A dirty checkout or changed revision of the code needs verification.
For direct delivery record the decision outside the verified tree where
allowed. If a required tracked plan edit changes the candidate, reverify.

## Version boundaries

Inspect v3, 4.0.0 (schema 4), 4.0.1 (schema 401) and 4.0.2 (schema 402) sessions with status.
New and explicitly migrated sessions use schema 403 to fence out older
writers. Before changing a legacy job verify its ownership, approvals and
holds, stop old clients and migrate once from a surviving checkout. Migration
preserves the existing grant, timestamps, phase, decisions and evidence.
No implicit migration on a read or unrelated start. Unknown versions are
inspection-only. Never downgrade by editing JSON.

Migrating 402 preserves its retry ledger and reservations. Do not supply
new totals for 402. Old verification flags cannot stand in for lead evidence.
In verify, run the full checks and record fresh evidence after migration.
In spec or plan, record the current document before approval.

For older schemas reconcile prior attempts against the plan, journal, PR and
operator ledger. Supply verified totals for both shared budgets in the same
command, for example `session.py migrate ID --pr-used 2 --review-used 1`.
Each total must be 0–3 and at least all recorded usage. Count the same
correction once per applicable budget, even when recorded in two ledgers.
If either total is unknown, `session.py migrate ID` closes both budgets
conservatively. This still permits recovery of an already pending repair and
verified retirement. A repeated migration cannot refill budgets. Preserve
per-defect history and do not retry a defect whose prior usage is unknown.

Strict and interactive grants support `next` with an empty operation list.
They cannot authorize automatic delivery. Continue only under the user's
direct instructions and applicable gates.

The permanent regular file `lock` prevents 3.x clients from acquiring their
legacy lock directory. Never remove this file. A pre-existing 3.x directory
lock blocks migration. Verify its writer stopped before any manual recovery.
A killed 4.0 writer may leave a `writer.lock` directory. Confirm the process
has stopped and inspect state before clearing only that directory. Rerun
migration if interrupted after the permanent file was created. Journal
replacement is atomic. An incompatible or damaged record requires inspection.

For a manually attached clean detached checkout use both `--host-workspace`
and `--manual-attachment`. Confirm the actual owner before retirement. The
helper preserves such workspaces until safely retired outside the helper.
A merged PR with a blocked cleanup remains recorded. Automatic reconciliation
skips repeated retirement attempts. Recheck ownership and evidence before
explicitly retrying `cleanup ID` from a surviving checkout.

Before migrating an older feature with a pending promotion, verify the
original proposal and reconcile the interrupted rename using the trusted
prior helper. If still on the original branch with no rename, confirm the
approval and retry that promotion with the prior helper. After a rename,
resume the original job. Stop the prior writer again and inspect the
journal before migration. Never synthesize an approval digest. An
unresolved promotion blocks migration without changing the journal.
