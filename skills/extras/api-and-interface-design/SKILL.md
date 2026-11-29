---
name: api-and-interface-design
description: Design deep modules — lots of behaviour behind a small, stable interface at a clean testable seam. Use when shaping a new API, splitting a ball of mud, or choosing what is public vs internal before coding.
---

> **Ami Skills specialist.** Adapted from mattpocock/skills `codebase-design` (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# API and Interface Design

## When to use

- New module, service boundary, or public function set
- Existing module is shallow (callers must know internals)
- Choosing seams before `test-driven-development`

**Not for:** CSS/layout taste (`heman-design` / frontend-ui); process orchestration.

## Deep modules

Aim for **deep** interfaces: much behaviour, few concepts for the caller.

1. **Name the job** in one sentence (what callers get done).
2. **List caller needs** vs implementation details — only the former become public.
3. **Pick one seam** callers cross (function, type, HTTP resource). Everything else stays internal.
4. **Error model** at the seam: typed/meaningful failures, no leak of internal exceptions by default.
5. **Test through the seam** — if you cannot, the interface is wrong or too shallow.

## Anti-patterns

- Pass-through wrappers that add no policy
- God objects that know every subsystem
- Leaking storage schemas or framework types as the public contract
- Optional flags that encode a second API in boolean soup

## Output

Before coding, produce a short design note:

- Public surface (signatures or routes)
- Invariants the module maintains
- Explicit non-goals
- Test seams agreed for TDD

Hand design approval back to heman-dev (spec/plan); this skill does not open branches or PRs.
