---
name: incident-rca
description: Turn raw incident material (notes, logs, Slack threads, alerts, timelines) into a blameless root cause analysis with timeline, impact, root cause, contributing factors, and owned action items. Use when the user asks for an RCA, postmortem, incident report, or "what was the root cause".
---

# Incident RCA

Produce a blameless RCA that a VP can skim in one minute and an engineer can act on. Use `templates/rca.md` as the output structure.

## Process

### 1. Collect the inputs
Read everything the user provided. Note what is missing (start time, detection source, customer impact, fix details). Don't stop to ask yet: draft first, and list gaps as **Open questions** at the end.

### 2. Build the timeline
- One row per event: timestamp, event, source (alert, log, person's role, ticket).
- Normalize to one timezone and state it (ask if it can't be inferred; default UTC).
- Mark the four key moments: **Trigger**, **Detected**, **Mitigated**, **Resolved**.
- Compute time to detect (TTD), time to mitigate (TTM), time to resolve (TTR).

### 3. Quantify impact
Who and what was affected, for how long, and how much: failed requests, error rate, data delayed or lost, consumer lag, SLA/SLO breach, revenue or customers affected. Use numbers from the inputs; mark estimates as estimates. Never invent figures.

### 4. Separate trigger, root cause, and contributing factors
- **Trigger** – the event that started it (a deploy, a traffic spike, a cert expiry).
- **Root cause** – the systemic reason the trigger caused an incident. Find it with 5 whys; stop when the answer is a process, design, or safeguard gap you can fix. "Human error" is never a root cause: ask why the system allowed the error.
- **Contributing factors** – things that made it worse or slower to fix (missing alert, unclear runbook, no rollback path).

### 5. Review detection and response
What worked, what didn't. Was the alert actionable? Did the right people get paged? Was the runbook used? Was communication timely?

### 6. Write action items
Each item: action, type (**Prevent** / **Detect** / **Mitigate**), owner (role or name), due date, and tracking link if given. Make them specific and verifiable ("Add alert on consumer lag > 10k for 5 min", not "improve monitoring"). Every root cause and major contributing factor needs at least one item.

### 7. Add the summaries
- **Executive summary** (3–4 sentences): what happened, impact, root cause, the key fix.
- **Customer-facing summary** (optional, if asked): plain language, no internal names, hostnames, or blame.

## Streaming-specific causes to check (Kafka/Flink incidents)

Under-replicated partitions or `min.insync.replicas` violations, broker disk full, consumer group rebalance storms, consumer lag growth from slow processing, poison messages blocking a partition, schema incompatibility breaking deserialization, hot partitions from key skew, Flink checkpoint failures or timeouts, unbounded state growth, backpressure, watermark stalls from idle partitions, expired certificates or credentials, quota throttling.

## Rules

- Blameless language: describe roles and systems, not people's mistakes.
- Facts over narrative. If the inputs disagree, show both and flag it.
- Unknowns go in **Open questions**, not into the timeline as guesses.
- If the user wants a PDF, write the Markdown, then use the `tech-doc` skill to export it.
