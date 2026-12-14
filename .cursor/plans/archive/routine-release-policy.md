# Routine Heman Dev patch releases

Session 279c50d4fbe24a078da77f503fa48cc4, hadhwaryu/heman-skills main 8259213a5c8cc80813d1ada3488f30b4700d9604.
User approved a separate policy PR for future independently reviewed routine releases.
Publish and correct this PR only. Human review and merge required. No rollout,
provider changes, new credentials, modification of PR 65 or retroactive authority.

- Test the trusted reviewer path through automation/merge_gate.py and routine_merge.py.
  Permit only the next patch in core metadata, heading and two matching test pins
  with optional reviewed release documentation. Verify immutable Git objects,
  exact changed paths and modes. Reject missing, mixed or ambiguous evidence.
- Keep the existing queue, review, authority, CI and protection requirements.
  Document the narrow exception in AGENTS.md, operator guidance and security notes.
- Run targeted failures first, full pytest, scans, independent review and PR checks.
  Use simulated provider data. No live merge or activation.
