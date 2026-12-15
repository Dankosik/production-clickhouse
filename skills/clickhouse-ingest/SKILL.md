---
name: clickhouse-ingest
description: ClickHouse ingestion, ACID and isolation. Decide what commits, retry a lost acknowledgement, recover Kafka or CDC consumers and verify distributed visibility.
---

# What did the acknowledgement buy?

Use the [decision and evidence](../clickhouse-query/references/decision.md). Trace one fact through producer, transport, buffer, destination, dependent targets and reader. At each reply name the durable evidence, what can still be missing and who acts after an unknown outcome.

- Could concurrent changes, a failed statement or a transaction alter visibility? [Atomicity and isolation](references/transactions.md) · [Explicit BEGIN](references/begin.md)
- Can a write repeat in a different batch? [Retries and CDC](references/delivery.md)
- Did a consumer stall, lose its partition or quarantine a record? [Consumer progress](references/consumers.md)
- Could machines disagree on visibility or coverage? [Topology](references/topology.md)

Show success, definite rejection and loss of the reply after a possible effect. Give the next safe action and the observation that makes it safe. Carry entity conflicts into [version semantics](../clickhouse-query/references/versions.md) and incomplete history into [recovery](../clickhouse-change/SKILL.md).
