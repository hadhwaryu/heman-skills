---
name: test-driven-development
description: Red-green vertical-slice TDD at pre-agreed test seams. Use when building a behaviour with clear inputs and outputs, fixing a bug test-first, or when the user says red-green, TDD, or tests first.
---

> **Ami Skills specialist.** Adapted from mattpocock/skills `tdd` and obra/superpowers `test-driven-development` (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# Test-Driven Development

## When to use

- A behaviour has defined inputs and observable outputs
- Bug fix that should lock a regression
- User asks for red-green or tests-first

**Not for:** pure config/wiring with no independent oracle; replacing heman-dev planning. Prefer `debugging-and-error-recovery` when the failure mode is not yet pinned.

## Pre-agreed seam

A **seam** is the public boundary you observe without reaching inside.

1. Name the seams you intend to test (module API, HTTP contract, pure function).
2. Reuse the approved seam from the plan, spec or assignment. Resolve any remaining material uncertainty with the lead before writing the first test.
3. No test at an unconfirmed seam.

## Red → green (vertical slice)

One behaviour at a time:

1. **Red** — write one failing test for the next behaviour. Run it; confirm it fails for the right reason.
2. **Green** — write the minimum code to pass that test. Do not implement the test after next.
3. Repeat for the next slice. First cycle is a **tracer bullet** end-to-end when possible.

Prefer vertical slices over writing all tests then all code.

## Good tests

- Assert behaviour a user or caller cares about, not implementation trivia
- One reason to fail per test when practical
- Mocks only at true external boundaries; prefer fakes with real shapes
- Fast and deterministic

## Anti-patterns (reject)

- Tautological tests that restate the implementation
- Testing private internals through brittle reflection
- Bulk-writing dozens of tests before any green
- Deleting or skipping tests to get green

## Relationship to Craft

heman-dev Craft already requires tests-first on coding lanes. This skill deepens **how** to pick seams and slice; it does not own branching or wait-words.
