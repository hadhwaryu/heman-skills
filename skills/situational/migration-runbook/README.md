# Migration Runbook

[All skills](../../../README.md#catalog) / [Situational](../README.md)

Plan a move with a measurable decision at every phase. Operators can see when to proceed, who decides and how long rollback remains possible.

**Use when**<br>
You are planning a database, platform or streaming migration and need a cutover checklist.

**Not for**<br>
Executing a live migration or investigating a past incident. See [Incident RCA](../incident-rca/README.md) for the latter.

**Invoke**<br>
Describe the source and destination, dependencies, acceptable downtime, data volume, recovery goals and freeze dates. Include any tested recovery procedure.

## Switch readers before writers

> Plan a move for our read-only reporting service. The old database stays authoritative. We require matching daily totals and replication lag below 30 seconds before redirecting readers.

**Illustrative cutover excerpt**

| Step | Proceed when | If the check fails |
|---|---|---|
| Compare snapshots | All daily totals match at the same cutoff | Keep reads on the source and reconcile differences. |
| Redirect pilot readers | Lag is below 30 seconds and totals match | Return pilot readers to the source. |

These thresholds belong to the example. A real plan identifies the owner and timing of each check, rehearses rollback in a lower environment and schedules source retirement for a separate window.

[Runbook template](../tech-doc/templates/runbook.md) · [Skill instructions](SKILL.md)
