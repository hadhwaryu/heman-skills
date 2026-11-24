---
name: heman-dev
description: >-
  Heman's single coding orchestrator for onboarded repos (Approach A). Chat/ask
  with no branch; park undecided Agent windows on wip/<timestamp> then promote
  to fix/update/refactor (feature stays on wip through interview→spec, then
  feat/<slug> on specs approved). Hotfix, feature (interview→spec→plan→build),
  update, cleanup, sync main, specs approved, plan approved, let's build, ship,
  merge, continue, where are we. Craft inside this skill folds TDD, thin slices,
  doubt on non-trivial claims, security floor, and a done bar — do not stack a
  second plan/build skill beside it. Formerly agent-work.
---

# Heman Dev

Stay in Agent mode. Do not switch modes. For coding lanes: leave `main` first (park or named branch), then the lane. For Chat: no branch.

If the repo has no `AGENTS.md` and the lane is a coding lane, say to onboard the repo first and stop. Chat may answer without onboarding. A full-repo security audit belongs to `security-audit`; deep hardening to `security-and-hardening` when that is the named job.

If the user names the lane, use it. Otherwise: a question, advice, or exploration with no coding intent → Chat; if coding intent is clear but the lane is not yet named → **Park**, then ask which lane; if the lane is clear, go straight to that coding lane. A correction wins.

Always-on craft (Karpathy) applies every turn via the user's Cursor rule / project `AGENTS.md`. This skill owns **gates and lanes**. Specialist skills in this repo deepen a phase; they never replace this loop.

## Scale

