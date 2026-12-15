---
name: clickhouse-query
description: ClickHouse analytical SQL. Trace wrong totals, versions, joins and windows. Choose built-ins or UDFs, verify distributed results and resume cursors or exports.
---

# Which fact contributes this amount?

Use the [decision and evidence](references/decision.md). Derive the expected contributions for a few distinguishing keys independently of the current output. Name the grain before and after each filter, join, expansion, aggregation and window. Locate the first stage where a key is lost, multiplied, moved to a different day or assigned the wrong image.

- Can a replay, correction or deletion change the answer? [Versions and time](references/versions.md)
- Could matches, arrays, tied timestamps, empty groups or partial aggregates change it? [Multiplicity and aggregation](references/grain.md)
- Does parsing, rounding or a reusable function own the rule? [Expressions and UDFs](references/expressions.md)
- Does a match live on a different shard? [Distributed JOIN and IN](references/distributed.md)
- Must multiple SELECTs, a page token or a resumed file agree? [Snapshots and exports](references/exports.md)
- Is the same query showing an older answer? [Freshness and caches](../clickhouse-performance/references/cache.md)
- Did the report start drifting after precomputation? [View maintenance](../clickhouse-views/SKILL.md)
- Is the answer agreed and the problem latency? [Performance](../clickhouse-performance/SKILL.md)

Name each stage for what one row means, such as paid_order or active_customer_day. Put the policy where the grain changes. A maintainer tracing a wrong total should be able to locate the first stage where a retry becomes another contribution. Compare rows with duplicates intact, then types, scale, nullability and promised order. Explain the smallest correction and the period it affects.
