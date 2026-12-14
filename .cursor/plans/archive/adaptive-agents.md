# Adaptive delegation

The user approved the proposed update to hadhwaryu/heman-skills on main,
including build, publication and merge subject to human review and human merge.
Strict mode applies. No changes to permissions, installation or CI.

1. Pin automatic selection, worker boundaries, progress and recovery in
   tests/test_heman_dev_loop.py. Confirm failures against the old skill.
2. Update skills/heman-dev/SKILL.md and references/agent-orchestration.md.
   Success means independent tasks fan out when useful and permitted,
   coupled tasks stay serial, and failed delegation preserves approval gates.
3. Exercise representative scenarios, run pytest and security scans,
   archive this plan and obtain independent review before publication.
