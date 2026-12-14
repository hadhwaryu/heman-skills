## Goal
Deliver [Heman Dev 4](../../../docs/features/heman-dev-v4.md). Himanshu explicitly approved spec, plan and four protected guides for hadhwaryu/heman-skills → main. Publish and remediate this PR only. No merge, pilots, permission, dependency, hook, CI or security configuration changes.

## Done when
R1/R6 pass behavior grader and AT suite. R2 passes session migration and hold tests. R3 passes specialist boundary tests. R4/R5 pass recovery, delivery and cleanup checks. Full pytest and independent review required.

## Design
Prefer versioned session decisions to prompt-only recall, which loses restrictions across resume. Migration costs compatibility checks but prevents stale authority.

```mermaid
flowchart LR
Lead --> Session --> Gate
Lead --> Specialists --> Lead
Gate --> Review --> PR
```

## Security
Validate journal inputs and expiry, reject stale grants, isolate fixtures. No live test accounts.

## Tasks
- [x] M1 Run existing pytest baseline and characterize duplicate traces.
- [x] Write failing tests per slice before edits. Check expected failure.
- [x] M2 [parallel] Add session migration and holds. Check session tests.
- [x] M3 [parallel] Integrate specialist contracts. Check ownership tests.
- [x] M4 [parallel] Add recovery evidence and behavior grading. Check AT variants.
- [x] M5 ⚠ Integrate core routing, review and delivery rules. Check workflow tests.
- [x] M6 Prepare full-suite and security evidence. Record independent review and CI in the PR outside this candidate.

## Docs to update
Core guides, README, architecture, operations and security.

## Notes
Installed 7b20c07 core matches main 4848dc7 except README. Worktree manually created, attached and registered as host workspace. Preserve prior work and all pilot resources.
