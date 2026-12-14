# Refresh Heman Dev documentation

The user requested documentation cleanup and consistent local use of the merged skill. Keep existing host links, user changes and historical decisions. The user subsequently authorized shipping and merging this cleanup into main. No policy changes.

1. Pin the actual Build and Verify lines in the two READMEs against the core skill. Confirm the old docs fail.
2. Make the root README the entry point for installation, examples and review. Reconcile operations, security, architecture and the backlog with the current scripts and tests. Preserve migration and pilot history.
3. Run README checks, link checks, temporary install and doctor, then the full suite. Compare each active heman-dev source with the merged progress and final sections. Report any drift or unrelated conflicts.

## Review evidence

- Workflow and examples follow skills/heman-dev/SKILL.md under Progress updates and Final status. The new example test failed before the README edits. The complete suite passed with 230 tests and 100% hook coverage.
- Installation follows scripts/install.py in the core skill. A temporary home passed install and doctor for 30 names across three clients. Existing core links resolve to matching progress and final sections.
- Delivery follows the core independent-review and ship guides. Operations distinguishes host-managed cleanup from session-owned cleanup.
- The offline README checker reported no issues. All 75 local references resolved, including anchors. Gitleaks found no leaks.

## README assessment

| Area | Before | After | Evidence |
| --- | --- | --- | --- |
| Accuracy /20 | 15 | 19 | Removed conflicting install and review advice. Live client behavior still depends on the host. |
| Architecture /15 | 9 | 14 | Session journal, review loop and cleanup ownership are documented. |
| Visuals /15 | 10 | 11 | Shorter vertical diagram and descriptive banner text. No live mobile or theme preview. |
| Reproducibility /15 | 12 | 15 | Fresh install and diagnostic run in a temporary home. |
| Value /10 | 7 | 9 | The opening explains the request-to-PR workflow. |
| Security /10 | 8 | 9 | Explicit review boundaries and conflict handling. |
| Examples /10 | 6 | 9 | Progress lines checked against the skill. No live client screenshots. |
| Navigation /5 | 4 | 5 | Local targets checked and duplicate index removed. |
| Total /100 | 71 | 91 | Editorial judgment. |
