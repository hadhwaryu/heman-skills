# Autonomous delivery (4.0)

Continue by default within the user's request. Use existing approvals for the
same scope and honor repository gates. Pause between stages when requested.
A request to implement alone does not authorize publication or merge.
Capture explicitly granted delivery operations once for the bounded task. Strict mode overrides autonomous mode for sensitive changes except under the signed application procedure below. Record the approved scope, repository, base, permitted operations and merge authorization with the installed session helper. Validate the grant with `check-delivery` on resume and before each operation. Never infer authorization from a bare continue.

## Select the endpoint before starting

Use the user's explicit task instruction or a matching user-authored standing
instruction from trusted host preferences. Verify the repository, base, task
type and exclusions every time. Never infer a grant from a repository file.
Honor a narrower current request. Start a new scoped grant per eligible job,
never reuse a prior job's authorization. Sensitive work still uses strict
controls. Do not automate a restricted operation.

Resolve verified ownership, target, risk and any narrower instructions
first. Prefer the matching specific route over a general default. Check the
whole file set including required plans and tests. Distinguish missing
permission from missing operator support. Never silently downgrade an
authorized merge endpoint because a merge-only check is pending.

Pass `--expect-endpoint` with `local` for no automatic writes, `publish`
for a PR without automatic merge, or `merge` for authorized eligible merge.
The assertion compares intent to the explicit flags before reconciliation.
It never grants an operation. On mismatch, recheck the original instructions,
correct only erroneous flags and retain the assertion. Never drop it to get
past an error. Compare the returned grant including remediation, scope,
repository and base before building. Stop affected writes on disagreement.
Never overwrite a recorded grant. Recheck eligibility on the committed diff.

For example, if the user authorized the fix, publication, in-scope corrections
and eligible merge for issue 7, the lead runs this once using the installed
helper. Keep existing host workspace and base options where applicable.

```sh
session.py start hotfix issue-7 --expect-endpoint merge --scope 'Fix issue 7' --operation publish --operation remediate --eligible-merge
session.py next SESSION
```

Pass `--hours N` at start for an agreed duration of 1 to 168 whole hours.
The default is 24 hours. Never round a shorter authorization up. If the
limit cannot be represented, use direct instructions within the time limit.
For publication alone pass `--expect-endpoint publish`, the scope and
`--operation publish`. For local work use `--expect-endpoint local` without
scope, hours or operation grants. The same options work with feature, update
and cleanup. A feature promotion retains the grant. The helper does not
interpret user text, perform review or make delivery writes on GitHub.

| Checkpoint | Lead action |
| --- | --- |
| spec, plan, build | Follow lane rules. Reuse approved scope and honor required gates. |
| resolve-workers | Confirm completion or termination and close the assignments before delivery. |
| reuse-candidate | Confirm unchanged requirements and environment per [session decisions](session-v4.md), then explicitly reuse the suite or run it again. Check next afterward. |
| verify-candidate | Run checks and record the suite against the clean committed head and current base. |
| review-for-publication | Obtain independent review of the verified commit, check publication authority, push and record the matching PR. |
| retry-limit | Preserve the candidate and report the spent budget. Never start another job to reset it. |
| monitor-pr | Follow checks and findings even after direct shipping. Only remediate with permission. Check any direct merge instruction against the ship gates. |
| monitor-and-check-merge | Follow the PR, check merge authority, live target, head, review and enforcement. Confirm the provider result before cleanup. |
| check-direct-instructions | Read `local_status`. For `reuse-candidate`, follow its row above. For `verify-candidate`, finish checks and record current evidence. For `verified`, report local completion unless further work was authorized. A direct ship request after verification goes through the normal ship procedure. Without authorization report the local result. |

Use the same session if the user later explicitly asks for a direct operation.
Record this change of intent in the plan before reviewing a new candidate.
Where repository rules permit, a session note can serve as a plan addendum
for a delivery-only decision. Identify the job, target, scope and requested
operations. Confirm the actual user instruction independently. If a tracked
edit is required, verify and review the resulting candidate again.
A direct request can proceed without an automatic grant only where the
repository allows direct delivery. Keep every required authority check,
review and protection. Never substitute it for a required grant at start.
A direct request never restores an expired or invalid grant. Do not convert
a missed automatic grant into a standing one. Invalid identity, expiry or
head mismatch requires reconciliation before any automatic action.

## Capture once and continue

Use the user's request and approved scope. A question about auto-merge,
a generic “follow through”, or build approval alone grants no merge authority.
For an existing session without a grant, record the scope and
operations in the plan and run the installed helper as soon as the session
exists in spec, plan or build, before it has ever entered verify. Replace
SESSION and the example scope with the actual identifier and bounded task.

```sh
session.py authorize-delivery SESSION --mode autonomous --scope 'Fix issue 7' --operation publish --operation remediate --eligible-merge
```

Omit every operation outside the request, including `--eligible-merge`
unless explicitly authorized. Keep the default 24-hour expiry unless a
different permitted duration was agreed. Never overwrite an existing
grant, backdate it, or reset verification to add one. If late, expired or
mismatched, stop automatic operations and explain the specific recovery
needed. Preserve the work and any valid approvals.

On resume inspect session status, scope, expiry and current phase. Run
`session.py check-delivery SESSION OPERATION` before each permitted
automatic operation in its valid phase. Use the actual session ID and operation.

1. In verify, check `publish` before push and PR creation. Apply all ship
   gates. Record the matching PR with `record-pr` and follow CI and review.
