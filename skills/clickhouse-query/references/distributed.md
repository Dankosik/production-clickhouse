# Where can the right match be found?

Trace the execution plan to physical tables. Identify which nodes produce left rows, where the right set is evaluated, and who performs the final reduction. Check distributed_product_mode, shard pruning, replica selection, routing epochs and [coverage](../../clickhouse-ingest/references/topology.md). A local query on one host may never exercise the distributed plan.

Local JOIN or IN can be sufficient if every relevant pair is co-located or each reader holds a complete right side for the same cut. Test an old key after resharding. A sale for three units on shard A and its only price of 20 on B loses 60 in a local inner join. A left join can disguise the failure with a default. In the two-shard lab 87 became 27.

For a small complete dimension consider a bounded GLOBAL JOIN or GLOBAL IN. Establish where it is gathered, project only needed columns and price transfer to all receivers, build memory and limits. Broadcasting a partial set preserves its gaps. For membership duplicate values may be removable. For joins prove the required multiplicity. Broadcasting two prices for the same three units gave 147. ANY cannot settle two conflicting prices.

For a large dimension compare co-location, a maintained replica or pre-resolved effective values. Check reload lag and missing keys. Include old routes and simultaneous key movement. For versions spanning shards, combine sufficient states by global identity before summing. Verify that any setting that skips coordinator merging is justified by disjoint groups.

Stop one required shard. If partial results are unacceptable, reject the run or retain a labelled verified cut. A successful response under skip_unavailable_shards is insufficient. Verify per-shard coverage, unmatched identities and complete grouped output against a bounded independent result.
