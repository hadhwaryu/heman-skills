# Recover without restarting the job

Use session.py status first. Match repository, task, ownership and revisions.
On coding resume reconcile recorded PRs from a surviving checkout. Check the
provider for an existing branch or PR before retrying an interrupted write.
Record a matching PR once. If its head differs, preserve the workspace,
investigate the new commits and repeat affected verification and review.
Never blindly repeat a push or accept an unverified replacement head.

## Lead coordination journal

Run these with the installed session.py. Use the current revision from status.
Keys are short lowercase identifiers. Map files, outputs, fixtures, ports and
other shared resources to stable unique keys in the plan. Never log secrets.
The journal records observations. The host controls actual workers.

```sh
session.py coordinate ID 1 assign client form port-80
session.py coordinate ID 1 finish client
session.py coordinate ID 1 retry switch reset-state review
session.py coordinate ID 1 verified suite BASE_SHA HEAD_SHA linux
session.py coordinate ID 1 reuse suite BASE_SHA HEAD_SHA linux
```

Reserve resources before dispatch. Use finish after confirming completion
and revision, or stop instead after confirming termination and inspecting
partial edits. A stale result cannot finish. Reissue under a fresh key.
On a global hold suspend externally and reconcile ownership before work
resumes. Record only lead checks against a clean immutable candidate and
specific environment. Reuse only optional matching checks where allowed.
Never use this record to waive a required rerun, provider check or review.

## Retry policy

Identify the defect across phases, preserve evidence and reserve one retry
per distinct correction before editing. Use the same defect key after resume
or worker replacement. Include review for review fixes and pr for published
fixes (automatic for recorded PRs). One reservation consumes one slot in
each applicable ceiling. Keep the operator's durable PR budget in force too.
Three attempts per defect, three review corrections and three PR corrections
are automatic ceilings. Use a lower applicable limit. No new defect resets a shared cap.
A pending check consumes no correction. Wait with bounded polling.

For transient service failures bound timeouts and try at most two further
reads with backoff. Reconcile before any repeated write. For stalled workers
confirm ownership release before replacement. If no new hypothesis or an
exhausted limit remains, stop that path, report evidence and continue
unaffected work. Never treat lack of infrastructure as missing user consent.

## Owner-confirmed prepublication correction

After escalation, the owner may request one more local review correction.
Run the installed helper from a clean, verified checkout on the owner's Mac.
Use the existing session, current revision, original defect and a new approach.

```sh
session.py coordinate ID REV owner-review DEFECT APPROACH
```

The device owner must personally authenticate the exact request. Never enter
credentials for them, automate the prompt or retry a declined request.
A successful operation reserves that correction immediately. Do not also
run retry. Inspect status after interruption. The history and count remain
intact. Return to build, reproduce the defect, test the correction, verify
and get fresh independent review. Single consent cannot be reused. The per-defect and published PR
ceilings remain fixed. No release, publication or merge permission changes.

### Optional owner batch

Only when the owner explicitly requests a batch, use owner-batch instead
of owner-review. Authenticate on the Mac once for up to three corrections
on this task in 24 hours, including the first. Do not automate the prompt.
For the second and third corrections use continue-review without another
prompt. Never loop after exhaustion or silently start another batch.

```sh
session.py coordinate ID REV owner-batch DEFECT APPROACH REVIEWER HEAD
session.py coordinate ID REV continue-review DEFECT APPROACH REVIEWER HEAD
```

Each command reserves one named correction and invalidates verification.
First run the full suite, record current evidence and obtain fresh independent
review of the entire candidate. Use the actual reviewer's bounded lowercase
identifier and full reviewed head. Retain the original identity, verdict and
findings outside the commit. The lead attests to those facts. The identifier
alone cannot establish a verdict. Stop correcting when approved.

Require the same repository, session, revision, branch, target and base.
Each continuation must descend from the previous reviewed commit. A hold,
scope revision, changed base, expiry or exhausted batch stops continuation.
The per-defect and PR ceilings still apply. Approval to correct code cannot
authorize delivery, self-review or a sensitive merge.

## Lead replacement of a recorded PR

Confirm the live PR and check remediation authority in shipped. Reserve
`coordinate ID REV retry DEFECT APPROACH` before editing. Add `review` for
review corrections. Return to build and run the affected tests and full
verification. Commit the correction and transition to verify with a clean
worktree. This binds one reservation to that exact descendant of the recorded
PR head. Record passing checks with `coordinate ID REV verified suite
BASE_SHA HEAD_SHA ENV` in verify before any publication. An operator reservation supersedes an outstanding lead reservation.
Neither path refunds attempts.

- If verify began before commit, `bind-verified-candidate` requires fresh
  checks on the clean commit and `coordinate ID REV verified suite BASE_SHA
  HEAD_SHA ENV` in verify. Reuse cannot bind a new candidate.
- `reserve-retry` requires an authorized new attempt before changing the
  candidate. `retry-limit` ends automatic corrections. For
  `reconcile-candidate`, preserve changes and investigate drift. A bound
  reservation cannot move to a different commit, even after another cycle.
- Obtain fresh independent review, recheck publication authority and live
  identity, push the exact candidate and record the matching PR immediately.
  Recording consumes the binding. If interrupted, first check the provider
  and record an already matching head without repeating the push.

## Interrupted operator publication

A pending repair keeps its original session, PR, base, old head and candidate.
Stop competing writers and inspect the provider before any new push. The
verified direct-child fix must be the clean local HEAD. If the same open PR
now reports that exact candidate at the reserved base, use
`session.py recover-repair ID FIX_SHA` to record it without republishing.
Run next and resume monitoring. If a human already merged the exact fix,
recover-repair verifies the merge result against the target before recording.
Then reconcile normally. For an advanced base with an open PR, preserve
the pending entry and obtain fresh independent review before any further
operation. After verifying the full replacement and recording independent
review against that exact new base, the trusted lead may supply
`--reviewed-base SHA` to recover-repair or cancel-repair. This reconciles
local state only and grants no write authority. Never rewrite the reserved base or release an uncertain push. If the push definitively failed, confirm no
in-flight attempt remains and verify the old head before explicitly using
`session.py cancel-repair ID FIX_SHA`. The attempt stays spent. Preserve
conflicting heads or changed bases for independent reconciliation.
After cancellation, `next` reports `retry-limit` when exhausted or
`replan-preserved-fix` while capacity remains and the
unpublished commit remains at HEAD. Keep the recorded PR unchanged.
Inspect the preserved work and confirm the next authorized action. For a
distinct correction follow the lead replacement procedure above. Avoid
automatic merge or any repeat of the cancelled push.


## Publication readiness

- `resolve-workers` requires completion or confirmed termination of active
  assignments before the lead records the suite.
- `verify-candidate` requires fresh lead evidence on a clean checkout. Initial
  publication and replacement both recheck base, HEAD, revision and the suite
  at publication and PR recording. Optional check reuse cannot replace it.
- A local-only restriction still permits local guidance after grant expiry.
  It grants no remote authority. Exhausted remediation blocks new attempts.
  A reserved operator may still recheck the exact pending clean fix.
