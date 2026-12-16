# Focused verification for confirmed guides

Owner requests 4.0.19 on heman-skills main via a human-reviewed release PR. No automatic release merge. Benchmark a separate eligible hotfix after activation.

1. Test the verifier against clean single commits and reject drift, mixed changes, unsafe content and metadata. Validate raw blobs with the confirmed guide validator. Keep every scan, security tests and coverage floor. Include catalog, version and watcher regressions.
2. Document review before focused verification, a single candidate commit, evidence reuse only for unchanged revisions, full CI and existing operator gates. Update Heman Dev version, examples and pins.
3. Run the full release suite, obtain independent review and verify GitHub CI. Compare live hotfix with #99 including approval and installation.
