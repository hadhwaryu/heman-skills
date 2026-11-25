# README flow

## Goal

Make `README.md` match the shipped loop and the work still open, and drop the repeated pack-split and the old ASCII gate dump.

## Done when

- The README shows the lane path (Chat, Park worktree, `specs approved` → `feat/`, fan-out, ship, merge) and a skill map.
- The status list (ticks, green next step, plain steps ahead) is in the README.
- `docs/backlog.md` no longer lists the README expansion. Architecture roadmap step 3 is done.
- Check: read `README.md` and confirm those sections. `python3 -m pytest -q --no-cov` still passes.

## Design

None: docs only.

## Security

None: no new inputs, outputs, secrets, or external writes. Category: n/a.

## Tasks

- [x] Rewrite `README.md` with the lane diagram, the skill map, the status list, install, and the open backlog. Check: those sections are present and the old ASCII dump is gone.
- [x] Remove the README backlog row and mark architecture roadmap step 3 done. Correct the stale "no CI" debt row. Check: `docs/backlog.md` and `docs/architecture.md`.

## Docs to update

`README.md`, `docs/backlog.md`, `docs/architecture.md`.

None: `docs/features/`, `docs/security.md`, `docs/operations.md`, `AGENTS.md`.

## Notes

CI tests job stays red at hook coverage 70 against `COV_MIN` 79. Same failure as `main`. Not part of this plan.
