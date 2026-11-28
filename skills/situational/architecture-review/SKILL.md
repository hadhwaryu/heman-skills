---
name: architecture-review
description: Review a system design, architecture doc, diagram, or codebase against reliability, scalability, security, data, operability, and cost criteria, including Kafka and Flink streaming best practices, and produce a scored findings report with risks, trade-offs, and recommendations. Use for architecture or design reviews, production-readiness reviews, "review my design", or streaming pipeline design checks.
---

# Architecture Review

Review the design the way a principal architect would before it goes to production: tie every finding to a requirement or a failure scenario, and give trade-offs, not dogma.

## 1. Establish context

Find or ask for:
- **Goal** – what the system does and for whom.
- **Non-functional requirements** – throughput (peak and average), latency targets, availability/SLA, RPO/RTO, data retention, compliance (PII, PCI, SOC 2, HIPAA), budget.
- **Constraints** – cloud/on-prem, team skills, existing platforms, deadlines.

If NFRs are missing, ask them as one numbered list, each with a stated default assumption ("Q3: Peak throughput? Assuming 10k msgs/s"). Continue with the defaults if the user doesn't answer, and list them under **Assumptions**.

## 2. Map the system

From docs, diagrams, or code, list components, data stores, data flows, external dependencies, and trust boundaries. Produce a Mermaid diagram of the current design (`flowchart LR`). If you inferred parts of it, say which.

## 3. Evaluate by pillar

Work through `references/checklist.md`. Use the streaming section whenever Kafka, Flink, CDC, or event-driven patterns are involved. Only report items that matter for this system's requirements; skip checklist items that don't apply.

For each finding record:
- **Pillar** and **severity**: High (likely to cause outage, data loss, breach, or missed NFR) / Medium / Low
- **Evidence** – where in the doc, diagram, or code
- **Risk** – what fails, when, and the blast radius
- **Recommendation** – the specific change
- **Trade-off** – cost, complexity, or latency it adds

## 4. Report

1. **Summary** – 3–5 sentences: overall readiness and the one thing to fix first.
2. **Scorecard** – each pillar rated Green / Amber / Red with a one-line reason.
3. **Top risks** – the 3–5 highest-severity findings.
4. **Findings** – all findings grouped by pillar, highest severity first.
5. **Recommended target design** – updated Mermaid diagram if changes are structural.
6. **Assumptions** and **Open questions**.
7. **Decisions to record** – suggest ADR titles for significant choices (e.g. "ADR: Use log compaction for customer-profile topic").

## Rules

- No finding without evidence or a concrete failure scenario.
- Separate must-fix-before-production from improvements.
- Prefer the simplest design that meets the NFRs; call out over-engineering as a finding too.
- Keep vendor-neutral unless the user's stack is vendor-specific.
- If the user wants a PDF, write the Markdown, then use the `tech-doc` skill to export it.
