# Drop heman-dev linked worktrees

## Goal
Remove Isolate / linked-worktree ceremony from `heman-dev`. Keep lanes, wait-words, and the green **Next** status block. Coding stays in the current checkout on a normal branch. Spec: `docs/features/heman-dev-loop.md`.

## Done when
- R2 → park asks for a lane; no `git worktree add`
- R7 → coding uses the current checkout
- R8 → Chat creates no branch
- R10 → Promote creates or renames the named branch in this checkout
- R11 → fan-out in this checkout; subagents do not commit/push/checkout
- R13 → green Next status block kept
- Feature doc, README, architecture, security, and spec reference updated

## Design
None: single-component procedure change.

## Security
Removed worktree-path threat. Kept kebab branch slug and subagent `.env`/commit ban.

## Tasks
- [x] Write failing tests for the no-worktree loop
- [x] Rewrite `skills/heman-dev/SKILL.md` (no Isolate / worktree)
- [x] Clear feature + related docs
- [x] Run pytest; confirm green

## Docs to update
`docs/features/heman-dev-loop.md`, `docs/architecture.md`, `docs/security.md`, `README.md`, `AGENTS.md`, `skills/heman-dev/references/spec.md`

## Notes
First apply was lost when unified-skills-pack landed on main; re-applied on `update/drop-heman-dev-worktrees`.
