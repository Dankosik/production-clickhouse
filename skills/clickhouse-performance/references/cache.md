# The correction is visible in SQL. Why is the chart old?

Establish what the reader is owed. A ten-minute overview, a writer expecting revision 829 or newer and a file fixed at position 830 can all require different answers. Check who is allowed to share a result and whether the same inputs, policy, zone, tenant and access scope still apply.

Trace one disputed key from the authoritative cut through each copy. Compare like-for-like on one endpoint, user and time horizon. Change one layer at a time under an authorized read budget.

| Layer | What could explain the observation? |
|---|---|
| Dashboard, application, proxy | Inspect the actual request, response generation, cache key, fill source and age. An old in-flight fill can arrive after invalidation. Restarting a TTL cannot renew the source's evidence. |
| ClickHouse query result | A write need not invalidate cached results. Compare the exact SELECT with use_query_cache=0 and inspect query_cache_usage in system.query_log where available. In a one-node test the cached sum stayed 140 after a −30 posting while bypass returned 110. |
| Dictionary, MV or replica | Check reload age and missing-key behavior, [publication cut](../../clickhouse-views/references/publication.md), insert-time values and the actual reader route. A fresh query can still read stale inputs. |
| Query condition, mark or filesystem cache | These change pruning or I/O work. Distinguish a fast scan from reuse of a finished answer. Match cache settings for [cost comparisons](compare.md). |

If the exact result must be current, establish complete visibility before bypassing or selecting an eligible generation. For allowed staleness retain the original validation time and bound it across all layers. Prefer a scoped remedy. Before proposing broad eviction, model concurrent misses, refill traffic and [capacity](capacity.md). Test one hot key and many unrelated keys. Coalescing identical fetches cannot pay for distinct misses.
