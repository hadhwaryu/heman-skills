# Publish 4.0.16 and diagnose automatic installation

User requests a PR for the reviewed reliability changes and automatic installation repair.
Session 3f8dfc8d32404ad986fb3315df771bc8, hadhwaryu/heman-skills, main 1a9620599509aeec3e5b68cbc4703d4e4b702bcb.
Publication only. No merge, live policy change, credentials or installation from a candidate.

1. Carry over the tested delivery-reliability tree from 0223796054a18ae6744ca30db0d3a692868ee279.
   Verify the cleanup, runner, docs and version pins using the lifecycle suite.
2. Reproduce the watcher failure against existing evidence. Only with separate
   security approval, extend automation/watch_release.py and the watcher tests,
   security and operations guides. Reject ambiguous or missing evidence.
3. Verify final versions, full suite, scans and independent review before PR.
   Verify CI. The installed watcher can only be upgraded after human merge.