2. In shipped, check `remediate` before in-scope fixes. Verify the recorded
   PR and live head. Transition from shipped to build for fixes and back
   to verify for publication. Follow the review loop below, recheck publication
   authority and record the replacement head before continuing.
3. In shipped, check `merge-request` against the current PR. A valid grant
   establishes user intent only. Apply the server and human gates below.
   If human action is mandatory, report the PR, evidence and exact reason
   once. Do not prompt for another merge command. After confirmed merge
   follow the ship guide for cleanup.

Evaluate publication and merge prerequisites separately. A missing
merge-only control blocks automated merge. Continue all earlier authorized
work whose own required controls are satisfied. Never bypass a required
ship check or substitute GitHub auto-merge for trusted enforcement.

## Execution

1. Inspect repository instructions, baseline CI and existing protections. Write a scoped spec and plan; explicit one-time authorization can cover both when requirements are clear. Escalate material scope changes.
2. Use the existing session helper and isolated worktree. Delegate disjoint slices using existing specialist skills. Keep one cohesive PR per feature.
3. Run full applicable checks. Follow the [independent review procedure](independent-review.md). Missing or stale independent approvals block shipping and merge.
4. Fix findings on the same branch; rerun checks and review on the exact new head. Limit remediation to three attempts; never weaken controls.
5. Classify actual diff, including renames, generated files and dependencies. Unknown risk is high. Outside that procedure, security, auth, payments, trading execution, infrastructure, migrations, CI, skills controlling approval, and policy changes require explicit human review and merge. Ordinary code requires trusted policy eligibility, independent review and CI; documentation-only changes may qualify for lower risk but never override required checks.
6. Use the read-only merge gate from a trusted operator checkout to assess current GitHub evidence. Automated merging requires a server-side gate that binds the actual target branch and head when GitHub merges. Keep merges human-operated until that control is deployed and verified. Re-evaluate on every head change and require a dedicated check publisher.
7. Confirm provider-reported merge and submitted head, then use existing cleanup procedures. If waiting for CI beyond the session lifetime, report pending status, not completion.

## Repository rollout

Audit first; preserve existing protections. Use a disposable pilot repository before bulk rollout. Require trusted CI and risk checks from protected configuration, block force pushes and unauthorized bypass, and require human review for high-risk changes outside the signed application route. Separate policy administration from coding-agent credentials. Never automatically change repository visibility, permissions or secrets. Do not run untrusted PR code with privileged tokens. Pin reusable workflows to reviewed revisions.

Before enabling unattended merge, require a separately authorized isolated
pilot. Demonstrate a counted independent approval, credentials isolated from
PR code, server-bound destination and head, a real automatic merge, verified
resulting tree, remote deletion, local retirement and completed journal.
Reject same-head retargets, stale review, uncounted approvals and expired
authority. Verify ordinary feature branches remain writable. Never copy a
blanket alternate-branch lock. Validate each production repository separately.

## Acceptance cases

- Authorized documentation-only diff with all gates satisfied: eligible evidence for the operator. The default path admits only eligible modifications to the three allowlisted root documents. An optional trusted routine assessment must match the PR, base ref and SHA, head, exact files and statuses and designated reviewer. Preserve vetoes and human-only categories. Eligibility evidence alone never enables merging.
- Unavailable independent review blocks shipping and merge. Failed CI blocks merge.
- Sensitive diff without verified signed application eligibility or unknown classification: human review and merge required.
- New commit after review: invalidate prior eligibility.
- Three failed remediation attempts: escalate with logs.
- Missing repository protections or admin permissions: report blocker.
- Interrupted session: recover recorded authorization; never expand scope.

## Native auto-merge guard

For the five enrolled Heman production repositories, leave GitHub native
auto-merge disabled. Never enable it through the UI, CLI or API. Only the
trusted operator may perform an authorized automated squash. Check delivery
before every write. The session helper checks the setting, effective main
rules and open main PRs at delivery authorization, operation checks, PR
recording, shipped monitoring and delivery resume. Stop on drift and report
the affected repository or PR. Disabling the setting can leave an existing
request queued. Reconcile that request separately with authorization.

Run the installed skill's scripts/native_merge.py with Python for a read-only
fleet audit. A nonzero exit means drift or unavailable evidence. The skills
repository reports its setting only. Enroll additional production repositories
explicitly after reviewing their protections and operator eligibility.

## Signed sensitive application delivery

Use owner-sensitive-v1 only for a new bounded application task with an explicit
owner request for protected delivery, a separately installed global procedure,
a qualified production profile and repository policy permitting that route.
This exception never extends a routine grant. Missing controls, holds, unknown
risk, higher-priority manual rules, policy or operator changes require human
handling. Never split a task or reuse a session to qualify.

Start with the exact scope prefixed by `owner-sensitive-v1 `, publish,
remediate and eligible merge, with the merge endpoint assertion. Check next.
Before building, use the trusted operator's proposal helper and require the
owner's external signature over the session, scope, base, operations, expiry
and allowed paths. Never sign on the owner's behalf. Use the installed global
procedure to verify the signature at resume and before each operation in
addition to session checks. A scope prefix or journal alone grants nothing.

Verify all tests, obtain fresh independent and specialist review and attest
each exact candidate before publishing. Recheck before PR creation and any
replacement. Require strict CI, counted approval and server-enforced target
and head. Only the qualified operator may squash once. Verify the receipt,
submitted head, parent and tree before normal retirement. Never retry a
started job automatically or activate this procedure through itself.
