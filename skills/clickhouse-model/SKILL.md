---
name: clickhouse-model
description: ClickHouse storage design. Choose fact grain, MergeTree engine, types, constraints, sort and partition keys, skipping indexes or projections.
---

# What must survive compaction?

Use the [decision and evidence](../clickhouse-query/references/decision.md). Start from representative reports and the oldest correction a maintainer must be able to replay. Identify the owner of truth. Trace one fact immediately after insert and after merges, including the effect of an old delivery.

- Could compaction discard needed state, identity or precision? [Representation](references/facts.md)
- Who can reject a bad value, duplicate or orphan? [Enforcement and data quality](references/constraints.md)
- Which read and write paths pay for a layout? [Physical order](references/layout.md)
- Does a dimension change or a new result need storing? [Derived data](../clickhouse-views/SKILL.md)

Show the smallest sufficient DDL or explain why the current table works. Pair it with the query that makes the intended consistency observable. Include how to recover the promised history. For populated tables separate the design from the [transition](../clickhouse-change/SKILL.md).
