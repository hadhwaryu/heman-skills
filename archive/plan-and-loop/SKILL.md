---
name: plan-and-loop
description: "Use when starting a coding or writing task: turn it into a checkable plan, then execute task-by-task with self-verification instead of back-and-forth chat."
---

# Plan and Loop

Goal: minimize human back-and-forth. The human approves a plan once, then reviews finished results. Verification comes from checks, not from the human.

## Phase 1: Plan (one exchange, two at most)
- Restate the goal in 2-3 lines and list assumptions. Ask only questions that would block the work.
- Break the work into tasks small enough for one commit (roughly one feature slice, or one section of writing).
- For each task, state:
  - what changes
  - the files or sections touched
  - **Done when**: a concrete check (a test/lint/build/run command, or a rubric for writing)
- If the project has no verify command, make Task 1 "create one" (a test, script, or smoke check).
- Present the plan as a checklist and wait for approval.

## Phase 2: Execute one task at a time
- Implement the task, then run its check.
- If the check fails, read the error, fix it, and rerun. Do this up to 5 attempts without asking the human.
- Stay in scope. Put out-of-scope ideas in a "Later" list instead of doing them.
- When the check passes, give a short summary, the diff or draft, and a suggested commit message, then stop.
- If still failing after 5 attempts, stop. Say what failed, the two likeliest causes, and the decision needed.

## Writing tasks
- "Done when" is a rubric agreed in the plan: audience, length, must-cover points, tone, and format.
- Draft, self-review against the rubric, and revise once before presenting.
- Present the draft with a 2-3 line note on any rubric items it only partly meets.

## Rules
- Never ask "should I continue?" in the middle of a task. Ask only at task boundaries.
- Prefer the project's existing tests, lint, and build over ad-hoc checks.
- If the human corrects the same thing twice, propose adding it to the project rules file (CLAUDE.md, .cursorrules, AGENTS.md).
- If context gets long or confused, suggest starting a fresh session with an updated task prompt.