# Autonomous delivery (V3.2)

Interactive remains the default unless the user explicitly authorizes autonomous delivery for a bounded task. Strict mode overrides autonomous mode for sensitive changes. Record the approved scope, repository, base, permitted operations and merge authorization with the installed session helper. Validate the grant with `check-delivery` on resume and before each operation. Never infer authorization from a bare continue.

## Execution

1. Inspect repository instructions, baseline CI and existing protections. Write a scoped spec and plan; explicit one-time authorization can cover both when requirements are clear. Escalate material scope changes.
2. Use the existing session helper and isolated worktree. Delegate disjoint slices using existing specialist skills. Keep one cohesive PR per feature.
3. Run full applicable checks. Follow the [independent review procedure](independent-review.md). Missing or stale independent approvals block shipping and merge.
4. Fix findings on the same branch; rerun checks and review on the exact new head. Limit remediation to three attempts; never weaken controls.
5. Classify actual diff, including renames, generated files and dependencies. Unknown risk is high. Security, auth, payments, trading execution, infrastructure, migrations, CI, skills controlling approval, and policy changes require explicit human review and merge. Ordinary code requires trusted policy eligibility, independent review and CI; documentation-only changes may qualify for lower risk but never override required checks.
6. Use the read-only merge gate from a trusted operator checkout to assess current GitHub evidence. Automated merging requires a server-side gate that binds the actual target branch and head when GitHub merges. Keep merges human-operated until that control is deployed and verified. Re-evaluate on every head change and require a dedicated check publisher.
7. Confirm provider-reported merge and submitted head, then use existing cleanup procedures. If waiting for CI beyond the session lifetime, report pending status, not completion.

## Repository rollout

Audit first; preserve existing protections. Use a disposable pilot repository before bulk rollout. Require trusted CI and risk checks from protected configuration, block force pushes and unauthorized bypass, and require human review for high-risk changes. Separate policy administration from coding-agent credentials. Never automatically change repository visibility, permissions or secrets. Do not run untrusted PR code with privileged tokens. Pin reusable workflows to reviewed revisions.

## Acceptance cases

- Authorized documentation-only diff with all gates satisfied: eligible evidence for the operator. Other diffs require human review and merge in this rollout.
- Unavailable independent review blocks shipping and merge. Failed CI blocks merge.
- Sensitive diff or unknown classification: human review and merge required.
- New commit after review: invalidate prior eligibility.
- Three failed remediation attempts: escalate with logs.
- Missing repository protections or admin permissions: report blocker.
- Interrupted session: recover recorded authorization; never expand scope.
