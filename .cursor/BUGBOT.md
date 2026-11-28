# Bugbot review rules

Bugbot reads this file, not .cursor/rules/. The General rules work without a Team plan.

## General rules
- If any changed line contains a hardcoded API key, token, password, private key, or credentialed connection string, add a blocking bug "Hardcoded secret".
- Flag any logging, print, error message, HTTP response, or outbound message that could include a secret or environment variable value.
- If the PR changes source code and adds or updates no tests, add a blocking bug "Missing tests".
- If the PR deletes tests, adds skip/xfail/only markers, or weakens assertions without explaining why in the description, add a blocking bug "Test weakened".
- If the PR adds a new external input, output channel, secret, route, or external write and adds no test under tests/security/, add a blocking bug "Missing security test".
- Flag as blocking: shell execution on non-constant input, SQL built with string formatting, eval/exec or new Function, unsafe deserialization, unescaped user input rendered as HTML (innerHTML, dangerouslySetInnerHTML), and file paths built from untrusted input.
- Flag web routes or API endpoints without authentication or authorization checks, unless the PR states they are public.
- Flag network calls without a timeout and retry loops without a maximum.
- Flag new dependencies: check the name isn't a typo of a popular package and the version is pinned.
- Flag changes to CI, .gitignore, .cursor/hooks*, .claude/settings.json, .pre-commit-config.yaml, or coverage thresholds for human review. Flag any lowered coverage threshold as blocking.
- If the PR description doesn't link a plan in .cursor/plans/, add a non-blocking issue "No plan linked".

## Project-specific rules
- `skills/heman-dev/SKILL.md`: orchestration / branch / mode rules agents follow. Flag instruction changes that weaken tests-first, security floors, or allow working around hooks. Full human review.
- `skills/heman-dev/references/ship.md`: ship/PR gate procedure. Flag removal or weakening of coverage, security tests, secret-scan, or docs-update steps. Full human review.
- `skills/heman-dev/references/karpathy-guidelines.md`: craft floor inside heman-dev. Flag deletions or softenings of simplicity / surgical-change / goal-driven rules without an explicit plan.
- `.cursor/hooks/*`: local secret/shell guards. Flag any bypass, disable, or broader allowlist. Blocking if secrets can be read or shell guards skipped.
- `.github/workflows/*`: CI merge gates (`tests`, `security`). Flag job renames, skipped scans, lowered `COV_MIN`, or removed gitleaks/bandit. Blocking if a scan is disabled without replacement.

## Learned rules
<!-- Add a line whenever the same review comment is made twice, or comment "@cursor remember <rule>" on a PR. -->
