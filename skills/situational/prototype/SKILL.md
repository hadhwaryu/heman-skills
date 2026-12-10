---
name: prototype
description: Build a throwaway prototype to answer a design question — single-file HTML for logic/state, or a few radically different UI variations. Use when you need to feel an approach before committing to a spec.
---

# Prototype

Inspired by mattpocock/skills `prototype` (rewritten for this pack). Situational / spike job — not a substitute for heman-dev feature lanes.

## When to use

- A design question needs a tangible spike
- Comparing 2–3 UI directions before spec
- State/logic uncertainty that talk cannot settle

**Not for:** production features (return to heman-dev New); polishing a chosen direction into the real app without a plan.

## Modes

### A — Logic / state spike

- One shareable HTML (or tiny script) file when possible
- Fake data inline; no real secrets or production APIs
- Label clearly: `THROWAWAY PROTOTYPE`

### B — UI variations

- 2–3 **radically different** directions (not tiny tweaks)
- Toggle or separate routes/files; equal fidelity
- No production design-system obligation unless the question is “fit our system”

## Rules

1. State the **question** the prototype must answer before coding.
2. Time-box; stop when the question is answered.
3. Do not silently promote spike code into the product tree — user must opt in, then heman-dev owns the real build.
4. No new dependencies without asking.

## Output

- The spike artifact(s)
- One paragraph: what you learned, what to keep, what to discard
- Recommended next step (spec / drop / another spike)
