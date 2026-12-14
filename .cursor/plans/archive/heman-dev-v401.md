## Goal
Stabilize Heman Dev 4.0.1 across all ten audit findings. User request and scoped standing preference cover hadhwaryu/heman-skills to main through publication and corrections. Human merge only. Activate reviewed snapshot on three hosts after confirmed merge only.

## Done when
Regressions exercise interrupted and cross-path workflows, grading and real local Git results. Verified links after merge are a separate release gate.

## Design
Use shared session evidence across paths instead of independent counters that lose history. Keep operator limits as additional safeguards. Fail closed on missing merge evidence.

```mermaid
flowchart LR
 Lead --> Journal
 Operator --> Journal
 Journal --> Review --> Merge --> Verification --> Activation
```

## Security
Validate provider and journal evidence, preserve unverified work. No permissions, dependencies, hooks, CI changes or live merge experiments.

## Tasks
- [x] Characterize current suite and write failing regressions before each fix. Check focused pytest.
- [x] [parallel] HD4-01/05/06 scope, atomic restrictions and Git evidence. Check session tests.
- [x] [parallel] HD4-04 verify resulting tree before cleanup. Check merge strategy tests.
- [x] [parallel] HD4-08/09/10 conversational coverage and grader. Check acceptance suite.
- [x] HD4-02 specialist ownership. Check pack tests.
- [x] HD4-03/07 shared reservations and interrupted repairs. Check adapter tests.
- [x] ⚠ Release version, guides and activation. Check full pytest and scans.
- [x] Prepare independent exact candidate review. Record publication and CI in the PR and activation separately after merge.

## Docs to update
Operations, security, workflow guides, evaluation and release records.

## Notes
Manual linked worktree attached in Codex. Preserve prior sessions and pilot data.
