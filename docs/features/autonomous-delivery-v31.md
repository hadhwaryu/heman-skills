# Heman Dev V3.1 delivery

V3.1 follows the delivery contract introduced in PR #34. The follow-up preserves the existing install layout and interactive default. Existing session journals remain readable. Only validated V3.1 grants authorize autonomous operations.

## Acceptance checks

| Capability | Acceptance check |
| --- | --- |
| Persistent authorization | Invalid mode, operation, expiration, repository, session and recorded PR are rejected. A valid grant survives restart. |
| Merge enforcement | A trusted checkout reads GitHub evidence and matches the operator-supplied session head against GitHub and requires trusted app checks, independent approval, strict protection and an eligible regular-file diff. Automated merge stays disabled pending a provider-side gate that enforces the target branch. |
| Reusable CI | The existing CI workflow can be called at a reviewed commit. Existing PR and main checks retain their coverage and security steps. |
| Review and remediation | An independent adapter reviews each new head. An authorized durable budget caps attempts across restarts. Stale, unavailable and pending evidence stops the loop. |
| Audit, preview, dashboard | Explicit repositories are queried using bounded GET requests. Missing evidence remains visible. |
| Pilot | A disposable Git repository exercises the real branch and commit lifecycle with simulated remote CI and review. A hosted pilot is required before enabling live merge credentials. |

Rollout and rollback instructions are in [Repository automation](../../automation/README.md).
