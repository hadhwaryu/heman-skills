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
