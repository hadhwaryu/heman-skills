# Feature: ship skill

- Status: deprecated
- Risk: medium
- Key files: `skills/ship/SKILL.md`

## Problem and goal

**Deprecated by** [unified-skills-pack.md](unified-skills-pack.md): spec/ship/Karpathy live inside `heman-dev`; no always-on Karpathy rules install.


When work is done, land it safely: verify nothing weakened, run checks the repo defines, update living docs, then commit/push/PR — without designing new scope.

## Requirements

- R1. When shipping, if on `main`/`master`, the agent shall create a named branch and move the work there before committing. _(as-built)_
- R2. When a plan exists, the agent shall refuse ship until every task is ticked (Tiny/hotfix may have no plan). _(as-built)_
- R3. When verification fails within scope, the agent shall attempt fixes up to 3 times then stop with the blocker. _(as-built)_
- R4. When `heman-dev` Waiting is `ship` and the user says `ship`, the agent shall commit, push, and open the PR without asking again; shall not stage `.cursor/work.md`. _(as-built)_
- R5. When ship completes, the agent shall leave Waiting as `merge` and tell the user how to review by risk. _(as-built)_

## Out of scope

Deploy/production release (operations doc). Starting `security-audit` during ship.

## Experience

N/A. Output: PR URL + next word `merge`.

## Data and interfaces

Git branch/commit/push; GitHub PR via `gh`; may archive plans under `.cursor/plans/archive/`.

## Security

Must not commit secrets; scanners (gitleaks etc.) when available. Guard hooks deny `.env` reads when present.

## Verification

- Automated: none for the skill text; product repos use their AGENTS.md commands.
- Manual: ship a Tiny docs change → PR opens on non-main branch.

## Open questions

None.

---

## How it works

Preflight → weaken check → verify → optional review → docs → learn prompt → PR.

## Tests

| Req | Test |
|---|---|
| R1–R5 | None — backlog |

## History

2026-11-24 · onboarding E4 as-built
