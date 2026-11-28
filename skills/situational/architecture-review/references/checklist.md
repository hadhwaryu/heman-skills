# Architecture Review Checklist

Use as prompts, not a form. Report only what matters for the system's requirements.

## Reliability
- Single points of failure? What happens when each component or zone fails?
- Redundancy matches the SLA (multi-AZ, multi-region where RTO/RPO demand it).
- Timeouts, retries with backoff and jitter, circuit breakers on every remote call.
- Idempotent operations so retries are safe.
- Graceful degradation: what still works when a dependency is down?
- Backups exist **and** restores are tested; RPO/RTO measured, not assumed.

## Scalability and performance
- Capacity plan for peak, not average, with headroom (typically 2x).
- Stateless services scale horizontally; state is partitioned.
- Known bottlenecks: hot keys/partitions, single-writer databases, chatty calls, N+1 queries.
- Load tested at target throughput and latency percentiles (p99, not mean).
- Backpressure handled instead of unbounded queues or memory growth.

## Security
- AuthN and AuthZ on every entry point; least privilege for services and humans.
- Encryption in transit (TLS) and at rest; key management and rotation.
- Secrets in a vault, never in code, images, or logs.
- PII/regulated data identified, minimized, masked, with retention rules.
- Trust boundaries explicit; input validated where it crosses them.
- Audit logging for sensitive actions.

## Data and consistency
- Source of truth for each entity is clear.
- Consistency model stated per flow (strong, eventual) and acceptable to the business.
- Ordering guarantees the logic depends on are actually provided.
- Schema evolution strategy (compatibility rules, versioning).
- Duplicate and late data handled.
- Data lifecycle: retention, archival, deletion (including right-to-erasure).

## Operability and observability
- Metrics for the golden signals: latency, traffic, errors, saturation.
- Alerts are actionable, tied to SLOs, and routed to an owner.
- Structured logs with correlation/trace IDs; distributed tracing across services.
- Runbooks for top failure modes.
- Deployments are automated, reversible (rollback or roll-forward), and progressive (canary/blue-green).
- Infrastructure as code; environments reproducible.

## Cost
- Main cost drivers known (compute, storage, egress, licenses, managed-service units).
- Right-sized; autoscaling where load varies.
- Data retention and replication priced against requirements.
- Cross-region/cross-AZ traffic minimized where not needed for resilience.

## Evolvability
- Clear module and service boundaries; low coupling.
- Contracts (APIs, events) are versioned and documented.
- Significant decisions recorded as ADRs.
- The team can operate it with current skills.

---

## Streaming: Kafka

**Durability**
- `replication.factor=3`, `min.insync.replicas=2`, producers `acks=all`.
- `enable.idempotence=true` on producers; transactions only where exactly-once across topics is required.
- Unclean leader election disabled for critical topics.

**Topic design**
- Partition count sized for target consumer parallelism and throughput, with room to grow (repartitioning later breaks key ordering).
- Partition key gives the needed ordering without hot partitions; check key cardinality and skew.
- Retention vs compaction chosen per topic purpose (event log vs latest-state).
- Message size within limits; large payloads stored externally with a reference (claim-check).
- Naming convention and ownership per topic.

**Schemas**
- Schema registry with an explicit compatibility mode (BACKWARD is a common default).
- Producers and consumers can be deployed independently without breaking.

**Consumers**
- Offsets committed after processing; processing is idempotent or deduplicated.
- Dead letter topic for poison messages, with alerting and a replay path.
- Cooperative rebalancing; `max.poll.interval.ms` fits worst-case processing time.
- Consumer lag monitored and alerted per group.

**Platform**
- Security: TLS, authentication (SASL/mTLS), ACLs or RBAC per service.
- Quotas to protect against noisy neighbors.
- DR: replication to another region/cluster, with tested failover and offset translation plan.
- Broker disk, under-replicated partitions, request latency, and controller health monitored.

**Connectors / CDC**
- Connector failure and restart behavior understood; tasks monitored.
- CDC snapshot vs streaming phases planned; schema changes in the source handled.
- Sink connectors idempotent (upsert) or exactly-once.

## Streaming: Flink

- Checkpointing enabled, interval and timeout sized to state and SLA; durable checkpoint storage (object store).
- State backend fits state size (RocksDB for large state); state TTL or bounded growth for keyed state.
- Event time with watermarks; idle sources/partitions handled so watermarks advance; late-data policy defined.
- `keyBy` skew checked; parallelism and max parallelism set deliberately.
- Operator UIDs set so savepoints survive job upgrades; upgrade procedure uses savepoints.
- Sinks exactly-once (two-phase commit) or idempotent; end-to-end guarantee stated.
- Backpressure, checkpoint duration, and restart counts monitored.
- External calls (lookups, AI model inference) are async, timed out, rate-limited, and cached where possible.

## Streaming: Lakehouse / Iceberg sinks

- Commit interval balances freshness against small-file count.
- Compaction and snapshot expiration scheduled.
- Catalog choice (REST, Glue, Hive) and its availability understood.
- Partitioning matches query patterns; schema evolution supported end to end.
