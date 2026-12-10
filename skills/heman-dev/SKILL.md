---
name: heman-dev
description: >-
  Run the engineering lifecycle in Codex, Claude Code or Cursor. Use for
  repository discussion, hotfixes, features, updates, cleanup, review, audits,
  specification and plan approvals, shipping, merging, status and recovery.
  Owns the workflow gates and delegates specialist tasks to individual skills.
metadata:
  version: "3.0.0"
---

# Heman Dev 3.0.0

Read the project's AGENTS.md and the [Karpathy guidelines](references/karpathy-guidelines.md)
before coding. Use the user's intent when it is clear. A bare “approved”, “go” or
“continue” does not authorize a consequential action.

| Command | Workflow |
| --- | --- |
| `chat` | Read-only discussion. No state, branch, worktree, or edits. |
| `hotfix` | Isolate in `fix/<slug>`. Reproduce, write a failing test, make the smallest fix and verify. |
| `feature` | Isolate in `wip/<id>`, clarify requirements, and write a spec for approval. |
| `update` | Isolate in `update/<slug>`, analyze impact and prepare a plan for approval. |
| `cleanup` | Isolate in `refactor/<slug>`. Plan characterization tests and behavior-preserving refactoring. |
| `review` | Read-only engineering review of the requested change. |
| `audit` | Read-only architecture or security audit. Get explicit authorization before remediating. |
| `specs approved` | Approve the written spec, promote its existing WIP branch to `feat/<slug>` and prepare the plan. |
| `plan approved` or `let's build` | Approve the stated plan and implement in verified slices. |
| `ship` | Verify, independently review, commit, push and open the PR. |
| `merge` | Verify eligibility and explicit authorization, merge when permitted, then retire owned resources. |
| `status` or `where are we` | Read state and report the current phase and any real blocker. |
| `resume` | Recover the known session and continue from its recorded phase and approvals. |
| `abort` | Retire only safely disposable session resources. Preserve user work. |
| `sync main` | Fetch the default branch and refresh remote refs without switching, resetting, or deleting other sessions. |

Ask which coding lane only when materially ambiguous. Clear preapproved scope
can satisfy the corresponding gates. Preserve explicit approval for merging and
other consequential decisions outside that scope.

## Workspace and execution

Use the [workspace guide](references/workspace.md) and its `session.py` helper.
Prefer an isolated worktree assigned by the host. Maintain one session per job.
Keep the current branch and workspace visible when they matter. Session IDs,
branch slugs and workspace ownership come from the helper. Never switch or
delete another session's branch. Never read or stage secret files such as
`.env`.

For features, use the [spec guide](references/spec.md) before a plan. For plans,
state each slice's expected behavior, affected files, test and acceptance
criteria. Start each behavioral slice with a failing test and preserve existing
tests and controls. Use characterization tests before refactoring. Stop a slice
on regression, reproduce and isolate it, then rerun its checks. Apply the repo's
quality and security checks. Record the reason for non-trivial decisions.

With host support, delegate independent build slices after approval only,
at most four concurrently, with disjoint files and no dependency between slices.
The lead owns Git mutations and reruns each check. Extras deepen a phase and
situational skills handle review, audit and other specialist tasks. Humanizer
runs independently when explicitly invoked. For AI behavior and upstream
contributions, see [specialized engineering checks](references/specialized-checks.md).

## Delivery

Use the [ship guide](references/ship.md) for verification, independent review,
publication and merge. High-risk changes need human review and must never be
merged automatically. After confirmed merge, perform the cleanup steps the
session owns and hand host-owned workspace retirement to the host. Report the
specific reason any cleanup step was blocked.

Show compact status when it helps, for example:

```text
Feature · feat/smart-dictation
Spec ✓ | Plan ✓ | Build 3/5
Waiting for implementation completion
```

If `.cursor/work.md` already has `Branch: wip/<id>`, use that branch on the heading line instead of `no branch yet`.

**New**, Waiting `specs approved`:

```markdown
**New** · `wip/<id>`

- ✅ Parked
- ✅ Spec proposed

### <span style="color:#3fb950">🟢 **Next:** say `specs approved`</span>

- Plan
- Build
- Ship
- Merge
```

**New**, Waiting `plan approved` (after `specs approved` promoted to `feat/<slug>`):

```markdown
**New** · `feat/<slug>`

- ✅ Parked
- ✅ Spec approved
- ✅ Plan written

### <span style="color:#3fb950">🟢 **Next:** say `plan approved` or `let's build`</span>

- Build
- Ship
- Merge
```

**Update or Cleanup**, Waiting `plan approved`:

```markdown
**Update** · `update/<slug>`

- ✅ Branch ready
- ✅ Plan written

### <span style="color:#3fb950">🟢 **Next:** say `plan approved` or `let's build`</span>

