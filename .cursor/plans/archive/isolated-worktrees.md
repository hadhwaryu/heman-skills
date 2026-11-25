# Isolated worktrees and build fan-out

## Goal

Stop concurrent coding chats from clashing on one checkout, and finish large builds sooner by running independent tasks in parallel. Extends `docs/features/heman-dev-loop.md` (R2 revised, R7–R12).

## Done when

- R2 → `tests/test_heman_dev_loop.py::test_r2_park_worktree_and_random_wip`
- R7 → `tests/test_heman_dev_loop.py::test_r7_job_stays_out_of_primary_checkout`
- R8 → `tests/test_heman_dev_loop.py::test_r8_chat_creates_no_worktree`
- R9 → `tests/test_heman_dev_loop.py::test_r9_feat_branch_only_after_specs_approved`
- R10 → `tests/test_heman_dev_loop.py::test_r10_promote_renames_inside_job_worktree`
- R11 → `tests/test_heman_dev_loop.py::test_r11_parallel_tasks_fan_out_during_build`
- R12 → `tests/test_heman_dev_loop.py::test_r12_no_implementation_fanout_mid_gate`
- Path rule → `tests/security/test_heman_dev_worktree.py::test_worktree_path_rejects_user_text`

## Design

Two ways to avoid a branch clash:

1. **Unique branch in the shared checkout** (`git checkout -b wip/<random>`). Two chats still share one working tree, and git refuses a branch that is already checked out.
2. **Linked worktree per coding chat** plus a 6-digit random `wip/` id, retried when the name or path exists. The primary checkout stays where it is. Feature work still becomes `feat/<slug>` only on `specs approved`, inside that same worktree.

Recommend 2. A chat that is already alone in a linked worktree on a non-`main` branch keeps that checkout (do not stack a second worktree).

Two ways to speed up a large task:

1. **Fan out at every phase**, including spec and ship. Subagents would race the wait-words and git.
2. **Fan out only during build**, and only for tasks that do not share files, do not depend on each other, and are not high-risk. Cap 4. Parent owns git, secrets, and the task check. Gates stay single-threaded. Read-only survey subagents are allowed during interview.

Recommend 2.

```mermaid
flowchart LR
  Primary[Primary checkout stays put]
  Wip[worktree wip/random]
  Feat[same worktree feat/slug]
  Wave[parallel subagents same worktree]
  Primary --> Wip
  Wip -->|specs approved| Feat
  Feat -->|plan approved| Wave
```

## Security

New outputs: worktree path and branch name. Threat: a slug or id taken from user text becomes a path (`..`, absolute path). Mitigation: id is six digits from `secrets`; the path is a sibling of the repo built only from that id and the repo basename; user text never enters the path. Subagents do not commit, push, checkout, or read `.env`. Category: input validation; prompt injection (subagent scope); no secrets. No new network calls.

## Tasks

- [x] Write failing tests for R2 and R7–R12 plus the worktree path rule. Check: `pytest tests/test_heman_dev_loop.py tests/security/test_heman_dev_worktree.py` fails on today's skill text.
- [x] ⚠ Implement isolation, Promote, and fan-out in `skills/heman-dev/SKILL.md`. Check: those tests pass.
- [x] Update README flow, architecture, feature doc, and security.md. Check: feature doc lists R2 and R7–R12 mapped to the tests above; `git diff` shows no hook, CI, or coverage-floor edits.

## Docs to update

- `docs/features/heman-dev-loop.md`
- `docs/architecture.md`
- `docs/security.md`
- `README.md` (gate summary; the feature doc points at it)

None: `docs/operations.md`, `AGENTS.md` (no new command or env var).

## Notes

Review pass: Chat no longer skips Park when the lane is unnamed; continue-here stays in the primary checkout only for dirty job files; worktree directory is not moved onto a slug; fan-out ban during `sync main` is its own sentence; `feat/` comes from `main` only when `wip` has no commits of its own.
