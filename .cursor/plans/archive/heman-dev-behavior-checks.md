# Heman Dev behavior checks

- [x] Define natural-language prompts and observable action expectations for the existing lanes and gates.
- [x] Test a local evaluator against successful, reordered, and unauthorized action traces.
- [x] Integrate version-matched source verification and stage appropriate checks into existing references.
- [x] Run the full suite, security tests and scans. Record the limits of offline evidence.

Verification: 118 tests passed at the existing 79% hook-coverage floor.
Bandit, redacted Gitleaks history and working-tree scans, and diff checks passed.
The local grader was tested with synthetic traces. Cross-host agent behavior
and a Heman Whisper pilot are separate follow-up validation.