- Build
- Ship
- Merge
```

Use **Cleanup** and `refactor/<slug>` on that lane.

**Fix**, after the patch, Waiting `ship`:

```markdown
**Fix** · `fix/<slug>`

- ✅ Branch ready
- ✅ Patch and tests

### <span style="color:#3fb950">🟢 **Next:** say `ship`</span>

- Merge
```

**Any lane**, Waiting `ship` after a build:

```markdown
**New** · `feat/<slug>`

- ✅ Plan approved
- ✅ Build done

### <span style="color:#3fb950">🟢 **Next:** say `ship`</span>

- Merge
```

**Any lane**, Waiting `merge`:

```markdown
**New** · `feat/<slug>`

- ✅ Build done
- ✅ PR open

### <span style="color:#3fb950">🟢 **Next:** say `merge`</span>
```

Swap the lane name and branch for Fix, Update, and Cleanup. There is no step under Merge.

| They say | Only when Waiting is | Agent does |
|---|---|---|
| `where are we` | any | Read `.cursor/work.md`. Print the **Status block** only. Do not merge. |
| `sync main` | any (or no lane) | User's sync-main ritual. Leave a `wip/*` that was never pushed, including another chat's park. Do not invent a lane afterward unless they already named one. |
| a coding lane name while Parked | `lane` | **New** → create/keep `wip`, set Lane New, set Waiting to `interview`, continue that lane, end with the interview status list. **Fix / Update / Cleanup** → **Promote**, then continue. |
| `specs approved` | `specs approved` | Hygiene first; if `.cursor/work.md` has a job `wip/*`, check it out before Promote. Spec → `approved`. **Promote** to `feat/<slug>` (from `main` only when `wip` has no commits of its own; otherwise `git branch -m`). Delete an empty/obsolete `wip/*`. Do not create `feat/` before this word. Write `.cursor/plans/<slug>.md` (plan-format; cite R-IDs; each task has **Done when**; mark a task `[parallel]` only when it does not share files and it does not depend on another task). Show plan. `Waiting: plan approved`. Stop. |
| `plan approved` or `let's build` | `plan approved` | Build with **Craft**. **Fan-out** runs `[parallel]` tasks that do not share files and do not depend on another task; every other task is one at a time. Three failures → Notes blocker, stop. All done → **Done bar**, then `Waiting: ship`. Stop. |
| `ship` | `ship` | Follow `skills/heman-dev/references/ship.md` (checks + docs). Saying ship is the yes: commit, push, PR. Do not stage `.cursor/work.md`. `Waiting: merge`. Stop. End with the **Status block**; **Next** is `merge`. |
| `merge` (alias: `continue`, `merge it`, `land it`) | `merge` | Auto-merge only if risk Low, checks green, Bugbot clean. Else say what is left, then the **Status block**. If they say `continue` while Waiting is **not** `merge`, print the **Status block** only — do not merge. |

Update / Cleanup first wait-word: `plan approved`. Fix after patch: `ship`. After PR: **`merge`**. Chat: none.

Bare `approved` / `go` are not signals — ask which gate.

Gate cheat sheet: `specs approved` → **Promote** `feat/<slug>` + plan written → `plan approved` / `let's build` → build → `ship` → PR → **`merge`**.

One thread = one job, one branch. No new coding lane on unfinished work. Implementation subagents run only under **Fan-out**. Do not fan out while Waiting is `lane`, `specs approved`, `ship`, or `merge`. Do not fan out while Waiting is `interview`. Do not fan out during `sync main`.

## Fan-out (big builds)

A large task is a plan with two or more tasks that do not share files and do not depend on each other. Speed comes from running that wave together after the gate, not from skipping the gate. When writing the plan, mark a task `[parallel]` only when it does not share files and it does not depend on another task. If the tag is missing, use that same test. A task that depends on an earlier task stays on the parent even when the files do not overlap.

On `plan approved` / `let's build` only:

1. Group `[parallel]` tasks that are not marked ⚠ (high-risk path) and that do not depend on an unfinished task. Spawn one subagent per task in that set, at most 4 at a time. Further tasks wait for the next wave.
2. Each subagent gets only its task, its files, and the test command. It writes the failing test first, then the code, in this checkout. It does not commit, push, checkout, or create a branch. It does not read secrets or `.env`, or edit files outside its task.
3. The parent waits, runs that task's Check, and ticks the plan only if the check passes. Three failures → Notes, stop that task (do not keep spawning it).
4. Tasks that share files, depend on an earlier task, or touch a high-risk path run on the parent, one at a time, after the waves they depend on.

Read-only survey subagents are allowed during interview when the code spans multiple modules. They do not edit files and they do not mutate git. A hotfix that is one patch does not fan out.

## Craft (inside build / hotfix)

Habits folded from this repo's specialists — **not** a second orchestrator to pick. Deep dive by reading the named skill when the phase needs more than these bullets.

### Thin slices (incremental)

- One plan task ≈ one behavior, ~1–3 files, leave the system testable after each task.
- Prefer vertical slices (one path through) over horizontal layers.
- Tempted to write a large dump before testing → split the task in the plan instead. Disjoint tasks stay one behavior each; **Fan-out** runs them together.
- Do not commit unless they said `ship` (or an explicit commit ask); "slice done" means tests green + task ticked, not a git commit mid-loop.

### Tests first (red → green)

- Behavior change or bug fix: failing test for the right reason → minimal code → tidy.
- Test command from `AGENTS.md` / CI. Focused tests in the loop; full suite before `ship`.
- Never delete, skip, or weaken tests to get green. Patterns: `references/testing-patterns.md`.

### Stop the line

1. Stop adding features. Preserve the error output.
2. Reproduce. Name the likely cause in one line.
3. Smallest fix. Re-run the check (up to 3 attempts per task, then Notes).
4. Guard with a test when the bug was behavioral.

### Doubt (non-trivial only)

A decision is non-trivial when it adds branching, crosses a module boundary, asserts something types cannot prove, or has irreversible blast radius.

Before that decision stands (and before `Waiting: ship` on a non-trivial change):

1. **Claim** in 2–3 lines + why it matters.
2. **Self-adversary**: how would this be wrong? List 1–3 disproofs.
3. Fix or accept with a one-line reason.

Skip for mechanical renames, clear one-line fixes, or when they asked for speed over verification. Full fresh-context review: `doubt-driven-development`.

### Security floor (every change)

- No secrets in code, logs, commits, or workflow payloads. Never read/print `.env`.
- Untrusted input at every boundary (HTTP, files, vendor payloads, **LLM output**); validate; escape rendered output.
- Network: timeout. Retry: ceiling. Ask before new deps, CI/hooks/security config, or high-risk paths.
- Abuse case: for new inputs/outputs, one sentence on how it could be misused — first test if relevant.
- Deeper hardening / audit: `security-and-hardening` or `security-audit`. Checklist: `references/security-checklist.md`.

### Done bar (before `Waiting: ship`)

Standing bar for every coding lane (complements per-task acceptance / **Done when**):

- Task acceptance criteria met; new behavior covered by tests that failed before the change
- No weakened/skipped tests; lint/format clean for touched paths
- Scoped to the task — no drive-by refactors
- Security floor applied for any new input/output/secret
- Docs this change needs are ready for ship (`references/ship.md`) to update

Full standing checklist: `references/definition-of-done.md` at the heman-skills repo root.

## Rules

One change type per branch. Tests first. Ask before high-risk paths, new dependencies, or CI / hooks / security config.

This skill owns the loop. Do **not** invoke `plan-and-loop` (archived under `archive/plan-and-loop/`) or Addy `/plan`/`/build` as a peer on an onboarded repo. Extra skills under `skills/extras/` deepen a phase; situational skills under `skills/situational/` are other jobs — they must not replace the gates.

### Extra skills (`skills/extras/` — deepen a phase, never replace the loop)

| When | Read / use |
|---|---|
| Vague idea before New interview | `idea-refine` (grill mode when alignment needs relentless questions) |
| Session context / quality drop | `context-engineering` |
| Non-trivial claim needs fresh-context review | `doubt-driven-development` |
| Multi-file slice design detail | `incremental-implementation` |
| Tests-first depth at agreed seams | `test-driven-development` |
| Hard bug / unclear root cause | `debugging-and-error-recovery` |
| Shrink a noisy but correct diff | `code-simplification` |
| Module / API seam design | `api-and-interface-design` |
| Shared domain language / glossary | `domain-modeling` |
| Deep hardening / OWASP | `security-and-hardening` |
| UI / a11y / performance as the job | `frontend-ui-engineering`, `accessibility-engineering`, `performance-optimization` |
| Live browser confirmation of a UI path | `browser-testing-with-devtools` |
| Desk / product visual one-shot | `heman-design` (`/heman-design`) |
| Reviews, RCA, exec briefs, career, handoff, prototype, etc. | `skills/situational/*` in this pack |

## Which file to read

Only in the phase that needs it. Karpathy craft: `skills/heman-dev/references/karpathy-guidelines.md`. Interview/spec shape: `skills/heman-dev/references/spec.md` (gates stay here). Plan format: `.cursor/rules/plan-format.mdc` (**Done when** per task). Ship: `skills/heman-dev/references/ship.md`. Standing DoD / checklists: `references/` at the heman-skills repo root.
After merge and cleanup, give the PR and completion result.
