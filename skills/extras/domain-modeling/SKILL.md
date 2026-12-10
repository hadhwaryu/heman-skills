---
name: domain-modeling
description: Sharpen a project's ubiquitous language — glossary terms, edge-case scenarios, and ADRs — so agents and humans share concise names. Use when jargon is fuzzy, agents are verbose, or before a large feature in a complex domain.
---

> **Ami Skills specialist.** Adapted from mattpocock/skills `domain-modeling` / grill-with-docs glossary practice (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# Domain Modeling

## When to use

- Same concept has multiple names in code and chat
- Agents spend tokens restating domain ideas
- New feature touches a fuzzy subdomain

**Not for:** inventing product strategy (`idea-refine`); API shape alone (`api-and-interface-design`).

## Practice

1. **Locate** existing `GLOSSARY.md` / `CONTEXT.md` / ADRs if present; else propose creating `GLOSSARY.md` at the repo root (ask before writing).
2. **Challenge terms** — for each contested word: definition, example, non-example, owning module.
3. **Stress-test** with 2–3 edge-case scenarios; rename or split terms that collapse under pressure.
4. **Update docs inline** — glossary first; ADR only when a decision is hard to reverse.
5. **Align code names** on a later coding lane — this skill documents language; it does not mass-rename without a plan.

## Glossary entry shape

```markdown
### <Term>
- **Means:** …
- **Does not mean:** …
- **Said in code as:** …
- **Owner:** module or team
```

## Done when

The user can use one term where they previously needed a paragraph, and the glossary matches how they want the domain spoken.
