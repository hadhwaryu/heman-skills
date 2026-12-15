# Visible progress and early stall recovery

Update 530bf41779424d6aae037901d7665d35 targets hadhwaryu/heman-skills main at f51eac0f05a7b2c5bd50c33b702898b413b3dc0d.
The user's direct implementation and PR request covers this plan, branch publication,
in-scope corrections and CI monitoring. Human review and merge only.

1. Pin visible milestones, early diagnosis, useful parallel investigations,
   serial fallback and honest waits in tests/test_v401_behavior.py and
   tests/test_visible_progress.py. Confirm failures before updating guidance.
2. Update heman-dev references/workflow.md and references/agent-orchestration.md,
   evals/conversations.json and evals/README.md. Require evidence and next
   action before the user asks. Reject duplicate retries and invented progress.
   Preserve permissions, worker ownership, retry limits and review requirements.
3. Archive this plan, run the focused and full suites, security checks and
   independent review of the committed diff. Publish one PR and monitor CI.
   No runtime timer, installation, release, permission or infrastructure changes.
