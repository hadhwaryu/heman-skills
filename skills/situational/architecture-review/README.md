# Architecture Review

[![Situational](../../../docs/images/nav/situational.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Check whether a design can meet its recovery, capacity and cost targets. The scorecard identifies what could fail first and what a fix would cost.

## Can the queue survive a long outage?

> Review our order pipeline. The queue keeps events for six hours, but the warehouse can be offline for eight. Every order must be recoverable. We have no other replay source.

**Illustrative scorecard excerpt**

| Pillar | Rating | Reason |
|---|---|---|
| Data | Red | The earliest two hours of orders can expire before recovery starts. |
| Reliability | Amber | The design gives no measured time to drain a backlog. |

**First change** · Size retention for the outage plus recovery time and a safety margin. Budget for extra storage. Measure recovery under peak traffic before picking the final window.

The full report includes a Mermaid system map, prioritized risks, open questions and decisions worth recording. An updated diagram shows structural recommendations.

## When to use this skill

**Use when**<br>
You have a design, diagram or codebase and want to assess production readiness.

**Not for**<br>
Line-level findings on a proposed change. Use [Code Review](../code-review/README.md).

**Invoke**<br>
Ask for an architecture review. Include peak demand, recovery targets and any hard constraints. Check the listed assumptions before relying on the scorecard.

[Review checklist](references/checklist.md) · [Skill instructions](SKILL.md)
