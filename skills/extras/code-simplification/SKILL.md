---
name: code-simplification
description: Shrink a diff or module by removing duplication, dead paths, and needless abstraction while preserving behaviour. Use when a change sprawled, a review asks to simplify, or before ship when the same idea is expressed three ways.
---

> **Ami Skills specialist.** Inspired by Matt Pocock code-review smell axis and classic Fowler refactorings (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# Code Simplification

## When to use

- Diff is correct but noisy (extra branches, wrappers, speculative hooks)
- Same logic appears in multiple shapes
- Review or Craft doubt flagged complexity without a clear need

**Not for:** behaviour changes disguised as cleanup (use a feature/fix lane); large redesigns (`api-and-interface-design` / architecture-review).

## Guardrails

1. Pin behaviour first: existing tests must stay green; add characterization tests if coverage is thin.
2. One simplification theme per pass (e.g. delete dead code, then collapse duplicates).
3. Prefer deleting code over adding a framework to “manage” it.
4. Do not rename widely or reshuffle files unless required for the simplification.

## Pass checklist

- [ ] Dead code, unused params, unreachable branches gone
- [ ] Duplicated conditionals collapsed or extracted once at the right seam
- [ ] Speculative configurability / “just in case” parameters removed
- [ ] Nested conditionals flattened where readable
- [ ] Comments that narrate the obvious removed; intent comments kept
- [ ] Public API surface not accidentally widened

## Done when

Behaviour unchanged (tests green), diff is shorter or clearer, and you can state in one sentence what got simpler.
