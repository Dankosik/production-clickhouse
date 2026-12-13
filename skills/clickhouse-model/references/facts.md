# Choose what may be discarded

| Incoming grain | What has to hold | Read contract |
|---|---|---|
| Immutable event | Stable unique business identity even on replay | MergeTree preserves accepted rows. Resolve repeated deliveries before counting |
| Entity image | Immutable identity, comparable source order and deletion rule | Raw history plus [winner selection](../../clickhouse-query/references/versions.md) preserves as-of answers. ReplacingMergeTree can compact a current-state copy |
| Snapshot | Complete, identified cut with scope and publication status | Choose one complete cut. Missing keys imply deletion only under a full replacement contract |
| Signed change | Stable change ID, amount, unit and exactly one economic effect | Sum accepted deltas. SummingMergeTree still needs explicit sum by key across parts. Zero groups may disappear |
| Aggregate state | Merge law, function signature, parameters and grouping keys agree | AggregatingMergeTree combines matching sorting keys within parts. Use matching Merge functions at the promised grain |

With VersionedCollapsingMergeTree the producer owes a matching cancellation for the old version and key. Check sign balance and signed measures across reordered delivery. Repeated cancellations or an unknown before-image can invalidate the design.

In [versions.sql](versions.sql) the same id in two partitions totals 170 before reconciliation. FINAL gives 70 or 170 depending on cross-partition processing. Adding month to ORDER BY makes both sorting keys distinct even though PRIMARY KEY remains id. Keep every replacement field stable. Choose a version with business authority. Equal conflicting versions can be lost during merges, so detect them upstream or retain raw history. Distinguish an ordinary tombstone from an engine is_deleted parameter. Retain deletion evidence until older deliveries cannot return.

Merges stay within partitions on a shard and may never finish the logical reduction. FINAL applies supported engine rules at read time with extra work. Check filters, partition settings and actual plans. When keys move across shards, reduce globally over all candidates or merge sufficient states before summing. Verify coverage and initiator aggregation. Local winners added together can double count.

Store money with currency and explicit scale, rounding point and intermediate bounds. Test Decimal conversion from text and overflow at expected maxima. Store instants with source precision and a separate business calendar. Pay for Nullable when absence is meaningful. Benchmark compact integer types, LowCardinality for repeated labels and Delta plus compression on locally ordered series against representative noise. Count CPU as well as compressed bytes.
