# Feature: spec skill

- Status: deprecated
- Risk: low
- Key files: `skills/spec/SKILL.md`, `docs/features/_template.md`

## Problem and goal

**Deprecated by** [unified-skills-pack.md](unified-skills-pack.md): spec/ship/Karpathy live inside `heman-dev`; no always-on Karpathy rules install.


New capabilities need a short, testable written spec before planning or code, so agents do not invent scope.

## Requirements

- R1. When invoked for a new capability on an onboarded repo, the agent shall write `docs/features/<slug>.md` from `_template.md` with status `proposed` and shall not write a plan or product code in that step. _(as-built)_
- R2. When interviewing, the agent shall batch at most 5 questions, skip what AGENTS/architecture/security already answer, and stop when requirements are testable. _(as-built)_
- R3. When writing requirements, each shall use "When …, the app shall …" and security shall list every new input/output/secret/external write (or "None" with reason). _(as-built)_

## Out of scope

Owning wait-words or branch Promote — those stay in `heman-dev`. Approving the spec (`specs approved`) is a heman-dev Signal.

## Experience

N/A. Hand-back shows the path and leaves status `proposed`.

## Data and interfaces

Creates/updates `docs/features/<slug>.md` only.

## Security

Spec content may describe secrets by **name** only. Category: sensitive data handling in docs — no secret values.

## Verification

- Automated: none yet.
- Manual: `/spec` or feature interview produces a proposed file matching the template sections.

## Open questions

None.

---

## How it works

Read context → interview → fill template top half → stop for `specs approved`.

## Tests

| Req | Test |
|---|---|
| R1–R3 | None — backlog |

## History

2026-11-24 · onboarding E4 as-built
