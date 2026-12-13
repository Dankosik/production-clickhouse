# What can commit or become visible separately?

Use the forbidden observation to choose the boundary. A reader seeing half a batch, a customer reading an old total and two writers granting the last ticket need different protections.

| Question | Decision |
|---|---|
| Atomicity | On MergeTree, establish whether this is one block, one partition and one table. Check input format, client chunking and server limits. A multi-partition insert can commit per partition. Distributed writes have separate shard outcomes. Verify every dependent view and external checkpoint. |
| Consistency | Identify the invariant and its [enforcing owner](../../clickhouse-model/references/constraints.md). A valid row can repeat a business effect. ACID consistency cannot certify replica freshness. |
| Isolation | Name the versions each reader can observe. A local reader of that atomic block sees before or after. Check actual snapshot scope, route, cache and mutation progress for larger reads. |
| Durability | Name the failure to survive. Separate buffer acceptance, filesystem write, sync to durable media, quorum across failure domains and a usable backup. Check wait_for_async_insert, engine and [topology](topology.md). |

## Vary one operation

A conflict check succeeds. A correction commits. The total changes from 140 to 110 on reread, or a new matching row appears on the next page. Both queries may be individually correct. Mixing their outputs can create a report no single cut produced. With shared storage snapshots enabled on supported MergeTree builds since 25.6, repeated references to the same table in one query can share a snapshot. Check enable_shared_storage_snapshot_in_query. Across calls or independently updated sources establish an explicit [common cut](../../clickhouse-query/references/exports.md).

For a transactional source, distinguish dirty reads, changed values on reread and new predicate matches. For example, PostgreSQL maps Read Uncommitted to Read Committed, which takes a new snapshot per statement. Repeatable Read fixes a snapshot and prevents phantoms there. Two transactions can still update different rows and violate a shared limit. Serializable can abort one and require a whole-operation retry. A stale replacement can also lose an update. Put exclusive admission at an authority that arbitrates competing decisions. Do not transfer a source isolation label through CDC.

## Does BEGIN solve this case?

Verify feature status, provider, server configuration, database and table engines, Keeper, session affinity and participating statements. The 26.3 lab rejects BEGIN TRANSACTION. Its experimental multi-statement path requires explicit enablement, coordination, an Atomic database and supported non-replicated MergeTree tables. Check mixed transactional and ordinary access on that exact build. A database named Atomic, a client batch and a connection pool each leave other questions open.

Where supported, keep the same session through commit or rollback, handle aborted work before release and resolve an ambiguous commit by durable identity. Otherwise an earlier successful statement can survive a later error. Reconcile what was accepted before [retrying](delivery.md). For a multi-step report, a sealed generation with one controlled publication point may be enough.
