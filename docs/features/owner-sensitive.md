# Owner-approved sensitive application delivery

Proposed for human adoption. The owner requested one approval per sensitive task,
then automated verification, independent review, protected delivery and cleanup.

1. Bind an external owner signature to a new session, repository, main base,
   task, exact permitted paths, operations and expiry. Refuse revocation,
   stale evidence, excess scope and reuse across sessions.
2. Keep the five existing application profiles and their source boundaries.
   Only explicitly scoped sensitive application behavior qualifies. Policy,
   automation, infrastructure, CI, secrets, unknown risk and human-only
   repository rules stay manual. Never authorize adoption through this route.
3. Require lead verification and separate full-diff approval for each head.
   Pin its tree locally and on GitHub. Keep all provider protections, counted
   approval, exclusive main, one squash attempt and verified retirement.
4. Install only after human review, merge and separate pilot qualification.
   No change to credentials, enrollment, rules or existing delivery modes.

Tests in test_owner_sensitive.py cover 1–2 and candidate evidence for 3.
Exercise production integration against a disposable copy and mocked provider.
For 3–4 a separately authorized pilot must reject retarget, withdrawal,
stale review and failed CI, then prove counted approval, parent, tree,
branch deletion and journal cleanup. Never use a production PR as the pilot.

The signed Whisper exception also covers explicitly scoped native hotkeys
and a directly accompanying transcription coordinator change. Both local
and provider checks require a changed handler for coordinator edits.
Ordinary applications retain the original boundaries. Qualify signed
consent in the isolated README pilot using the [rollout guide](../../automation/owner-sensitive/README.md).
The pilot cannot authorize application changes or production activation.
