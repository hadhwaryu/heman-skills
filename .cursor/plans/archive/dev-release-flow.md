# Release Heman Dev with its changes

Owner approved automatic versioning, 4.0.11, testing and a publication-only
PR for manual review and merge. Target hadhwaryu/heman-skills main at 8f30240.
Keep the existing watcher, CI, dependencies, protections and review rules.

1. Write failing tests for a missing bump, repeat preparation, drift,
   unrelated work, invalid inputs and successful watcher activation.
2. Add a version helper in skills/heman-dev/scripts, call its read-only
   check from session verification for this repository, and document the
   automatic preparation step and post-merge verification in the skill,
   README and docs. Update the version, examples and matching tests.
3. Verify the entire diff and suite, security checks and independent review.
   Publish only after attestation and monitor CI. The owner merges on GitHub.
   Confirm activation separately after merge when observable.
