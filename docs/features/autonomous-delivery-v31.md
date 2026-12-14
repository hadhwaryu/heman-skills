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
| Pilot | A disposable Git repository exercises the real branch and commit lifecycle with simulated remote CI and review. A disposable GitHub pilot verified live review and remediation. Provider-side merge enforcement still requires its own pilot. |

Rollout and rollback instructions are in [Repository automation](../../automation/README.md).

## Hosted review and remediation pilot

On the private disposable repository, the original documentation commit `0b85230` failed CI and received an exact-head changes-requested review from a separate Actions bot identity. The live adapter consumed one SQLite reservation and fast-forwarded only the pilot feature branch to `6664c84`. CI passed on the replacement head and the independent reviewer approved that head against the same base SHA. The read-only adapter returned `verified`. A dispatch targeting a mismatched SHA failed before review submission.

- [Disposable pilot PR](https://github.com/hadhwaryu/heman-v31-delivery-pilot/pull/1)
- [Original CI failure](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49119551890)
- [Original review](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49119571581)
- [Mismatched SHA denial](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49119673089)
- [Repaired CI](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49119667574)
- [Repaired review](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49119715506)

The shared Actions bot is accepted solely for this disposable repository with `--pilot-actions-reviewer`. A production deployment needs a dedicated reviewer identity whose credentials are outside the implementation workspace. The pilot exercised no merge operation and made no production settings changes.

## Hosted retargeting pilot

A GitHub-hosted read-only workflow on the disposable repository ran the same target verifier against live pull request metadata. Retargeting PR #1 from `main` to `alternate-target` failed the check even though both branches pointed to the same base commit and the PR head was unchanged. Returning the PR to `main` passed. Both target branch tips stayed unchanged and the PR stayed open.

- [Retarget denied](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49122130885)
- [Original target accepted](https://github.com/hadhwaryu/heman-v31-delivery-pilot/actions/runs/49122172489)

GitHub returned HTTP 403 for native protection and rulesets on this private personal repository. The hosted test establishes target validation only. The public organization pilot below verified the native path. [GitHub merge queue requirements](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)

## Native organization pilot

The public synthetic organization repository verified native enforcement and a successful merge with an active no-bypass ruleset. GitHub denied the same-SHA alternate target and denied enqueue while approval or the required App check was missing. The App's own review did not satisfy GitHub's required review rule.

For the successful run, the pilot App authored [PR #2](https://github.com/hadhwaryu-test-org/heman-native-queue-pilot/pull/2) and pushed `fab45c8`. GitHub counted the repository owner's [exact-head approval](https://github.com/hadhwaryu-test-org/heman-native-queue-pilot/pull/2#pullrequestreview-6323433750). The dedicated App published admission on test merge commit `c99877e`. GitHub delivered a signed `merge_group` event, the App and native CI passed on queue commit `ca22eeb`, and GitHub merged that commit into `main`. The alternate target remained at `768cf3d`.

- [Dedicated App queue check](https://github.com/hadhwaryu-test-org/heman-native-queue-pilot/runs/151319975909)
- [Native queue CI](https://github.com/hadhwaryu-test-org/heman-native-queue-pilot/actions/runs/49189105303/job/151319786137)

GitHub omitted bypass actors from the App's ruleset read. The pilot used a separate operator credential for that single GET, with the App credential handling other evidence and publishing checks. No production settings changed.
