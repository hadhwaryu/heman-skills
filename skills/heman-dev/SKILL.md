---
name: heman-dev
description: >-
  Heman's single coding orchestrator for onboarded repos (Approach A). Chat/ask
  with no branch and no worktree; park a new Agent window in its own git
  worktree on wip/<6-digit random> (new id if that branch exists) then promote
  to fix/update/refactor. Feature stays on that wip through interview→spec,
  then feat/<slug> on specs approved, same worktree. During build, independent
  plan tasks fan out to subagents. Hotfix, feature (interview→spec→plan→build),
  update, cleanup, sync main, specs approved, plan approved, let's build, ship,
  merge, continue, where are we. Owns gates, lanes, Craft, plus inlined spec and
  ship procedures and the Karpathy craft floor under references/ — do not stack a
  second plan/build skill beside it. Formerly agent-work.
---

# Heman Dev

Stay in Agent mode. Do not switch modes. For coding lanes: leave the shared primary checkout first (own worktree on a park or named branch), then the lane. For Chat: no branch and no worktree. Chat never creates a worktree or a branch.

If the repo has no `AGENTS.md` and the lane is a coding lane, say to onboard the repo first and stop. Chat may answer without onboarding. A full-repo security audit belongs to `security-audit`; deep hardening to `security-and-hardening` when that is the named job.

If the user names the lane, use it. Otherwise: a question, advice, or exploration with no coding intent → Chat; if coding intent is clear but the lane is not yet named → **Park**, then ask which lane; if the lane is clear, go straight to that coding lane. A correction wins.

This skill owns **gates, lanes, Craft, spec, ship, and the Karpathy craft floor**. Read `skills/heman-dev/references/karpathy-guidelines.md` on every coding turn (not a separate Cursor rule). Spec and ship procedures live under `skills/heman-dev/references/` (`spec.md`, `ship.md`). Extras under `skills/extras/` deepen a phase; situational skills under `skills/situational/` are other jobs — they never replace this loop.

## Scale

