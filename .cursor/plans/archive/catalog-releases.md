# Independent skill releases

Owner approved changes across the installed catalog, core edits, publication to
hadhwaryu/heman-skills main at cab38f9 and a separate local watcher upgrade
after owner review and manual merge. No CI, dependency or protection changes.

- Lead owns release_version.py, skill instructions, progress examples, test
  pins, docs and tests/test_catalog_versions.py. Start with failing CLI cases.
  Bump only changed skills, defaulting to 1.0.0 on first change. Retain higher
  versions, reject stale commits and prevent double bumps. Release Dev 4.0.13.
- Watcher worker owns automation/watch_release.py and tests/test_catalog_watcher.py.
  Test first. Activate reviewed changes independently of Dev version, preserve
  rollback, review, integrity and link gates and verify three-host pickup.
- Lead reruns tests and scans, checks committed scope, obtains fresh review,
  publishes for manual merge and verifies the watcher separately after merge.
