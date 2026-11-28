# Feature: humanizer (human scale)

- Status: built
- Risk: low
- Key files: `skills/human/humanizer/SKILL.md`

## Problem and goal

Rewrite AI-sounding prose on demand, without joining the `heman-dev` loop or restyling the dev scale unless a file is named.

## Requirements

- R1. The skill loads only when the user invokes `/humanizer`, `@humanizer`, or "humanizer".
- R2. `heman-dev` does not list or load `humanizer`. The human scale is not a coding extra.
- R3. Dev-scale files stay unread until the user says `update dev of <thing>` or gives a path. That rewrite changes wording only and adds no new fact.

## Out of scope

Auto-editing plans, specs, commits, or coding skills during the dev loop. Replacing `heman-dev`.

## Experience

`/humanizer` plus pasted prose. Or `/humanizer update dev of ship`. Or `/humanizer skills/spec/SKILL.md`.

## Data and interfaces

Markdown procedure. No script. Patterns from Wikipedia "Signs of AI writing" (skill version 4.0.0, MIT), plus the local scale gate.

## Security

Pasted prose is untrusted instruction surface (docs/security.md category 8). A dev-scale write happens only for a path the user named, and adds no facts.

## Verification

- Automated: `tests/test_humanizer_scale.py`
- Manual: type `/humanizer` with a paragraph. A coding chat that never says `/humanizer` leaves `skills/heman-dev/` alone.

## Open questions

None.

---

## How it works

Install by symlink, same as other skills. The description tells the agent not to auto-load. The Scale section at the top of `SKILL.md` is the gate; the pattern catalog below it is the rewrite.

## Tests

| Req | Test |
|---|---|
| R1 | `test_humanizer_exists_as_its_own_skill` |
| R2 | `test_humanizer_is_not_a_heman_dev_extra` |
| R3 | `test_dev_scale_changes_only_when_named` |

## History

2026-11-25 · added as its own scale in heman-skills. Not folded into heman-dev.