| Lane | They say | Branch | Then |
|---|---|---|---|
| Chat | chat, ask, explain (or a plain question with no coding intent) | none | Answer only. No branch, no worktree, no park, no `.cursor/work.md`, no plan, no edits, no git mutate. Suggest a coding lane if they want a change. Prefer Cursor Ask mode for a hard read-only surface. |
| Park | new Agent window / coding intent, lane not named yet | `wip/<6-digit random>` in a new worktree | Hygiene, park from `main` when possible. No product edits. Ask which coding lane → **Promote**. |
| Fix | hotfix, fix | `fix/<slug>` in the job worktree | Hygiene → Promote → failing test + smallest patch → **Done bar** → wait `ship`. |
| New | feature, new feature | `wip/<random>` worktree until specs approved, then `feat/<slug>` in that same worktree | Hygiene → stay on / park `wip` (no `feat/` yet) → sharpen if vague → interview → proposed spec → wait `specs approved`. |
| Update | update, change this | `update/<slug>` in the job worktree | Hygiene → Promote → plan only → wait `plan approved`. |
| Cleanup | cleanup, refactor | `refactor/<slug>` in the job worktree | Hygiene → Promote → plan (first task locks today's behavior) → wait `plan approved`. |

A fix that needs a new concept, a new data shape, or more than about three files becomes New before more code is written.

Plain English is fine in Chat. Coding lanes use exact gate words. Do not treat a bare `approved` or `go` as a coding-lane signal.

## Context load (every coding turn)

Load the smallest useful set, in this order — do not dump the whole repo into context:

1. `AGENTS.md` and this skill's Karpathy craft (`references/karpathy-guidelines.md`)
2. Spec + architecture / security docs for this feature
3. Source files for the **current task only**
4. Fresh error / test output for this iteration
5. Conversation history (compact; prefer `where are we` + `.cursor/work.md` over re-deriving state)

When quality drops (wrong patterns, invented APIs): re-read `AGENTS.md` + the files for this task; do not keep pushing. Deeper session setup: `context-engineering`.

## Hygiene (Park and coding lanes)

**Report** — do not mutate except park / named branch / Promote as this skill directs:

1. `git status -sb` and whether on `main` / behind `origin/main`.
2. If dirty with unrelated work, or wrong branch for the lane: stop. Tell them `sync main` or continue here if the dirt is this job.
3. Never pull / stash / reset / delete branches unless they said `sync main` (or an explicit git instruction), except deleting an empty/obsolete `wip/*` on Promote. Never mutate git from Chat or from a side chat that only asked a question.

`sync main` runs the user's clean/pull/prune ritual. Remove a linked worktree before `git branch -d` only when that ritual already deletes the branch: it is contained in `main` and its upstream is gone. A `wip/*` that was never pushed has no upstream; leave it and name it. Never remove a `wip/*` worktree only because it has no commits ahead of `main`. That checkout is a live Park or New chat, including another chat. Ignored files such as `.cursor/work.md` are not uncommitted, so they are not a reason to delete the worktree. If a worktree the ritual does remove still has uncommitted files, do not force-remove it; name the path and leave it. Then end with the **Status block**.

## Isolate

Each coding chat works in its own linked git worktree and branch. Do not checkout the job branch in the primary worktree (the checkout other chats share). A timestamp-only `wip/` name is not enough: two chats in the same minute, or a branch already checked out, still clash.

**Already isolated.** If this process is already in a linked worktree whose branch is not `main` / `master`, and `.cursor/work.md` records that branch for this chat (or this session was given its own worktree and branch), stay there. Do not stack a second worktree.

**New temporary wip** (Park, or New before specs approved, when this chat has no worktree yet):

1. Hygiene; stop if blocked. Only if the primary checkout has uncommitted files for this job and they said continue here: stay in that checkout, say other chats can clash, and do not run `git worktree add`. A clean tree does not use this exception.
2. Pick a 6-digit id: `python3 -c 'import secrets; print(secrets.randbelow(900000) + 100000)'`.
3. If `git show-ref --verify --quiet refs/heads/wip/<id>` succeeds, or the worktree path already exists, pick another id.
4. The id must match `^[0-9]{6}$` before it is used. Path is a sibling of the repo, not inside it: `"$(dirname "$root")/$(basename "$root")-wip-<id>"` where `root` is `git rev-parse --show-toplevel`. Quote the path. Do not put user text in the worktree path. Keep this directory after Promote. Do not move it onto a branch slug.
5. `git worktree add -b wip/<id> <path> main` (use `master` if there is no `main`).
6. Do all further file and git work for this chat in that path. Record `Branch: wip/<id>` and `Worktree: <path>` in `.cursor/work.md` there. Do not commit `work.md`.

**Named lane that skipped Park** (Fix / Update / Cleanup in the first message): same steps, with branch `fix|update|refactor/<slug>` instead of `wip/<id>`. The directory still uses the same 6-digit id from step 2, so the path stays `<repo>-wip-<id>`. Slug is a short kebab token (letters, numbers, hyphens). Before `git worktree add`, if `git show-ref --verify --quiet refs/heads/<named>` succeeds, or `git worktree list` already shows `<named>`, stop and name that branch. Do not add a second worktree onto it. Do not create `feat/` until `specs approved`.

If the sibling directory is not writable, stop and say so. Do not create the worktree inside the repo.

## Park and Promote

**Park** when a new Agent conversation has coding intent but no lane yet. Skip when they already named a coding lane. Never Park for Chat.

### Park

1. Hygiene; stop if blocked.
2. Keep the existing worktree and `wip/*` for this chat if `.cursor/work.md` says so.
3. Else run **New temporary wip** under Isolate. Never stay on `main` in the primary worktree, except Isolate's continue-here case (dirty job files they asked to keep).
4. `.cursor/work.md`: `Lane: Park`, `Branch: wip/<id>`, `Worktree: <path>`, `Waiting: lane`. Do not commit it.
5. End with the **Status block** for Park. Include the worktree path on the heading line.

No product edits, spec, or plan while Parked.

### Promote

When they name a lane (or the slug is clear from the spec). Promote inside the job worktree. Do not checkout the named branch in the primary worktree.

**New (deferred):** naming `feature` / New while on `wip/*` does **not** create `feat/<slug>` yet. Keep `wip/*` and its worktree, set `Lane: New`, continue sharpen → interview → spec. Named-branch Promote for New runs only on `specs approved` (slug locked).

**Fix / Update / Cleanup** (and New on `specs approved`):

1. Target `fix|feat|update|refactor/<slug>`.
2. `wip/*` with **no** commits ahead of `main` → inside the job worktree, `git checkout -b <named> main` (uncommitted job files stay in the worktree), then `git branch -d` the old `wip/<id>` if nothing else has it checked out. This is the path that starts `feat/<slug>` from `main`.
3. `wip/*` **with** this job's commits → inside the job worktree, `git branch -m <named>`. Do not recreate that branch from `main`; that would drop the commits.
4. Already on the right named branch → leave it.
5. Update `.cursor/work.md` (`Branch`, `Worktree`); continue that lane. The worktree directory stays the sibling path from Isolate.

Never `-D` a `wip/*` that still has unique commits; say so and ask. Sync first if `main` is behind before creating `feat/<slug>` on the no-commit path.

## Start

### Chat

1. No branch, no worktree, no park, no `work.md`, no git.
2. Answer; read code only if it helps.
3. If coding intent is clear and the lane is unnamed, Park (new `wip/<id>` worktree) in this turn. If they name the lane in the same turn, skip the Park question and open that lane's worktree (`wip/<id>` for New until specs approved; named branch for Fix / Update / Cleanup). Do not checkout that branch in the primary worktree.

### Coding lanes

1. Read `AGENTS.md`. Skim only what decides an unnamed lane.
2. Hygiene; stop if blocked.
3. Branch: **New** → stay on this chat's existing `wip/*` worktree, or run **New temporary wip** (never create `feat/` yet). **Fix / Update / Cleanup** → Isolate or Promote to the named branch in the job worktree. Never stay on `main` / `master` in the primary worktree.
4. Write `.cursor/work.md` in the job worktree (do not commit it):

```markdown
Lane:
Phase:
Branch:
Worktree:
Waiting:
Spec:
Plan:
```

5. End with the **Status block**. Include the worktree path on this line only when this turn created it.

A fix builds in this turn. Other coding lanes stop once their files are saved (or New once the interview starts). On that New stop, set Waiting to `interview` and end with the interview status list. Do not tick Spec proposed until the spec file is written.

## New feature

Few sentences from them. No plan yet. No code yet. Stay on `wip/*` through sharpen, interview, and proposed spec.

### Sharpen (when still a vibe)

If the ask is too vague for testable requirements: one short divergent/convergent pass (who for, success look, day-one vs later, what not to build). Offer a recommended direction. For a full ideation one-pager, use `idea-refine` — then return here for the spec interview. Do not skip straight to a sprawling spec.

### Interview

Read `AGENTS.md`, `docs/architecture.md`, `docs/security.md`, related feature docs, and skim the code this will touch. Do not ask what those already answer.

Batch at most 5 pointed questions. Prefer:

- What must be true on day one vs what can wait?
- What would make this feel wrong when they try it?
- Where does this collide with an existing flow, score, or screen?
- What should never happen if the model or a vendor misbehaves?
- How will they know in one glance or one command that it worked?

Offer a recommended answer when you have one; they can reply "yes". Usually 1–2 rounds. Stop when requirements are testable. Set Waiting to `interview` for this whole stretch, including sharpen. End each of those turns with the interview status list. Do not tick Spec proposed until the spec file is written. Spec shape details: `skills/heman-dev/references/spec.md` (gates stay here).

### Write the spec

`docs/features/<slug>.md` from `docs/features/_template.md`, status `proposed`:

- R1, R2… as "When …, the app shall …"
- One out-of-scope line
- Security for every new input, output, secret, or external write
- Verification: which tests prove it + one manual check
- Open questions empty (or listed — then do not accept `specs approved` until cleared)

Show the path. `Waiting: specs approved`. Stop. No plan yet. Still on `wip/*`. End with the **Status block**.

## Signals

Exact wait-words; close variants OK when intent is clear. End the reply with the **Status block**. Do not bury the wait-word in a paragraph.

## Status block

Every coding turn ends with this list. Chat does not. The status list is the end of the reply. Nothing follows it. Do not bury the wait-word in a paragraph.

One heading line: **lane** and `` `<branch>` ``. Then the steps for that lane, in order.

- A finished step starts with ✅. It is not green.
- The step they must do is a heading, green and bold, and larger than the other lines: `### <span style="color:#3fb950">🟢 **Next:** say `<exact wait-word>`</span>`. Two legal words at one gate share that line (`plan approved` or `let's build`).
- Later steps stay plain, under the green line. No tick. No color. Short names only.
- Add the worktree path on the heading line only on the turn that created the worktree.
- `where are we` prints this list and stops.

Copy the list for the current Waiting. Do not add steps from another lane.

**New**, Waiting `interview` (sharpen or interview; spec file not written yet):

```markdown
**New** · `wip/<id>`

- ✅ Parked

### <span style="color:#3fb950">🟢 **Next:** answer the questions</span>

- Spec
- Plan
- Build
- Ship
- Merge
```

Do not tick Spec proposed until the spec file is written. Do not use the Park list on this turn.

**Park** (Waiting `lane`):

```markdown
**Park** · `wip/<id>`

- ✅ Worktree ready

### <span style="color:#3fb950">🟢 **Next:** say `feature`, `hotfix`, `update`, or `cleanup`</span>
```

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
| a coding lane name while Parked | `lane` | **New** → keep `wip`, set Lane New, set Waiting to `interview`, continue that lane, end with the interview status list. **Fix / Update / Cleanup** → **Promote**, then continue. |
| `specs approved` | `specs approved` | Spec → `approved`. If this chat has no job worktree, Isolate before Promote. **Promote** to `feat/<slug>` inside the job worktree (from `main` only when `wip` has no commits of its own; otherwise `git branch -m`). Delete an empty/obsolete `wip/*`. Do not create `feat/` before this word. Write `.cursor/plans/<slug>.md` (plan-format; cite R-IDs; each task has **Done when**; mark a task `[parallel]` only when it does not share files and it does not depend on another task). Show plan. `Waiting: plan approved`. Stop. |
| `plan approved` or `let's build` | `plan approved` | Build with **Craft**. **Fan-out** runs `[parallel]` tasks that do not share files and do not depend on another task; every other task is one at a time. Three failures → Notes blocker, stop. All done → **Done bar**, then `Waiting: ship`. Stop. |
| `ship` | `ship` | Follow `skills/heman-dev/references/ship.md` (checks + docs). Saying ship is the yes: commit, push, PR. Do not stage `.cursor/work.md`. `Waiting: merge`. Stop. End with the **Status block**; **Next** is `merge`. |
| `merge` (alias: `continue`, `merge it`, `land it`) | `merge` | Auto-merge only if risk Low, checks green, Bugbot clean. Else say what is left, then the **Status block**. If they say `continue` while Waiting is **not** `merge`, print the **Status block** only — do not merge. |

Update / Cleanup first wait-word: `plan approved`. Fix after patch: `ship`. After PR: **`merge`**. Chat: none.

Bare `approved` / `go` are not signals — ask which gate.

Gate cheat sheet: `specs approved` → **Promote** `feat/<slug>` + plan written → `plan approved` / `let's build` → build → `ship` → PR → **`merge`**.

One thread = one job, one branch, one worktree. No new coding lane on unfinished work. Implementation subagents run only under **Fan-out**. Do not fan out while Waiting is `lane`, `specs approved`, `ship`, or `merge`. Do not fan out while Waiting is `interview`. Do not fan out during `sync main`.

## Fan-out (big builds)

A large task is a plan with two or more tasks that do not share files and do not depend on each other. Speed comes from running that wave together after the gate, not from skipping the gate. When writing the plan, mark a task `[parallel]` only when it does not share files and it does not depend on another task. If the tag is missing, use that same test. A task that depends on an earlier task stays on the parent even when the files do not overlap.

On `plan approved` / `let's build` only:

1. Group `[parallel]` tasks that are not marked ⚠ (high-risk path) and that do not depend on an unfinished task. Spawn one subagent per task in that set, at most 4 at a time. Further tasks wait for the next wave.
2. Each subagent gets only its task, its files, and the test command. It writes the failing test first, then the code, in this job's worktree. It does not commit, push, checkout, create a branch or worktree, read secrets or `.env`, or edit files outside its task.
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
| Vague idea before New interview | `idea-refine` |
| Session context / quality drop | `context-engineering` |
| Non-trivial claim needs fresh-context review | `doubt-driven-development` |
| Multi-file slice design detail | `incremental-implementation` |
| Deep hardening / OWASP | `security-and-hardening` |
| UI / a11y / performance as the job | `frontend-ui-engineering`, `accessibility-engineering`, `performance-optimization` |
| Desk / product visual one-shot | `heman-design` (`/heman-design`) |
| Reviews, RCA, exec briefs, career, etc. | `skills/situational/*` in this pack |

## Which file to read

Only in the phase that needs it. Karpathy craft: `skills/heman-dev/references/karpathy-guidelines.md`. Interview/spec shape: `skills/heman-dev/references/spec.md` (gates stay here). Plan format: `.cursor/rules/plan-format.mdc` (**Done when** per task). Ship: `skills/heman-dev/references/ship.md`. Standing DoD / checklists: `references/` at the heman-skills repo root.
