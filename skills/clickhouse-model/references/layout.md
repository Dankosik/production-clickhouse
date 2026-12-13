# Price a second path

List dominant predicates, grouping keys, time spans and frequencies alongside the largest tenant and the rare expensive global query. Include ingest rate, batch spread, late tail, retention and rebuild budget. Start with the existing layout. Compare granules and bytes skipped, write work, compression and maintenance.

ORDER BY determines physical order within parts. A shorter PRIMARY KEY prefix can reduce sparse index memory. Neither enforces uniqueness. Equality on tenant then a time range may prune well for one tenant and read many ranges for a global hour. Measure both. For replacing engines preserve the identity across every path.

Partition by an operational unit you can expire or replace. Count distinct partitions touched per block per table and shard, then measure active parts and creation versus merge rates. Many tenants per flush can swamp merges under tenant partitioning. Align expiration with recoverability. Estimate catch-up time from excess processing rate over live arrival. No finite catch-up follows when that margin is nonpositive.

For a poorly served path test the smallest relevant option.

- A skipping index earns its cost when blocks can be ruled out locally. Measure drops for realistic parameters and include materialization on old parts.
- A projection can preserve a second order or aggregate. Check planner selection, mutation and FINAL compatibility and historical coverage on this version. Weigh full duplication against base reads with _part_offset where available.
- A separate target earns its own lifecycle only if the [maintenance rule](../../clickhouse-views/SKILL.md) and recovery cost work.

In a 64-granule fixture the same eight keys required one granule under their own order. A minmax index with GRANULARITY 1 also selected one when nearby values clustered, but all 64 after shuffling. A full projection ordered by the key selected one in both layouts and almost doubled the active part size. Check whether minmax ranges overlap, whether a set index exceeds its local distinct limit, or whether Bloom false positives erase the expected benefit. Match the predicate and indexed expression.

ADD can leave old parts unchanged. Verify coverage and completed materialization separately. Compare EXPLAIN indexes and projections with SelectedMarks, read_rows and actual projections in system.query_log. A named index in a plan can still skip nothing. Check whether parent bytes already include projections. Measure with the [same workload](../../clickhouse-performance/references/compare.md). Keep a satisfactory layout if another merely moves cost to a more important path.
