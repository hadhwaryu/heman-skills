# Incident RCA

[All skills](../../../README.md#catalog) / [Situational](../README.md)

Build a blameless root cause analysis from alerts, logs, chat excerpts and recovery notes. The report separates the event that started the incident from the condition that made it possible.

**Use when**<br>
You need a postmortem with a sourced timeline, customer impact and follow-up work.

**Not for**<br>
Live incident command. For a short leadership brief, see [Executive Summary](../exec-summary/README.md).

**Invoke**<br>
Ask for an RCA. Supply timestamps with time zones, sources, impact measurements and recovery steps. Flag conflicting reports.

## Reconstruct the first six minutes

> Draft an RCA from these UTC notes. The deployment log shows a release at 09:00. An alert fired at 09:02. At 09:06 the on-call engineer rolled back and errors fell. We don’t know when the backlog cleared.

**Illustrative timeline**

| UTC | Event | Source |
|---|---|---|
| 09:00 | Possible trigger · release | Deployment log |
| 09:02 | Detection · alert fired | Alert |
| 09:06 | Mitigation · errors fell after rollback | On-call notes |

**Still open** · Which change caused the errors? When did processing return to normal? How many customers saw delays?

The report keeps the resolution time open until the evidence supports it. Actions cover prevention, detection or mitigation and include owners and due dates where known.

[Report template](templates/rca.md) · [Skill instructions](SKILL.md)
