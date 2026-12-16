# Lead execution loop

For a clear coding request, establish repository, base, lane, risk, requested
endpoint and available delivery capabilities. Use the workspace guide. Resolve
one active job by identity before starting another. If two jobs match, ask
which one. Respect a request for guided checkpoints throughout.

| Checkpoint | Next action and evidence |
| --- | --- |
| Spec | Features require a written spec. Map requirements to tests and promote once approved. |
| Plan | Updates, cleanup and promoted features require an approved plan. Hotfix starts with reproduction. |
| Build | Agree contracts first. Assess delegation, characterize cleanup or demonstrate red tests, implement and integrate. |
| Verify | Lead reruns checks, including shared behavior. Record commands and remaining gaps. Return a verified local result if requested. |
| Publish | Complete checks, archive the plan, commit, obtain fresh independent review and validate current publication authority. |
| Shipped | Record the PR immediately, monitor CI and review. Fix only authorized findings within bounds. Recheck the endpoint. |
| Merged | Verify the submitted revision and result, then reconcile each owned resource. |

## Scale work by impact

For a contained reversible change, put the outcome, affected files, test
and acceptance condition in one short plan where required. For wider impact,
trace affected callers and verify each independent slice. For uncertain or
sensitive effects, pause affected work and resolve risk and authority first.
Reassess when evidence changes, even for a one-line edit.

Use focused checks while iterating. Finish related edits, release metadata
and tracked plan changes before final verification. Aim for one full suite
per stable candidate unless a fresh run is required. Run independent scans
alongside it when safe. A focused check passed means only that the observed
behavior works. Report that milestone separately from full verification,
review and hosted CI. During waits, name the outstanding check once and
update on material changes. Keep required timing and progress reports.

Never reuse results across changed requirements, base, head, dependencies or
environment. If uncertain, verify again. Preserve independent review and CI.

Compare the plan with recorded results,
the current checkout and any provider evidence before repeating work.
In build, resume the first incomplete slice. In verify, inspect both `next`
and `local_status`. Follow the delivery guide for `reuse-candidate`.
A current suite can satisfy the same check once across phase boundaries.
Recheck the environment and live target, and honor any required fresh run.
When resuming publication, check for an existing matching push or PR before
creating one. Revalidate review separately. Never repeat a write just because
the local record is missing.

After each transition inspect actual progress. Use session.py next at delivery
checkpoints. It advises the lead and cannot run or authorize an operation.
If a necessary step is blocked, continue independent work, then report the
specific missing decision, capability or evidence once. Never loop on an
unchanged checkpoint. Revisit it when evidence changes.

A review-ready PR requires the requested checks and review, an accurate
description and a non-draft PR. Distinguish verified implementation, PR
readiness, confirmed merge and completed retirement. For a PR-only request
leave it open. For missing independent review stop before publication.

## Delivery performance

Start a bounded macOS idle-sleep assertion during active coding or CI monitoring
with `/usr/bin/caffeinate -i -t 1200` in a dedicated tool session. Track the
owned process and release it on completion, interruption or a human wait.
Use no display assertion or permanent power changes. Skip when unavailable.
Do not start another guard if the verification runner already covers the work.

Use the nearest regression test while iterating. Run independent scans in
parallel with tests and schedule independent review of the clean committed
candidate while checks run where permitted. Wait for all results. A changed
candidate invalidates the earlier results. Keep a fresh reviewer independent.

In hadhwaryu/heman-skills use the stable environment's Python to run
`tools/verify_delivery.py` from a clean committed worktree. Default to full.
Use a focused profile only after independent approval of the exact main
base, head and tree. Refresh origin/main and confirm full CI is required.
Check the live grant, risk and file scope separately. Choose one route.

- For low-risk selected-docs-v1 edits to the existing root README.md alone,
  use `tools/verify_delivery.py --reviewed-readme-base BASE_SHA`.
- For an enrolled selected-confirmed-v1 hotfix meeting every confirmed guide
  rule in the ship guide, include the existing guide and its exact required
  version in one commit. Obtain independent review before choosing the profile.
  Use `tools/verify_delivery.py --reviewed-guide BASE_SHA HEAD_SHA TREE_SHA`
  with the reviewed values. Keep the full security tests, coverage floor,
  scans, guide, version, release and watcher tests. Require Mac confirmation
  and protected delivery as before.

Record the actual profile in the verification environment label. Reuse the
review and passing local results only for that exact unchanged candidate.
Always recheck live grants, CI and protection evidence at delivery gates.
Never report focused tests as a full local run. Require full CI before merge, unchanged security scans, independent
review, operator and delivery gates. Explicit full-run requirements, retries,
sensitive edits or uncertainty require full local verification.

Measure end-to-end wall time alongside monotonic durations. Separate active
engineering, tests, idle CI and human waits. Count overlapping work once.
Use system power events to confirm sleep, subtract it only from overlapping
intervals and keep unconfirmed gaps separate. Never infer sleep from clock
drift alone. Report unknown durations as unavailable.

## Keep long work visible

At the first sign of a stall and before waiting in any phase, apply the
[coordination guide](agent-orchestration.md) even when working alone.
Give a short update before a potentially long operation. Name the last
confirmed result, what is running or uncertain, and what you'll check next.
During active work aim for an update about once a minute at a natural
checkpoint. Report new evidence, a changed approach or a missed checkpoint
without waiting for the user to ask. Keep the phase prefix and skip identical
updates. Never count elapsed time, retries or polls as completed work.

If output goes quiet, check available evidence at the next opportunity.
Distinguish a healthy run, unknown status, a confirmed stall and an external
wait. Say when you can't verify activity. If only a dependency remains,
name it, explain what is finished and give the next check or resume condition.
Use bounded waits when supported. Avoid extra polling just to send updates.
On recovery, say which check confirmed progress and what remains.

_**Heman Dev · v4.0.19 · Build** — Parser tests passed in 0m 12s. I’m checking why the import still times out with a large file. Elapsed 0m 12s._

_**Heman Dev · v4.0.19 · Verify** — Local checks passed in 1m 08s. The hosted test job is queued, and I’ll check its result when a runner picks it up. Elapsed 1m 08s._

## Make the next action clear

Start coding work with the goal and first step. Mention any known blocker.
At each milestone distinguish work you are doing, an external wait and a
decision only the user can make. For a long external wait, say when you
will check again and make clear that no action is needed from the user.

Investigate failures within the existing retry limits. Stop repeating an
unchanged failure. Explain what failed, its impact, what you tried and
what would unblock it. Continue independent work. If the user must act,
promptly group related steps into one short request. Give the exact
location or a safe link, the action or decision, why it matters and what
you will do next. Say when the host needs a reply to resume. Give an
estimate only when supported. Never ask for secrets in chat.

After the user acts, verify the result before continuing from the same
checkpoint within the existing scope and approvals. If the check still
fails, report the remaining gap without repeating the original request.
Close with verified results, relevant links and unfinished steps. Label
simulations and pending checks explicitly.

_**Heman Dev · v4.0.19 · Verify** — The test runner is queued. I’ll check again in two minutes. You don’t need to do anything. Elapsed 0m 18s._

_**Heman Dev · v4.0.19 · Build** — The export still fails because the selected folder is read-only. In Settings → Export, choose a writable folder and reply here. I’ll verify access and rerun the export. Elapsed 0m 45s._
