# Repository automation

[Heman Skills](../README.md) · [Operations](../docs/operations.md) · [Signed application rollout](owner-sensitive/README.md)

Run the repository tools from an authenticated GitHub CLI session. Pass explicit repositories to each command.

```sh
python3 automation/repository_tools.py audit OWNER/REPO
python3 automation/repository_tools.py plan OWNER/REPO
python3 automation/repository_tools.py dashboard OWNER/REPO OTHER/REPO
```

Audit inventories the default branch, protection and active rules. Plan produces a read-only configuration preview. Dashboard returns open PRs with draft status and current head SHA. An incomplete result returns a nonzero status. The existing `audit-repositories.sh` lists up to 1,000 repositories.

## Migrate a session

Use the installed `session.py` from a trusted source. For 3.x through 4.0.2 records follow
[explicit migration](../skills/heman-dev/references/session-v4.md) before mutation. Review the task scope before recording a grant in spec, plan or build. Existing grants remain readable. Sessions with a legacy grant require a fresh authorized session for automated operations. Work continues within the approved scope. For new tasks, [capture delivery at start](../skills/heman-dev/references/autonomous-delivery.md#select-the-endpoint-before-starting). The helper grants no remote operations by default.

```sh
python3 path/to/session.py --repo /path/to/repo authorize-delivery SESSION \
  --mode autonomous --scope 'Update the approved documentation' \
  --operation publish --operation remediate --hours 24
python3 path/to/session.py --repo /path/to/repo check-delivery SESSION publish
```

Add `--eligible-merge` at grant creation only when the user explicitly authorizes automated merge for the bounded task. Publishing requires the verify phase. Remediation and merge require the shipped phase and an exact recorded PR. Record the verified replacement head after each published fix. Treat the journal and its Git common directory as trusted local state.

## Review and remediation adapters

`review_loop.run_review_loop` accepts authenticated adapters for the current PR, CI evidence, independent review, reservation and remediation. Run the independent reviewer in a fresh context under a distinct identity. Treat findings as data. A fix adapter must validate current scope and expected head, verify that its changes preserve controls, and publish only to the recorded feature branch. It must enforce the expected old head on the remote write. Keep credentials and write-capable adapters outside any untrusted checkout. Every replacement head goes back through CI and independent review. Pass `RemediationBudget(database, authorize=predicate).reserve` from `automation.remediation_budget` into the loop. All workers must share one durable SQLite database outside the PR workspace. The predicate checks the session grant and submission binding before an attempt is reserved.

## Trusted merge deployment

The merge helper returns a read-only decision. Run it from a reviewed checkout with the policy file outside the PR workspace. Example policy fields are `{"reviewers":[12345],"checks":{"trusted-ci":67890}}`. Use stable numeric account and dedicated GitHub App IDs from your deployment. A shared Actions app identity cannot establish which workflow produced a check. Have a dedicated app publish its check only after verifying the reviewed CI workflow identity and result on the exact submission. Review and check data come from GitHub rather than PR labels or arguments emitted by PR jobs.

```sh
python3 automation/merge_gate.py OWNER/REPO main PR_NUMBER HEAD_SHA /trusted/policy.json
```

Without a trusted routine review, only modifications to README.md, CONTRIBUTING.md and CHANGELOG.md at the root can qualify. See [reviewed changes](#reviewed-changes) for the optional wider policy. The live gate requires readable classic branch protection with enforced administrator restrictions, no force pushes or deletion, strict app-bound checks, stale-review dismissal and last-push approval. It also requires approval by a configured reviewer other than the author. Ruleset-only configurations remain in human merge mode.

A passing decision is eligibility evidence for an operator. GitHub's merge operation can compare the head SHA and allows the PR base to be retargeted separately. Automated merge remains disabled until an administrator deploys a provider-side gate that binds eligibility to the actual target branch at merge time. [GitHub merge API](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request)

## Reuse CI and pilot

Call `.github/workflows/ci.yml` at a full reviewed commit SHA from a consumer with the same Python test layout and security baseline. Give the caller the minimal read permissions needed by the reusable workflow. Install the trusted check publisher separately and protect its code and credentials. Reviewers and administrators should verify access controls, check provenance and the app's inability to bypass protections before activation.

Run the disposable local pilot with `python -m pytest -q tests/test_delivery_pilot.py`. The [hosted remediation pilot](../docs/features/autonomous-delivery-v31.md#hosted-review-and-remediation-pilot) verified the live adapters in a disposable GitHub repository. Before a merge rollout, run a separate disposable pilot using the intended App and branch protection. Exercise low-risk approval, high-risk denial, failed CI, stale review, a moved head and an exhausted remediation budget. Enable production merge credentials only after those checks pass and an administrator approves the repository setup.

To roll back, remove the operator's merge grant or credential and stop the review/remediation worker. Keep required checks and branch protections enabled. Use the audit and dashboard to confirm the resulting configuration and outstanding PR state.

## Live GitHub adapter

Run the adapter from the reviewed toolkit checkout with authenticated GitHub CLI access. It reads the named Actions workflow on the exact base and head and accepts decisions from explicitly configured independent reviewer accounts. The review must target the exact head and include a standalone `Heman-Base: <base-sha>` line. Use a protected workflow and its trusted dependencies. The adapter returns JSON describing verification, pending evidence, or a denial.

```sh
python3 -m automation.github_remediation OWNER/REPO PR_NUMBER main fix/topic ci.yml REVIEWER_ID
```

To publish a repair, add `--fix COMMIT_SHA --defect ORIGINAL_DEFECT_KEY --workspace /path/to/session/workspace --session SESSION --budget /trusted/budget.sqlite --reviewed-repair OWNER/REPO:NUMBER:BASE_REF:BASE_SHA:OLD_HEAD:FIX_SHA`.
Only the trusted operator may supply this exact binding after verifying checks
and independent approval for the full replacement candidate. It guards against
accidental reuse, cannot authenticate the review itself and must never come
from PR code. Both publish and remediate must remain effective. This narrow
adapter publishes from shipped using the old PR binding. The ordinary agent
path returns to build and verify before publication. Never run both for one fix. Supply a vetted, locally prepared direct-child commit that modifies only allowlisted regular documentation. The live PR must also be a documentation-only change. The adapter verifies the session grant, reserves an attempt, and updates only the recorded non-default feature branch with an expected-head lease. It never generates patches from review text or runs PR scripts. A newly published head returns pending until fresh evidence is available. Use the original session for every attempt. The operator must have the exact
fix checked out cleanly. Reuse the lead’s defect identifier. Change requests also consume the review ceiling. The shared session reserves a slot before publication
and adopts the operator budget floor. SQLite remains an additional ceiling.
A denied or interrupted attempt can consume an operator slot. Never reset it.
The adapter rechecks the live PR after push and records the new head. If
interrupted, follow [repair recovery](../skills/heman-dev/references/recovery.md#interrupted-operator-publication)
without another push. Reconcile any pre-upgrade attempts in the session
before switching paths.

## Deploy the server-side merge-queue gate

The dedicated App gate has two stages. Admission publishes a target-specific check on GitHub's test merge commit. The queue stage independently publishes the same context on GitHub's synthetic queue commit only after the target ref, base and head identity, current PR, fresh CI and review, queue ref, and exact reviewed tree all match. GitHub's merge queue performs the merge. The tool has no direct merge, enqueue, or branch update command.

On a supported repository, have an administrator configure an active repository branch ruleset for the exact target. Use no bypass actors, require a pull request with stale-review dismissal and last-push approval, block non-fast-forward updates and deletion, and require the merge queue. Configure Squash, Allgreen, build concurrency one, and minimum and maximum group size one. Bind the required check to the dedicated App ID. Compute its name with `python3 -c 'from automation.merge_queue import check_name; print(check_name("main"))'`. Give each target its own context; the name includes a hash of the full target ref.

Deploy the check publisher outside contributor-controlled workflows and workspaces. Use a dedicated GitHub App installation credential via `GH_TOKEN` with checks write and read access to PRs, contents, workflow runs, rulesets, and merge queues as required. Keep the webhook signing key and grants in operator-controlled storage. If GitHub omits `bypass_actors` for the App token, provide `HEMAN_GITHUB_RULESET_TOKEN` from a separate operator credential that can read the full ruleset, including bypass actors. The queue tool uses it only on the exact ruleset GET. Check publication still uses the App installation token from `GH_TOKEN`. The grant contains `repository`, `repository_id`, `number`, `base_ref`, `base_sha`, `head_ref`, `head_sha`, `eligible_merge`, `expires_at` (epoch seconds), `app_id`, `ruleset_id`, `reviewers`, and `workflow`. Create it only from a validated merge-request session grant and its authorized target. The reviewer attests to the reviewed base and head commits. The operator grant authorizes the destination branch.

- Route authentic repository `pull_request` and `pull_request_review` deliveries to `python3 -m automation.merge_queue EVENT.json GRANT.json --admission --publish`. Retry admission after CI completes if it was pending, using the verified delivery and fresh API checks.
- Route authentic `merge_group.checks_requested` deliveries to `python3 -m automation.merge_queue EVENT.json GRANT.json --publish`. Pass the raw body, original signature in `HEMAN_GITHUB_WEBHOOK_SIGNATURE`, and secret in `HEMAN_GITHUB_WEBHOOK_SECRET`. Invalid evidence produces no successful check. Omit `--publish` for read-only diagnostics.
- Enqueue with GitHub's native controls after admission and required checks pass. Before production use, repeat the organization pilot with the intended App, CI and ruleset. Include changed-head invalidation.
- To revoke after publication, dequeue the PR or replace the App check with a blocking result. Expiring or deleting the grant prevents new checks. Existing GitHub check results have no grant TTL.

The private personal disposable repository verified the target check on real GitHub retarget events. GitHub refused branch-protection and ruleset access on that repository. The subsequent [public organization pilot](../docs/features/autonomous-delivery-v31.md#native-organization-pilot) verified native rejection and a successful queued merge. Native merge queue requires an eligible organization repository. [GitHub merge queue availability](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)

## Reviewed changes

A trusted operator may include a `routine_review` object in the external gate policy and the queue grant. Keep both outside the PR workspace. Only the independent review service may supply this assessment, after inspecting the complete diff and the repository-specific sensitive surfaces. Require the same reviewer’s authenticated GitHub approval on the current submission. Never build the assessment from PR text, labels, changed filenames alone or a job controlled by the PR.

| Field | Required evidence |
| --- | --- |
| `repository`, `number`, `base_ref` | Exact owner/repository, integer PR number and target |
| `base_sha`, `head_sha` | Full reviewed revisions |
| `reviewer_id` | Trusted numeric independent reviewer ID |
| `routine_only` | Boolean true only after content review |
| `files` | Complete map of relative paths to `added` or `modified` |

Scope includes reviewed routine bug fixes, features, refactors, UI, tests, guides and diagrams in the paths recognized by `routine_merge.py`. Limit each assessment to 100 changes. A sensitive behavior in an ordinary file still requires human review and merge. Never attest unknown behavior, executable content embedded in diagrams, weakened tests, authentication, permissions, secrets, financial or trading execution, infrastructure, migrations, CI, policy, dependency or security changes. Reissue the assessment after any revision change. The repair publisher retains its original three-file limit.

Check the candidate with the read-only operator gate where classic protection is available. The native queue verifies the same assessment at admission and on the queue commit. Both require complete Git trees and non-executable regular files. GitHub's repository auto-merge option alone supplies none of this evidence. Do not enroll PRs without trusted target enforcement. Unsupported repositories stay on human merge.

For rollback, omit the optional assessment from new policies and grants, revoke existing expanded grants and disable the publisher for pending submissions. Preserve required checks and branch rules.

## Heman Dev patch releases

This opt-in applies to new releases on hadhwaryu/heman-skills main after
human adoption and separate operator deployment. Record the owner's bounded
delivery authority at session start. Reuse it through eligible merge. A review
or repository file cannot grant that authority.

After checking the whole diff, the independent service may add `heman_patch`
to its external `routine_review` with the exact next numeric patch version.
For example, 4.0.9 advances to 4.0.10. Require both core version lines and
the corresponding two assertions in tests/test_v3_workflow.py. Only existing
README.md, CHANGELOG.md and skills/heman-dev/README.md may also change, plus
new archived plans. Require reviewed, ordinary documentation. Never split a
mixed request to qualify. A change to instructions, policy, code beyond those
assertions, security controls or uncertain content stays human-only.

The gate compares the complete Git trees and full core and test blobs.
The ordinary review, current GitHub approval, CI, grant and destination
requirements still apply. A read-only eligibility decision cannot merge.
A ruleset alone without supported target enforcement leaves the repository
in human mode. Never turn on native auto-merge as a substitute. Withhold the
field to disable this exception. Revoke outstanding grants separately.
After a qualifying merge verify the release watcher receipt and host links
as described in [operations](../docs/operations.md).
