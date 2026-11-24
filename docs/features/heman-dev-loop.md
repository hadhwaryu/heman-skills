# Feature: heman-dev loop

- Status: built
- Risk: medium
- Key files: `skills/heman-dev/SKILL.md`, `README.md` (gate summary)

## Problem and goal

Agents need one orchestrator for coding work on onboarded repos: named lanes, exact wait-words, branch hygiene, and Craft habits — without a second plan/build skill competing with it.

## Requirements

- R1. When the user is only asking/explaining with no coding intent, the agent shall stay in Chat: no branch, park, `work.md`, plan, edits, or git mutate. _(as-built)_
- R2. When coding intent is clear but the lane is unnamed, the agent shall Park on `wip/<yyyymmdd-HHMM>` and ask which lane. _(as-built)_
- R3. When the user says `feature` / New, the agent shall stay on `wip` through sharpen → interview → proposed spec and shall not create `feat/<slug>` until `specs approved`. _(as-built)_
- R4. When Waiting is `specs approved` and the user says that phrase, the agent shall mark the spec approved, Promote to `feat/<slug>` from `main` (delete empty/obsolete `wip`), write the plan, and wait `plan approved`. _(as-built)_
- R5. When the user says an exact wait-word (`plan approved` / `let's build`, `ship`, `merge`, `sync main`, `where are we`), the agent shall perform only the matching Signal row. _(as-built)_
- R6. When building, the agent shall apply Craft (tests first, thin slices, doubt on non-trivial claims, security floor, Done bar) inside heman-dev rather than invoking a peer plan/build skill. _(as-built)_

## Out of scope

Non-coding jobs (reviews, RCA, career, office docs) — those live in heman-agent-skills. Full-repo security audit (`security-audit`) as a separate product skill.

## Experience

N/A (agent procedure, not a UI). Success is: correct branch + next wait-word echoed each turn.

## Data and interfaces

`.cursor/work.md` (local, uncommitted) for lane/phase/waiting; `docs/features/<slug>.md`; `.cursor/plans/<slug>.md`.

## Security

No new runtime inputs. Git mutate only as Hygiene/Promote/Signals allow. Secrets never read/printed (Craft security floor). Category: N/A runtime; agent-procedure misuse → follow never-do in AGENTS.md once filled.

## Verification

- Automated: none yet (skills are markdown procedures).
- Manual: run Chat → Park → feature → specs approved → confirm `feat/` created only after approval; `where are we` reflects Waiting.

## Open questions

None.

---

## How it works

Agent reads `skills/heman-dev/SKILL.md`. Scale table picks lane; Park/Promote manage branches; New defers `feat/`; Signals table gates progression; Craft section applies during build/hotfix.

## Tests

| Req | Test |
|---|---|
| R1–R6 | None — backlog: characterization / checklist tests for skill procedures |

## History

2026-11-24 · onboarding E4 as-built · deferred feat/ from PR #5
