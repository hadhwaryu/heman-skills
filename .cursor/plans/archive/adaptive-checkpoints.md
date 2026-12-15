# Continue from the first unfinished step

The owner approved the adaptive Heman Dev update and scenario tests, including
core guidance. Target hadhwaryu/heman-skills main at e7fc9e3.
Local implementation and verification only under the selected repository rules.
Workflow changes need human review and merge. No installation, operator,
authorization or protection changes.

1. Reproduce redundant checks with CLI tests. In session.py and coordination.py
   offer explicit reuse for verified suites across clarification notes only.
   Require matching inputs, environment, clean Git evidence and valid history.
   Keep publication blocked until current evidence is recorded. Document trust
   boundaries in docs/security.md and references/session-v4.md.
2. Test ordinary-language routing in tests and evals. Update SKILL.md and
   intent, workflow and delivery guidance. Cover small work, follow-ups,
   direct delivery, existing PRs, restrictions, drift and ambiguity. Require
   one job, no repeated work, mandatory checks and no new authority.
3. Run the full suite, security checks and independent review of the commit.
   Separate simulated conversations from observed CLI outcomes.

## Manual delivery follow-up

The owner subsequently authorized a fresh publication-only handoff for
hadhwaryu/heman-skills main at c70ab55. Apply the existing changes from
25f3b16, preserve the updated main content, and compare the patch. Run
the full suite and scans, obtain fresh independent review, publish a PR
and follow CI. The owner reviews and merges manually. No automated merge.
