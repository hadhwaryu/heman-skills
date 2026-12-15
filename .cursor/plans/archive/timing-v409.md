# Elapsed time on every reply

User approved v4.0.9 and a separate shared Codex instruction for all chats.
Session 888d8fb3df674b76acfa1ee36bb95d07 targets hadhwaryu/heman-skills main
at c42095ab36526b2d196d84c29a6ed1bdbe9b40dc. Publish, remediate in scope and monitor CI under
the standing preference. Core instructions require human review and merge.

1. Update test_v3_workflow and test_skill_readmes first. Reproduce the missing
   chat timing, untimed headers and missing shared instruction.
2. Change SKILL.md, README, workflow and agent-orchestration examples and
   changelog. Require measured elapsed time or an explicit unavailable label
   on every reply including first messages, short answers and resumed work.
   Check boundaries, separate waits and reconcile totals. Preserve read-only
   behavior. Apply only the approved display preference to local Codex settings.
3. Verify examples and the full suite, scan the commit and independently
   review the exact revisions. Check real chats separately from static tests.
   Keep installation on the verified release until merge.
