---
name: clickhouse-performance
description: ClickHouse performance. Explain a slow dashboard or plan, trace stale cache hits and manage resource contention between tenants, inserts and replay.
---

# Where did the time go?

Use the [decision and evidence](../clickhouse-query/references/decision.md). Follow the user's waiting interval to a specific query and its parameters. A plan question can end with the decisive operator, expected work and one observation needed to confirm it.

- Is the bottleneck uncertain or distributed? [Attribute the cost](references/diagnosis.md)
- Could a cached value outlive a correction? [Freshness and caches](references/cache.md)
- Are tenants competing with catch-up, merges or exports? [Admission and recovery](references/capacity.md)
- Does a candidate claim a gain? [Matched comparison](references/compare.md)

Separate observed cost from a suspected cause. Check that the [answer](../clickhouse-query/SKILL.md) survives the change. Recommend an intervention only where the evidence supports it. A fast server call may leave the entire user-facing problem elsewhere.
