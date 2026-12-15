# Migration Runbook

[![Situational](../../../docs/images/nav/situational.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Plan each stage of a migration with a named decision maker, a measurable check and a way back. The runbook leaves execution to your team.

## When can we redirect readers?

> Plan a move for our read-only reporting service. The old database stays authoritative. We require matching daily totals and replication lag below 30 seconds before redirecting readers.

**Illustrative cutover excerpt**

| Step | Proceed when | If the check fails |
|---|---|---|
| Compare snapshots | All daily totals match at the same cutoff | Keep reads on the source and reconcile differences. |
| Redirect pilot readers | Lag is below 30 seconds and totals match | Return pilot readers to the source. |

These thresholds belong to the example. A real plan identifies the owner and timing of each check, rehearses rollback in a lower environment and schedules source retirement for a separate window.

## When to use this skill

**Use when**<br>
You are planning a database, platform or streaming migration and need a cutover checklist.

**Not for**<br>
Executing a live migration or investigating a past incident. See [Incident RCA](../incident-rca/README.md) for the latter.

**Invoke**<br>
Describe the source and destination, dependencies, acceptable downtime, data volume, recovery goals and freeze dates. Include any tested recovery procedure.

[Runbook template](../tech-doc/templates/runbook.md) · [Skill instructions](SKILL.md)
