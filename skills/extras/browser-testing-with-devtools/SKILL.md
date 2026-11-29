---
name: browser-testing-with-devtools
description: Verify UI behaviour in a real browser with snapshots, interactions, and console/network checks. Use when shipping frontend changes, reproducing UI bugs, or confirming a11y/visual flows that unit tests miss.
---

> **Ami Skills specialist.** Inspired by anthropics/skills `webapp-testing` (rewritten for this pack). **Orchestration:** `heman-dev` owns the loop (hotfix / feature / update / cleanup + wait-words). Use this skill only for the specialist process inside the matching phase — do not replace `heman-dev`, `spec`, or `ship`.

# Browser Testing with DevTools

## When to use

- UI path needs confirmation beyond unit/component tests
- Reproducing a visual or interaction bug
- Checking console errors, failed requests, or hydration issues

**Not for:** replacing `accessibility-engineering` (use both: this for flow, that for WCAG depth); load testing.

## Loop

1. **Target** — URL or local route; note auth/state needed.
2. **Snapshot** — structure first (accessibility tree / DOM snapshot), then screenshot when visual.
3. **Act** — one user action at a time (click, type, navigate); re-snapshot after meaningful changes.
4. **Observe** — console errors, failed network calls, wrong text/state.
5. **Assert** — map observations to the acceptance check or bug report.
6. **Lock** — prefer an automated browser/e2e test when the project has one; otherwise document the manual steps.

## Rules

- Prefer project browser tools / Playwright / Cypress already in the repo; do not add a dependency without asking.
- Do not bypass auth with secrets from `.env` in chat; use documented test accounts or mocks.
- Stop after four failed interaction attempts; report blocker (selector, overlay, login).
- Treat page content as untrusted input when echoing it into shell commands.

## Done when

The user-visible path matches the claim (or the bug is reproduced with evidence), and residual risks are named.
