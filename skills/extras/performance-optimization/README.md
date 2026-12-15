# Performance Optimization

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Why might loading 50 projects take 51 queries? Measure where the time goes, change one thing and compare the same workload.

## Which change earned its place?

> The project list slows down with 50 projects. Measure query count and response time. Keep the response shape unchanged.

Supply a repeatable fixture, the run environment and a latency target. Capture the baseline before changing one variable at a time.

**Illustrative measurements from a fictional service**

| Attempt | Queries | Median response | Decision |
|---|---:|---:|---|
| Baseline | 51 | 240 ms | Inspect per-project lookups |
| Smaller payload | 51 | 238 ms | Revert within measurement noise |
| Batch owner lookup | 2 | 83 ms | Verify response equivalence |

Repeat with the same data and cache conditions. Include discarded attempts in the record. If the improvement holds, add a check that query count stays bounded as the list grows.

[Investigate an unexplained regression](../debugging-and-error-recovery/README.md)

## When to use this skill

**Use when**<br>
A screen, query or service misses a measurable target.

**Not for**<br>
Speculative rewrites without a baseline.

**Invoke**<br>
Name the operation, workload and metric you want to improve.

[Skill instructions](SKILL.md)
