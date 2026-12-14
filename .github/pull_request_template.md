## What
<!-- One or two sentences. -->

Spec: docs/features/<feature>.md (if any)
Plan: .cursor/plans/archive/<name>.md (if any)

Requirement → test:
<!-- R1 → test name … (from /ship) -->

## Risk tier
<!-- Classify the actual diff. Treat unknown risk as high. -->
- [ ] Low: docs, tests, small refactors. Independent review required even for docs.
- [ ] Medium: core logic. Read the diff of changed logic files.
- [ ] High: touches a high-risk path below. Full human review.

High-risk paths for this repo:
- skills/heman-dev/SKILL.md
- skills/heman-dev/references/ship.md
- skills/heman-dev/references/independent-review.md
- skills/heman-dev/references/spec.md
- .cursor/hooks/*
- .github/workflows/*

## Independent review
- Independent reviewer and evidence link:
- Target branch / Base SHA / Head SHA:
- Round / Verdict:
- Findings, resolutions and deferrals:
- [ ] Approval covers the current target and both revisions. Required provider checks still apply.

## Tests
- [ ] Full suite passes; coverage floor not lowered
- [ ] New/updated tests:
- [ ] Security tests added or updated (docs/security.md category):
- [ ] UI tests for user-facing changes (web apps):

## Security
- [ ] No secrets in code, logs, messages, responses, or test fixtures
- [ ] New untrusted inputs validated; output escaped where rendered
- [ ] New network calls have timeouts; retries bounded
- [ ] New dependencies confirmed real and pinned

## Release
- [ ] New env vars/secrets added to .env.example and both GitHub environments (or none)
- [ ] Data migrations work with the previous version still running (or none)

## Change type
- [ ] One type only: behavior · refactor · dependencies · formatting · docs

## Docs updated
- [ ] As listed in the plan's "Docs to update"
