# humanizer-scale

## Goal

Add `humanizer` as its own human scale, invoked only by `/humanizer`, and keep it out of the heman-dev loop unless the user names a dev file to update.

## Done when

- R1 → `test_humanizer_exists_as_its_own_skill`
- R2 → `test_humanizer_is_not_a_heman_dev_extra`
- R3 → `test_dev_scale_changes_only_when_named`
- Pack map names the scale → `test_pack_docs_keep_human_scale_separate`

## Design

None: single new skill folder plus docs that point at it. `skills/heman-dev/SKILL.md` stays unchanged.

## Security

Pasted prose is untrusted (prompt injection, docs/security.md category 8). The skill treats that text as material. A file write happens only for a path the user names. On a dev-scale file the rewrite adds no fact, name, number, date, or citation.

## Tasks

- [x] Write failing tests for the slash-only gate, the split from heman-dev, and named-only dev updates. Check: `pytest tests/test_humanizer_scale.py` fails because the skill is missing.
- [x] Add `skills/humanizer/SKILL.md` with the pattern catalog and a Scale section. Check: R1–R3 tests pass.
- [x] Mention the human scale in README, architecture, AGENTS, the feature doc, and security. Check: `test_pack_docs_keep_human_scale_separate` passes. Do not edit `skills/heman-dev/SKILL.md`.

## Docs to update

docs/features/humanizer.md, docs/architecture.md, docs/security.md, AGENTS.md, README.md.

## Notes
