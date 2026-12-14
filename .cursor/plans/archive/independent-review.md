# 3.2 independent review update
Approved scope from the 3.2 request. Base 5122f8d.
1. Pin version and gate contracts in tests/test_v3_workflow.py. Confirm failures on 3.1.
2. Align core, ship, autonomous delivery and code-review. Require independent approval for every risk tier, block unavailable and stale reviews, preserve human and provider gates. Bugbot is supplementary.
3. Align PR evidence, README and changelog. Verify full pytest, security and diff checks. No provider configuration or rollout changes.

## PR 38 remediation
Pin the ship event order and reject stale approvals in behavior tests. Test both delivery modes, target-bound scope and evidence, and protected paths. Align the skill, grader, reviewer and templates. Verify the full suite, security, independent review and GitHub checks before handoff.
