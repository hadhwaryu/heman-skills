# Version the release watcher
Session 9cf42204b8a74ea2a2f0affc1cf79321, hadhwaryu/heman-skills into main.
User requested the activation flow through eligible merge and cleanup. Standing scope includes publication and bounded corrections. Infrastructure requires human review and merge. No protection, credential, CI, pilot or hook changes.
1. Lead adapts the trusted activation engine. Check pinned versions, inventory, atomic switch and rollback.
2. Installer worker owns automation/install_watcher.py and tests/test_install_watcher.py. Test installation, migration and recovery with isolated homes and mocked launchd.
3. Watcher worker owns automation/watch_release.py and tests/test_watch_release.py. Test owner squash, restricted automatic evidence, CI and stale data.
4. Lead verifies integration with real local Git and simulated provider, documents deployment, checks full suite and independent review before publication. Monitor CI and verify actual merge and retirement only after human merge.
Workers use separate temporary fixtures and no shared caches. Same update scope throughout.