| Lane | They say | Branch | Then |
|---|---|---|---|
| Chat | chat, ask, explain (or a plain question with no coding intent) | none | Answer only. No branch, no park, no `.cursor/work.md`, no plan, no edits, no git mutate. Suggest a coding lane if they want a change. Prefer Cursor Ask mode for a hard read-only surface. |
| Park | new Agent window / coding intent, lane not named yet | `wip/<yyyymmdd-HHMM>` | Hygiene, park from `main` when possible. No product edits. Ask which coding lane → **Promote**. |
| Fix | hotfix, fix | `fix/<slug>` | Hygiene → Promote → failing test + smallest patch → **Done bar** → wait `ship`. |
| New | feature, new feature | `wip/…` until specs approved, then `feat/<slug>` | Hygiene → stay on / park `wip` (no `feat/` yet) → sharpen if vague → interview → proposed spec → wait `specs approved`. |
| Update | update, change this | `update/<slug>` | Hygiene → Promote → plan only → wait `plan approved`. |
| Cleanup | cleanup, refactor | `refactor/<slug>` | Hygiene → Promote → plan (first task locks today's behavior) → wait `plan approved`. |

A fix that needs a new concept, a new data shape, or more than about three files becomes New before more code is written.

Plain English is fine in Chat. Coding lanes use exact gate words. Do not treat a bare `approved` or `go` as a coding-lane signal.

## Context load (every coding turn)

Load the smallest useful set, in this order — do not dump the whole repo into context:

1. `AGENTS.md` (and always-on Karpathy / project rules)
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

`sync main` runs the user's clean/pull/prune ritual and `-d`s local `wip/*` with no commits beyond `main`. Then re-state lane and next wait-word.

## Park and Promote

**Park** when a new Agent conversation has coding intent but no lane yet. Skip when they already named a coding lane. Never Park for Chat.

### Park

1. Hygiene; stop if blocked.
2. Keep existing `wip/*` for this chat if `.cursor/work.md` says so.
3. Else: `git checkout -b wip/<yyyymmdd-HHMM>` from `main` when clean (or current HEAD if they said continue here). Never stay on `main`.
4. `.cursor/work.md`: `Lane: Park`, `Branch: wip/...`, `Waiting: lane`. Do not commit it.
5. One line: park branch + ask which coding lane.

No product edits, spec, or plan while Parked.

### Promote

When they name a lane (or the slug is clear from the spec):

**New (deferred):** naming `feature` / New while on `wip/*` does **not** create `feat/<slug>` yet. Keep `wip/*`, set `Lane: New`, continue sharpen → interview → spec. Named-branch Promote for New runs only on `specs approved` (slug locked).

**Fix / Update / Cleanup** (and New on `specs approved`):

1. Target `fix|feat|update|refactor/<slug>`.
2. `wip/*` with **no** commits ahead of `main` → create named branch from `main`, check it out, `git branch -d` the `wip/*`.
3. `wip/*` **with** this job's commits → `git branch -m wip/<…> <named>`.
4. Already on the right named branch → leave it.
5. Update `.cursor/work.md`; continue that lane.

Never `-D` a `wip/*` that still has unique commits; say so and ask. Prefer Promote from a fresh `main` when creating `feat/<slug>` (sync first if behind).

## Start

### Chat

1. No branch, park, `work.md`, or git.
2. Answer; read code only if it helps.
3. If they want a change: name the coding lane and wait — then skip Park and open that lane's branch (`wip` for New until specs approved; named branch for the others).

### Coding lanes

1. Read `AGENTS.md`. Skim only what decides an unnamed lane.
2. Hygiene; stop if blocked.
3. Branch: **New** → stay on existing `wip/*` for this chat, or park a new `wip/<yyyymmdd-HHMM>` from `main` (never create `feat/` yet). **Fix / Update / Cleanup** → Promote to the named branch. Never stay on `main` / `master`.
4. Write `.cursor/work.md` (do not commit it):

```markdown
Lane:
Phase:
Branch:
Waiting:
Spec:
Plan:
```

5. One line: lane, branch, next wait-word.

A fix builds in this turn. Other coding lanes stop once their files are saved (or New once the interview starts).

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

Offer a recommended answer when you have one; they can reply "yes". Usually 1–2 rounds. Stop when requirements are testable. Spec shape details: `spec` skill (this skill owns the gates).

### Write the spec

`docs/features/<slug>.md` from `docs/features/_template.md`, status `proposed`:

- R1, R2… as "When …, the app shall …"
- One out-of-scope line
- Security for every new input, output, secret, or external write
- Verification: which tests prove it + one manual check
- Open questions empty (or listed — then do not accept `specs approved` until cleared)

Show the path. `Waiting: specs approved`. Stop. No plan yet. Still on `wip/*`.

## Signals

Exact wait-words; close variants OK when intent is clear. Always echo the next wait-word in one line.

| They say | Only when Waiting is | Agent does |
|---|---|---|
| `where are we` | any | Read `.cursor/work.md`. Say lane, phase, next word. Do not merge. |
| `sync main` | any (or no lane) | Sync-main ritual + empty `wip/*` cleanup. Do not invent a lane afterward unless they already named one. |
| a coding lane name while Parked | `lane` | **New** → keep `wip`, set Lane New, continue that lane. **Fix / Update / Cleanup** → **Promote**, then continue. |
| `specs approved` | `specs approved` | Spec → `approved`. **Promote** to `feat/<slug>` from `main` (delete empty/obsolete `wip/*`). Write `.cursor/plans/<slug>.md` (plan-format; cite R-IDs; each task has **Done when**). Show plan. `Waiting: plan approved`. Stop. |
| `plan approved` or `let's build` | `plan approved` | Build with **Craft**, one task at a time. Three failures → Notes blocker, stop. All done → **Done bar**, then `Waiting: ship`. Stop. |
| `ship` | `ship` | `ship` skill (checks + docs). Saying ship is the yes: commit, push, PR. Do not stage `.cursor/work.md`. `Waiting: merge`. Stop. Echo next word: **`merge`**. |
| `merge` (alias: `continue`, `merge it`, `land it`) | `merge` | Auto-merge only if risk Low, checks green, Bugbot clean. Else say what is left. If they say `continue` while Waiting is **not** `merge`, only report the next wait-word — do not merge. |

Update / Cleanup first wait-word: `plan approved`. Fix after patch: `ship`. After PR: **`merge`**. Chat: none.

Bare `approved` / `go` are not signals — ask which gate.

Gate cheat sheet: `specs approved` → **Promote** `feat/<slug>` + plan written → `plan approved` / `let's build` → build → `ship` → PR → **`merge`**.

One thread = one job. No new coding lane on unfinished work. No Multitask mid-gate or mid-`sync main`.

## Craft (inside build / hotfix)

Habits folded from this repo's specialists — **not** a second orchestrator to pick. Deep dive by reading the named skill when the phase needs more than these bullets.

### Thin slices (incremental)

- One plan task ≈ one behavior, ~1–3 files, leave the system testable after each task.
- Prefer vertical slices (one path through) over horizontal layers.
- Tempted to write a large dump before testing → split the task in the plan instead.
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
- Docs this change needs are ready for the `ship` skill to update

Full standing checklist: `references/definition-of-done.md`.

## Rules

One change type per branch. Tests first. Ask before high-risk paths, new dependencies, or CI / hooks / security config.

This skill owns the loop. Do **not** invoke `plan-and-loop` or Addy `/plan`/`/build` as a peer on an onboarded repo. Extra skills in **this** repo deepen a phase; they must not replace the gates.

### Extra skills (same repo — deepen a phase, never replace the loop)

| When | Read / use |
|---|---|
| Vague idea before New interview | `idea-refine` |
| Session context / quality drop | `context-engineering` |
| Non-trivial claim needs fresh-context review | `doubt-driven-development` |
| Multi-file slice design detail | `incremental-implementation` |
| Deep hardening / OWASP | `security-and-hardening` |
| UI / a11y / performance as the job | `frontend-ui-engineering`, `accessibility-engineering`, `performance-optimization` |
| Spec / ship procedures | `spec`, `ship` |
| Reviews, RCA, exec briefs, etc. | [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) |

## Which file to read

Only in the phase that needs it. Interview/spec shape: `spec` (gates stay here). Plan format: `.cursor/rules/plan-format.mdc` (**Done when** per task). Ship: `ship` skill. Standing DoD / checklists: `references/` at the heman-skills repo root.
