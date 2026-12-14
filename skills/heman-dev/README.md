# heman-dev

[All skills](../../README.md#catalog) / Heman Dev

Use the same repository workflow in Codex, Claude Code and Cursor.

**Use when**<br>
Discussing, building, reviewing, auditing or delivering repository changes.

**Not for**<br>
Prose polish or unrelated specialist jobs.

**Invoke**<br>
Use ordinary language or name a lane, such as `hotfix`, `feature`, `update` or `cleanup`.

[Install the pack](../../README.md#install) · [Read the skill](SKILL.md)

## Start a session

Describe the outcome in your own words. Heman Dev will infer the lane.
Its rule is **Continue by default** within the approved scope. Existing
approvals carry forward when you resume the same job. Ask for a pause
at any stage if you want to review it first.

| Say | What happens |
| --- | --- |
| “The save button stopped working. Fix it.” | Start a hotfix. Reproduce the failure, write a failing test, and verify the smallest fix. |
| “Add offline search.” | Start a feature. Write the spec and plan, honoring any required approvals. |
| “Where are we?” | Report the current phase and blockers. |
| “Ship it.” | Run the delivery checks and open a pull request. |

## What you’ll see

_**Heman Dev · Build** — Implementing the changes._

_**Heman Dev · Verify** — Running the tests._

The phase label is bold and the entire line is italic. If the client supports
inline color and the text stays legible, the line can appear in soft mint
(`#A7F3D0`). Otherwise it follows your theme. Longer jobs include milestone
counts only when the total is known.

## Review and recovery

Every change needs [independent review](references/independent-review.md)
before publication and merge. Shipping opens a PR. Merging is a separate
decision, and high-risk changes require human review and merge.

Use [workspace and recovery](references/workspace.md) for session commands,
[behavior checks](evals/README.md) to verify how the agent follows the workflow,
and the [migration guide](../../docs/migration-v3.md) for existing v2 sessions.

## Autonomous delivery

Say “Implement this bounded feature autonomously, including eligible merge” to authorize the delivery lifecycle once. See [delivery policy](references/autonomous-delivery.md). Sensitive changes, missing independent review or missing trusted enforcement stop automatic merge. A request to build alone authorizes neither publication nor merge.
