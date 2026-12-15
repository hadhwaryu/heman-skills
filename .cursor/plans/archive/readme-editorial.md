# Heman README v3.2

Apply the owner’s first-reader review to the shared skill on main. Publish a separate PR for human review by explicit owner request. No activation or merge.

1. Check that the skill can identify an omitted reader action without treating every product as a desktop app. Pin the release version and test a missing cancellation action, a covered action and an unknown action. Document public label input in docs/security.md and cover blank and oversized labels.
2. Update the entry, examples, refresh guide and rubric to prioritize a first result, verified differentiation, concise navigation and visual hierarchy. Preserve read-only audits and the evidence requirements.
3. Run the full Python suite, Bandit and secret scans. Verify the new behavior against the Whisper draft and independently review the commit.
