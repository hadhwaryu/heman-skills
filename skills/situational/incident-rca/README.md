# Incident RCA

[![Situational](../../../docs/images/nav/situational.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Reconstruct an incident from alerts, logs and recovery notes. A blameless root cause analysis (RCA) distinguishes the trigger, the underlying problem and what remains unknown.

## Reconstruct the first six minutes

> Draft an RCA from these UTC notes. The deployment log shows a release at 09:00. An alert fired at 09:02. At 09:06 the on-call engineer rolled back and errors fell. We don’t know when the backlog cleared.

**Illustrative timeline**

| UTC | Event | Source |
|---|---|---|
| 09:00 | Possible trigger · release | Deployment log |
| 09:02 | Detection · alert fired | Alert |
| 09:06 | Mitigation · errors fell after rollback | On-call notes |

**Still open** · Which change caused the errors? When did processing return to normal? How many customers saw delays?

The drop in errors at 09:06 supports mitigation. Confirming recovery also requires evidence that the backlog cleared. Actions cover prevention, detection or mitigation and include owners and due dates where known.

## When to use this skill

**Use when**<br>
You need a postmortem with a sourced timeline, customer impact and follow-up work.

**Not for**<br>
Live incident command. For a short leadership brief, see [Executive Summary](../exec-summary/README.md).

**Invoke**<br>
Ask for an RCA. Supply timestamps with time zones, sources, impact measurements and recovery steps. Flag conflicting reports.

[Report template](templates/rca.md) · [Skill instructions](SKILL.md)
