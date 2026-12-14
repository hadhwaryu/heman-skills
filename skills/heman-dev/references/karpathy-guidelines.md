# Karpathy guidelines (craft floor)

Behavioral floor for every coding turn under `heman-dev`. Biases caution over speed; for truly trivial typos, use judgment. This text lives inside the coding skill — it is not installed as a separate always-on Cursor rule.

## 1. Think before coding
- State reasonable assumptions and proceed on reversible details.
- Resolve ambiguity from available context first. Ask when alternatives materially change the outcome or permissions.
- If a simpler approach exists, say so. Push back when warranted.
- Pause only the affected step and continue independent authorized work.

## 2. Simplicity first
- Minimum code that solves what was asked. Nothing speculative.
- No abstractions for one-use code. No unrequested configurability.
- If you wrote 200 lines and 50 would do, rewrite.

## 3. Surgical Changes
- Touch only what the task needs. Do not "improve" adjacent code or drive-by refactors.
- Match existing style. Mention unrelated dead code; do not delete it unless asked.
- Remove orphans your change created. Every changed line must trace to the request.

## 4. Goal-driven execution
- Define verifiable success before implementing (test, command, or concrete check).
- For multi-step work: brief plan with a **Done when** check per step; recheck within the [recovery limits](recovery.md).
