# Repository automation

Run the repository tools from an authenticated GitHub CLI session. Pass explicit repositories to each command.

```sh
python3 automation/repository_tools.py audit OWNER/REPO
python3 automation/repository_tools.py plan OWNER/REPO
python3 automation/repository_tools.py dashboard OWNER/REPO OTHER/REPO
```

Audit inventories the default branch, protection and active rules. Plan produces a read-only configuration preview. Dashboard returns open PRs with draft status and current head SHA. An incomplete result returns a nonzero status. The existing `audit-repositories.sh` lists up to 1,000 repositories.

## Migrate a session

Use the installed `session.py` from a trusted source. Review the task scope before recording a grant in spec, plan or build. Existing grants remain readable. Sessions with a legacy grant require a fresh authorized session for automated operations. The default mode is interactive.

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

The gate currently admits modified regular files at the explicit documentation paths in the classifier. Other changes require human review and merge. The live gate requires readable classic branch protection with enforced administrator restrictions, no force pushes or deletion, strict app-bound checks, stale-review dismissal and last-push approval. It also requires approval by a configured reviewer other than the author. Ruleset-only configurations remain in human merge mode.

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

To publish a repair, add `--fix COMMIT_SHA --workspace /path/to/session/workspace --session SESSION --budget /trusted/budget.sqlite`. Supply a vetted, locally prepared direct-child commit that modifies only allowlisted regular documentation. The live PR must also be a documentation-only change. The adapter verifies the session grant, reserves an attempt, and updates only the recorded non-default feature branch with an expected-head lease. It never generates patches from review text or runs PR scripts. A newly published head returns pending until fresh evidence is available. Rerun in read-only mode and re-record the verified head using the session helper before authorizing any further write against it.
