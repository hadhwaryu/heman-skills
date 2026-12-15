# Independent review before shipping and merging

Apply this to every change, including documentation and hotfixes. Scale review
depth to risk. A low-risk change still needs an independent verdict.

1. Finish the intended changes, including docs and plan archival. Run checks
   and create the local candidate commit. Confirm the intended files are
   committed and capture the target branch, current base tip and head as full
   commit SHAs. Review from the merge base through that head.
2. Assign a separate read-only agent in fresh context using the code-review
   skill, or an independent human following the same checklist. Contributors
   to the implementation cannot review their own work. Supply the requirements,
   relevant plan and repository rules, revisions and checks. Withhold the
   author's conclusions until the reviewer has formed a verdict. If no
   independent reviewer is available, stop and report the blocker. The author
   must never self-approve.
3. Require coverage of correctness, failure cases, compatibility, security,
   affected callers and regression tests. Add relevant specialist review for
   sensitive changes. Unknown risk is high. High-risk changes additionally
   require human review and merge unless the repository explicitly permits
   owner-sensitive-v1. For that route compare the full behavior to the signed
   purpose and paths, including tests and collateral effects. Reject any
   uncertainty, policy change, weakened control or out-of-scope behavior.
   Record the specialist findings alongside the independent verdict.
4. Accept only Approve or Approve with nits from the assigned reviewer for
   the complete candidate. Missing, partial, stale or conflicting evidence,
   Request changes, or any open Blocker or Major finding stops delivery.
   Fix Minor findings or record the reason for deferral. Nits are optional.
5. The author fixes confirmed defects on the same branch, adds regression
   tests where applicable, reruns checks, commits the fixes and requests a fresh independent
   review of the entire candidate. After three remediation attempts without
   approval, stop and escalate. Keep the count across retries and resumes.
   Only the owner-confirmed prepublication exception in [recovery](recovery.md)
   permits further corrections. Repeat independent review of the entire
   result on each head, including within an owner-approved batch.
6. Record the target branch, base and head SHAs, reviewer identity, round, verdict, checks,
   findings and resolutions in the PR description or linked review. Redact
   secrets. Recheck the target and revisions before push, PR publication and
   merge. A retarget invalidates approval even at the same SHA. If the target, base or head changes, invalidate approval, rerun
   checks and repeat review. Keep evidence outside the reviewed commit.

Bugbot is optional. Its output cannot satisfy independent review. Request a
run only when explicitly requested or required by repository policy. Triage
any findings received, even after approval. Unresolved blocking findings
stop delivery. Preserve required GitHub checks, trusted reviewer identities,
human approvals and merge authorization. A local report cannot replace
provider evidence. For the GitHubReview adapter the trusted reviewer includes
a standalone `Heman-Base: <full base SHA>` line in the submitted GitHub review.

Keep lead verification, independent verdict and provider eligibility separate.
Check that the provider actually counts the required review for the current
submission. A raw App approval can coexist with REVIEW_REQUIRED. A changed
base at the same head still requires fresh checks and review. Reserve each
correction under the [shared recovery limits](recovery.md).

An unresolved trusted change request blocks both ordinary and designated
reviewer paths, even without the base marker or on an earlier revision.
A comment does not resolve it. Require dismissal or a superseding decision
from that reviewer, then recheck all remaining vetoes and current approvals.

Exercise the transitions affected by the change. Check the next operation
after success, interruption and recovery. For replacement commits repeat
verification and independent review on the new candidate. State which
provider outcomes were simulated and which were directly observed.

When a trusted reviewer submits multiple decisions, compare submission
timestamps. Review IDs and API page order do not establish chronology.
Missing, malformed or tied times for competing decisions block automated
delivery until the evidence is reconciled.
