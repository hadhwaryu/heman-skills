# Heman Dev 4.0.7 progress and blocker handoffs

Session d645e3dba49f4fa19a6563ec892f3542 targets hadhwaryu/heman-skills main at 094547852ce4068a856c4ee965dc32b796e862fd.
The owner requested a PR carrying the global communication preference into
the shared skill and explicitly approved the 4.0.7 edit in SKILL.md.
Publish, address in-scope findings and monitor CI. Human review and merge
are required for instruction changes. No permission, installer or CI edits.

1. Test the version pins and the distinction between an external wait,
   an owner action and a failed resumption in tests/test_v3_workflow.py,
   tests/test_visible_progress.py and tests/test_v401_behavior.py.
   Confirm the new checks fail before implementation.
2. Update skills/heman-dev/SKILL.md, references/workflow.md,
   evals/conversations.json and evals/README.md. Document the change in
   CHANGELOG.md. Preserve progress formatting and existing limits.
3. Archive this plan. Verify focused tests, full suite, security scans and
   shared install links. Require independent review of the exact commit,
   a ready PR and passing CI. Distinguish installation from publication.
