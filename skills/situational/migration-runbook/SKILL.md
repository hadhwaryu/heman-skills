---
name: migration-runbook
description: Plan a platform or data migration (for example self-managed Kafka to a managed service, cluster-to-cluster moves, database or cloud migrations) as a phased runbook with assessment, cutover steps, validation gates, and a tested rollback path. Use when the user asks for a migration plan, cutover plan, or migration runbook.
---

# Migration Runbook

A migration plan is only as good as its rollback path and its validation gates. Build those first, then the happy path.

## 1. Assess the current state
Collect, or ask for as one numbered list with assumed defaults:
- **Inventory** – systems, versions, topics/tables/services, data volume, throughput (peak), retention.
- **Dependencies** – producers, consumers, connectors, jobs, downstream apps, credentials, DNS, network paths.
- **Constraints** – allowed downtime (zero / minutes / window), RPO/RTO, ordering and exactly-once needs, compliance, freeze dates.
- **Target** – destination platform, version, region, networking, security model.

Flag blockers and unknowns early; they become Phase 0 tasks.

## 2. Choose the strategy
Pick one and state why, with its trade-off:
| Strategy | Use when | Trade-off |
|---|---|---|
| **Big-bang cutover** | Downtime window is acceptable, small footprint | Simple, but all-or-nothing |
| **Phased by workload** | Many independent apps/topics | Lower risk, longer dual-running |
| **Dual-write / replicate then switch** | Zero downtime required | Needs replication + offset/state translation |
| **Strangler / parallel run** | Logic changes during migration | Highest confidence, highest cost |

## 3. Write the phases
Each phase has: goal, steps (numbered, with commands or config where known), owner (role), duration estimate, **exit gate** (measurable check to proceed), and **rollback** for that phase.

- **Phase 0 – Prepare**: target provisioned, security and networking in place, monitoring and dashboards for both sides, runbook dry-run in a lower environment.
- **Phase 1 – Replicate / sync**: start data replication; verify lag, record counts, checksums.
- **Phase 2 – Migrate consumers / readers first** (where the pattern allows), with offset or position translation.
- **Phase 3 – Migrate producers / writers**; freeze or drain the source.
- **Phase 4 – Validate**: functional checks, data parity, latency/throughput vs baseline, error rates, business KPIs.
- **Phase 5 – Decommission**: after a stability period; keep source read-only until then.

## 4. Kafka-specific checks (when applicable)
- Replication tool and its offset translation (consumer groups must resume at the right position).
- Topic configs match: partitions, replication factor, `min.insync.replicas`, retention, compaction, max message size.
- Schemas migrated with the same IDs or compatible subjects; serializers pointed at the new registry.
- ACLs/RBAC, quotas, and client credentials recreated; clients' bootstrap servers switched via config, not code.
- Ordering: no partition sees writes from both clusters at once.
- Connectors and stream processing jobs: state and offsets carried over (Flink savepoints, connector offsets).
- Client versions and settings compatible with the target (TLS, SASL mechanism, `acks`, idempotence).

## 5. Output
1. **Summary** – scope, strategy, timeline, downtime expected.
2. **Assessment** – inventory, dependencies, risks.
3. **Phased runbook** – table per phase: step, command/action, owner, check, rollback.
4. **Cutover-day checklist** – go/no-go criteria, communication plan, who decides rollback and by when.
5. **Risk register** – risk, likelihood, impact, mitigation.
6. **Assumptions and open questions.**

## Rules
- Every phase has a rollback, and the plan says until when rollback is possible.
- Exit gates are numbers (lag < X, parity 100%, error rate < baseline), not "looks good".
- Never decommission the source in the same window as the cutover.
- For a PDF, write the Markdown and use the `tech-doc` skill.
