---
name: handoff
description: Compact the current job into a handoff document so another agent or session can continue without re-deriving context. Use when switching chats, pausing mid-feature, or asking a fresh agent to pick up work.
---

# Handoff

Inspired by mattpocock/skills `handoff` (rewritten for this pack). Situational job — not a heman-dev coding-lane replacement.

## When to use

- Context is long and another agent must continue
- Pausing mid-spec, mid-plan, or mid-build
- User says “handoff”, “continue in a new chat”, or “brief the next agent”

## Produce one document

Write (or update) a markdown handoff the user can paste or save (e.g. `.cursor/handoff-<slug>.md` only if they ask to save):

```markdown
# Handoff — <short title>

## Goal
One or two sentences: what “done” means.

## Status
- Lane / branch (if any): …
- Spec / plan paths: …
- What is finished: …
- What is in progress: …
- What is not started: …

## Decisions locked
- …

## Open questions
- …

## Files that matter
- path — why

## Next actions (ordered)
1. …
2. …

## Commands / checks
- Test command: …
- Last failure output (trimmed): …

## Do not
- …
```

## Rules

- Prefer facts over narrative. Link paths; do not paste secrets or `.env` values.
- If a plan exists, cite task checkboxes still open.
- End by stating the single next action for the receiving agent.
- Do not invent wait-words or open a new coding lane; the receiver follows heman-dev if coding resumes.
