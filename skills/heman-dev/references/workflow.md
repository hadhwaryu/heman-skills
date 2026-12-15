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

After each transition inspect actual progress. Use session.py next at delivery
checkpoints. It advises the lead and cannot run or authorize an operation.
If a necessary step is blocked, continue independent work, then report the
specific missing decision, capability or evidence once. Never loop on an
unchanged checkpoint. Revisit it when evidence changes.

A review-ready PR requires the requested checks and review, an accurate
description and a non-draft PR. Distinguish verified implementation, PR
readiness, confirmed merge and completed retirement. For a PR-only request
leave it open. For missing independent review stop before publication.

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

_**Heman Dev · Build** — The parser passes its unit tests. I’m checking why the import still times out with a large file._

_**Heman Dev · Verify** — Local checks passed. The hosted test job is queued, and I’ll check its result when a runner picks it up._
