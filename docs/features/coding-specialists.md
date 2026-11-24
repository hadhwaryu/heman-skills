# Feature: coding specialist extras

- Status: built
- Risk: low
- Key files: `skills/{idea-refine,context-engineering,doubt-driven-development,incremental-implementation,security-and-hardening,frontend-ui-engineering,accessibility-engineering,performance-optimization}/`

## Problem and goal

Deepen a coding phase (ideation, context, doubt, slices, security, UI, a11y, perf) without replacing `heman-dev` / `spec` / `ship`.

## Requirements

- R1. When a specialist skill is used, its banner shall state that `heman-dev` owns the loop and the specialist must not replace it. _(as-built)_
- R2. When the ask is still a vague idea before New interview, `idea-refine` may run then return to heman-dev for the spec interview. _(as-built)_
- R3. When agent quality drops or a session starts cold, `context-engineering` may be used to reload the smallest useful context. _(as-built)_
- R4. When a non-trivial claim needs fresh-context review, `doubt-driven-development` may be used; Craft already embeds a lighter doubt pass. _(as-built)_

## Out of scope

Non-coding packs in heman-agent-skills. Empty stub directories under `skills/` that lack `SKILL.md`.

## Experience

N/A. Invoked by skill name when the phase needs depth.

## Data and interfaces

Markdown procedures; some include local scripts (e.g. `accessibility-engineering/scripts/audit-a11y.sh`, `idea-refine/scripts/idea-refine.sh`).

## Security

`security-and-hardening` deepens OWASP work; still no secret values in skill text. Scripts must not print secrets. [VERIFY] script PATH dependencies.

## Verification

- Automated: none.
- Manual: open a specialist `SKILL.md` and confirm orchestration banner + phase guidance.

## Open questions

None.

---

## How it works

Extras are optional reads during matching Craft/phase work; heman-dev’s “Extra skills” table points to them.

## Tests

| Req | Test |
|---|---|
| R1–R4 | None — backlog (optional: assert every extra SKILL.md contains orchestration banner) |

## History

2026-11-24 · onboarding E4 as-built
