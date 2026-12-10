# Feature: heman-dev loop

The v2 behavior below is historical. See [Heman Dev v3](heman-dev-v3.md) for the current design.

- Status: built
- Risk: high
- Key files: `skills/heman-dev/SKILL.md`, `README.md` (gate summary)

## Problem and goal

Agents need one orchestrator for coding work on onboarded repos: named lanes, exact wait-words, branch hygiene, and Craft habits — without a second plan/build skill competing with it. The next step is always the green **Next** line; linked worktrees are out of scope.

## Requirements

- R1. When the user is only asking/explaining with no coding intent, the agent shall stay in Chat: no branch, no park, no `work.md`, no plan, no edits, no git mutate. _(as-built)_
- R2. When coding intent is clear but the lane is unnamed, the agent shall Park (ask which lane; no linked worktree; create no new branch until they name a coding lane, but keep an existing `wip/<id>` for this chat if `.cursor/work.md` already has one) and wait on `lane`. _(as-built)_
- R3. When the user says `feature` / New, the agent shall stay on `wip` through sharpen → interview → proposed spec and shall not create `feat/<slug>` until `specs approved`. _(as-built)_
- R4. When Waiting is `specs approved` and the user says that phrase, the agent shall mark the spec approved, Promote to `feat/<slug>` in the current checkout (from `main` when that `wip` has no commits of its own, otherwise rename), delete an empty `wip`, write the plan, and wait `plan approved`. _(as-built)_
- R5. When the user says an exact wait-word (`plan approved` / `let's build`, `ship`, `merge`, `sync main`, `where are we`), the agent shall perform only the matching Signal row. _(as-built)_
- R6. When building, the agent shall apply Craft (tests first, thin slices, doubt on non-trivial claims, security floor, Done bar) inside heman-dev rather than invoking a peer plan/build skill. _(as-built)_
- R7. When a coding lane opens, the agent shall do that job's edits in the current checkout and shall not create a linked worktree. _(as-built)_
- R8. When the lane is Chat, the agent shall not create a branch. _(as-built)_
- R9. When the lane is New and the user has not said `specs approved`, the agent shall not create `feat/`. _(as-built)_
- R10. When Promoting Fix, Update, Cleanup, or New on `specs approved`, the agent shall rename or create the named branch in the current checkout. _(as-built)_
- R11. When a build plan has two or more tasks that do not share files, do not depend on each other, and are not high-risk, the agent shall run those tasks together via subagents in this checkout (at most 4 at a time); the parent shall run each task's check before ticking it. Subagents shall not commit, push, checkout, or create a branch. High-risk tasks and tasks that share files stay on the parent. _(as-built)_
- R12. When a gate is still waiting (`lane`, `specs approved`, `ship`, `merge`) or the user said `sync main`, the agent shall not fan out implementation subagents. _(as-built)_
- R13. When a coding turn ends, the agent shall finish with a status list: finished steps marked ✅, the next wait-word as a larger green bold line (`#3fb950`), and later steps in plain text under it. The list is the end of the reply. The wait-word shall not be buried in a paragraph. Chat has no list. _(as-built)_

## Out of scope

Non-coding / situational jobs under `skills/situational/`. Full-repo security audit (`security-audit`) as a separate product skill. Linked git worktrees. Fan-out during spec, ship, merge, or `sync main`.

## Experience

N/A (agent procedure, not a product UI). Success is a step list: ticks on finished gates, the next word in large green type, and the steps still ahead in plain text.

## Data and interfaces

`.cursor/work.md` (local, uncommitted) for lane/phase/waiting/branch; `docs/features/<slug>.md`; `.cursor/plans/<slug>.md`. Branches live in the current checkout only.

## Security

No new runtime inputs. Git mutate only as Hygiene, Branch, Promote, and Signals allow. Named branch slug is kebab (letters, numbers, hyphens); user text is not used beyond that slug. Subagents do not read `.env` or commit. Category: input validation; prompt injection (subagent scope). See `docs/security.md`.

## Verification

- Automated: `tests/test_heman_dev_loop.py` and `tests/security/test_heman_dev_worktree.py` lock the procedure text.
- Manual: new Agent window Parks and shows the green **Next** lane prompt; `specs approved` is the first time `feat/<slug>` appears; a plan with two disjoint tasks names a fan-out.

## Open questions

None.

---

## How it works

Agent reads `skills/heman-dev/SKILL.md`. Scale table picks lane. Work stays in the current checkout on a normal branch. Park asks which lane. Promote creates or renames the named branch. New defers `feat/` until `specs approved`. Signals gate progression. Fan-out runs build tasks that do not share files and do not depend on each other in subagents (max 4) after `plan approved` / `let's build`. `sync main` leaves a `wip/*` that was never pushed, including another chat's park. Every coding reply ends with the status block (R13). Craft applies during build/hotfix.

## Tests

| Req | Test |
|---|---|
| R1 | Chat row in `skills/heman-dev/SKILL.md` (no branch, no edits); covered in spirit by R8 |
| R2 | `tests/test_heman_dev_loop.py::test_r2_park_asks_lane_no_worktree` |
| R3, R9 | `tests/test_heman_dev_loop.py::test_r9_feat_branch_only_after_specs_approved` |
| R4, R10 | `tests/test_heman_dev_loop.py::test_r10_promote_renames_or_creates_named_branch` |
| R5, R12 | `tests/test_heman_dev_loop.py::test_r12_no_implementation_fanout_mid_gate` |
| R13 | `tests/test_heman_dev_loop.py::test_r13_next_step_is_green_and_last` |
| Interview list | `tests/test_heman_dev_loop.py::test_interview_status_does_not_tick_spec` |
| Standalone spec | `tests/test_heman_dev_loop.py::test_standalone_spec_does_not_fake_park` |
| R6 | Craft section remains in `skills/heman-dev/SKILL.md` (procedure; no separate assertion yet) |
| R7 | `tests/test_heman_dev_loop.py::test_r7_coding_stays_in_current_checkout` |
| R8 | `tests/test_heman_dev_loop.py::test_r8_chat_creates_no_branch` |
| R11 | `tests/test_heman_dev_loop.py::test_r11_parallel_tasks_fan_out_during_build` |
| Slug rule | `tests/security/test_heman_dev_worktree.py::test_named_branch_slug_is_kebab_not_user_path` |
| Live wip | `tests/test_heman_dev_loop.py::test_sync_main_leaves_other_chats_wip` |
| Named lane | `tests/test_heman_dev_loop.py::test_named_lane_checks_existing_branch` |

## History

2026-11-24 · onboarding E4 as-built · deferred feat/ from PR #5
2026-11-24 · worktree + random `wip/` id; build fan-out for disjoint tasks · `.cursor/plans/archive/isolated-worktrees.md`
2026-11-27 · drop linked worktrees; current checkout + green Next only · `.cursor/plans/drop-heman-dev-worktrees.md`
