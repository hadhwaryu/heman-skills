# heman-dev

Portable engineering orchestrator for Codex, Claude Code and Cursor.

| | |
|---|---|
| **Use when** | Discussing, building, reviewing, auditing or delivering repository changes. |
| **Not for** | Prose polish or unrelated specialist jobs. |
| **Invoke** | Use ordinary language or name a lane, such as `hotfix`, `feature`, `update` or `cleanup`. |

Read [the skill](SKILL.md) and the [workspace guide](references/workspace.md).

## Start a session

| Say | What happens |
| --- | --- |
| “The save button stopped working. Fix it.” | Start a hotfix. Reproduce the failure, write a failing test, and verify the smallest fix. |
| “Add offline search.” | Start a feature. Write the spec for approval, then prepare the implementation plan. |
| “Where are we?” | Report the current phase and blockers. |
| “Ship it.” | Run the delivery checks and open a pull request. |

Use [workspace and recovery](references/workspace.md) for session commands,
[behavior checks](evals/README.md) to verify how the agent follows the workflow,
and the [migration guide](../../docs/migration-v3.md) for existing v2 sessions.

## Autonomous delivery

Say “Implement this bounded feature autonomously, including eligible merge” to authorize the delivery lifecycle once. See [delivery policy](references/autonomous-delivery.md). Sensitive changes, missing independent review or missing trusted enforcement stop automatic merge. Interactive remains the default.
