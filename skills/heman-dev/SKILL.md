---
name: heman-dev
description: >-
  Heman's Agent-mode development loop for onboarded repos. Hotfix builds
  immediately. Feature interviews first, then waits for specs approved
  (writes the plan), then plan approved / let's build (implements), then
  ship (commit, push, PR). Update and cleanup plan first. Use when the user
  says hotfix, feature, new feature, update, cleanup, specs approved,
  plan approved, let's build, ship, continue, or where are we. Formerly
  agent-work. This is the single coding orchestrator — do not stack a second
  plan/build skill beside it.
---

# Heman Dev

Stay in Agent mode. Do not switch modes. Branch first, then the lane.

If the repo has no `AGENTS.md`, say to onboard the repo first and stop. A security audit belongs to the `security-audit` skill.

If the user names the lane, use it. Otherwise judge from the code and say the lane in one line. A correction wins.

Always-on craft (Karpathy) applies every turn via the user's Cursor rule / project `AGENTS.md`. This skill owns **gates and lanes**, not a second personality.

## Scale

| Lane | They say | Branch | Then |
|---|---|---|---|
| Fix | hotfix, fix | `fix/<slug>` | Failing test and the smallest patch. Stop. Wait for `ship`. |
| New | feature, new feature | `feat/<slug>` | Interview, then write the spec only. Stop. Wait for `specs approved`. |
| Update | update, change this | `update/<slug>` | Plan only. Show it. Stop. Wait for `plan approved`. |
| Cleanup | cleanup, refactor | `refactor/<slug>` | Plan whose first task locks today's behavior. Show it. Stop. Wait for `plan approved`. |

A fix that needs a new concept, a new data shape, or more than about three files stops and becomes New before more code is written.

## Start

1. Read `AGENTS.md`. Skim only the code that decides an unnamed lane.
2. If the checkout is dirty with unrelated work, stop and say so.
3. Create the branch unless already on it. Never stay on `main` or `master`.
4. Write `.cursor/work.md` and do not commit it:

```markdown
Lane:
Phase:
Branch:
Waiting:
Spec:
Plan:
```

5. One line back: lane, branch, and the word you are waiting for.

A fix builds in this turn. Every other lane stops once its files are saved (or, for New, once the interview starts).

## New feature

They describe what they want in a few sentences. Do not write the plan yet. Do not write code.

### Interview

Understand the real job before writing requirements. Read `AGENTS.md`, `docs/architecture.md`, `docs/security.md`, related feature docs, and skim the code that this will touch. Do not ask anything those already answer.

Ask creative, pointed questions — not a generic checklist. Infer the product intent from what they said, then probe the hard parts they may not have named. Batch at most 5 numbered questions per round so they can answer briefly. Prefer questions like:

- What must be true on day one vs what can wait?
- What would make this feel wrong or unfinished when they try it?
- Where does this collide with an existing flow, score, or screen?
- What should never happen, even if the model or a vendor misbehaves?
- How will they know, in one glance or one command, that it worked?

Offer a recommended answer when you have one; they can reply "yes". Usually 1–2 rounds. Stop when the requirements are testable.

### Write the spec

Write `docs/features/<slug>.md` from `docs/features/_template.md` with status `proposed`:

- Requirements as R1, R2… in the form "When …, the app shall …"
- One out-of-scope line
- Security for every new input, output, secret, or external write
- Verification: which tests will prove it, plus one manual check
- Open questions empty (or still listed — then do not accept `specs approved` until cleared)

Show the path. Set `Waiting: specs approved`. Stop. No plan yet.

## Signals

Exact wait-words. Accept close variants ("the specs are approved", "plan approve, let's build") when the intent is clear. Always echo the next wait-word in one line.

| They say | Only when Waiting is | Agent does |
|---|---|---|
| `where are we` | any | Read `.cursor/work.md`. Say lane, phase, and the next word. Do not merge. |
| `specs approved` | `specs approved` | Mark the spec `approved`. Write `.cursor/plans/<slug>.md` per `.cursor/rules/plan-format.mdc`, citing requirement IDs without restating the spec. Each plan task needs a **Done when** check (test, lint, command, or rubric). Show the plan. Set `Waiting: plan approved`. Stop. |
| `plan approved` or `let's build` | `plan approved` | Build using **Craft** below, one task at a time. Three failures on a task: write the blocker under Notes and stop. When all tasks are done, set `Waiting: ship` and stop. |
| `ship` | `ship` | Follow the `ship` skill through checks and docs. Saying ship is the yes: commit, push, and open the PR. Do not ask again. Do not stage `.cursor/work.md`. Set `Waiting: merge` and stop. Bugbot reviews the PR on its own. |
| `continue` | `merge` | Auto-merge only when ship risk is Low, required checks are green, and Bugbot has nothing to change. Otherwise say what is left. Any other `continue` only reports the next word. |

For Update and Cleanup, the first wait-word is `plan approved` (no spec gate). For Fix, the first wait-word after the patch is `ship`.

Do not treat a bare `approved` or `go` as a signal. Ask which gate they mean: `specs approved` or `plan approved`.

## Craft (inside build / hotfix)

Light habits folded from TDD / debug / security — not a second skill to pick.

### Tests first (red → green)
- Behavior change or bugfix: write or update a failing test that fails for the right reason, then minimal code to pass, then tidy.
- Discover this repo's test command from `AGENTS.md` / CI. Prefer focused tests in the loop; full suite before `ship`.
- Do not delete, skip, or weaken tests to get green.

### Stop the line (when something breaks)
1. Stop adding features. Preserve the error output.
2. Reproduce. Name the likely cause in one line.
3. Smallest fix. Re-run the failing check (up to 3 attempts on a heman-dev task, then stop with Notes).
4. Guard with a test when the bug was behavioral.

### Security floor (every change)
- No secrets in code, logs, commits, or workflow payloads. Never read/print `.env`.
- Treat external input as untrusted; validate; escape rendered output.
- Every network call: timeout. Every retry: ceiling.
- Ask before new dependencies, CI/hooks/security config, or high-risk paths.
- Deeper hardening / full-repo audit: `security-and-hardening` or `security-audit` only when that is the job.

## Rules

One change type per branch. Tests first. Ask before high-risk paths, new dependencies, or CI, hooks, or security config.

Do not invoke `plan-and-loop` (or Addy `/plan`/`/build`) as a peer of this skill on an onboarded repo — this skill owns the loop. Situational skills (code-review, RCA, exec-summary, office docs) stay separate jobs.

## Which file to read

Only in the phase that needs it. Interview and spec shape: the `spec` skill's interview and "Write the spec" sections (this skill owns the gates). Plan format: `.cursor/rules/plan-format.mdc` (include **Done when** per task). Ship: the `ship` skill, with the commit rule above.
