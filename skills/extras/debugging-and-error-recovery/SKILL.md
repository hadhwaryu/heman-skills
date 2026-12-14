---
name: debugging-and-error-recovery
description: Disciplined diagnosis for hard bugs and regressions — tight failing feedback loop, minimise, hypothesise, instrument, then fix with a regression test. Use when a bug reproduces but the cause is unclear, when Debug mode would help, or when asked to root-cause before patching.
---

> **Ami Skills specialist.** Adapted from mattpocock/skills `diagnosing-bugs` and obra/superpowers `systematic-debugging` (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# Debugging and Error Recovery

## When to use

- Failure is real but the cause is not obvious
- A “fix” was tried and the symptom remains or moved
- Performance regression without a clear hotspot

**Not for:** typo-class one-liners with an obvious failing test; replacing heman-dev hotfix flow.

For a read-only investigation, use only permitted non-writing probes. Return findings, evidence gaps and the proposed regression test to the lead. Instrumentation edits and Phase 5 require approved implementation scope.

## Phase 1 — Build a feedback loop

This is the skill. Everything else consumes a **tight** pass/fail signal that goes red on **this** bug.

1. Capture the exact user-visible symptom (message, wrong output, timing).
2. Produce a loop you can re-run in seconds when possible (narrow test, scripted repro, deterministic seed).
3. Tighten: faster, sharper assert, more deterministic. A 30s flaky loop is barely useful.

Do not proceed without a red loop that matches the reported bug.

## Phase 2 — Reproduce and minimise

- Confirm the loop fails the **user’s** failure mode, not a neighbour.
- Shrink inputs, callers, config, and steps one at a time; keep only load-bearing pieces.
- Done when removing any remaining piece turns the loop green.

## Phase 3 — Hypothesise

Generate **3–5 ranked, falsifiable** hypotheses before testing any.

Format: “If X is the cause, then probe Y will make the bug disappear / worsen.”

Show the ranked list to the user when they may have domain knowledge. Do not block forever if they are AFK.

## Phase 4 — Instrument

- One variable per probe; each probe maps to a hypothesis prediction.
- Prefer the sharpest tool that distinguishes hypotheses (breakpoint, targeted log at a boundary, metric for perf).
- Discard or re-rank hypotheses as evidence arrives. Do not shotgun-fix.

## Phase 5 — Fix + regression test

1. Write a **regression test** at a seam that exercises the real bug pattern and verify it fails for the expected reason before the fix.
2. Apply the smallest fix that turns the loop green.
3. Re-run the tight loop and the broader suite for the touched area.
4. If no correct seam exists, that is a finding: note it; architecture may be blocking a durable lock.

## Stop rules

- Use the shared attempt history across handoffs and resumes. Stop at three failed fixes without a sharper hypothesis or sooner at an applicable limit. Return evidence to the lead. Changing phases never resets review or PR limits.
- Never delete or weaken tests to get green.
