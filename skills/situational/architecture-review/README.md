# Architecture Review

[All skills](../../../README.md#catalog) / [Situational](../README.md)

Find the failure that would keep a design out of production. Each finding connects a requirement to evidence, a remedy and the cost of that remedy.

**Use when**<br>
You have a design, diagram or codebase and want to assess production readiness.

**Not for**<br>
Line-level findings on a proposed change. Use [Code Review](../code-review/README.md).

**Invoke**<br>
Ask for an architecture review. Include peak demand, recovery targets and any hard constraints. Missing targets appear as assumptions.

## Can the queue survive a long outage?

> Review our order pipeline. The queue keeps events for six hours, but the warehouse can be offline for eight. Every order must be recoverable. We have no other replay source.

**Illustrative scorecard excerpt**

| Pillar | Rating | Reason |
|---|---|---|
| Data | Red | The earliest two hours of orders can expire before recovery starts. |
| Reliability | Amber | The design gives no measured time to drain a backlog. |

**First change** · Size retention for the outage plus recovery time and a safety margin. Budget for extra storage. Measure recovery under peak traffic before picking the final window.

The full report includes a Mermaid system map, prioritized risks, open questions and decisions worth recording. An updated diagram shows structural recommendations.

[Review checklist](references/checklist.md) · [Skill instructions](SKILL.md)
