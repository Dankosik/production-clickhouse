# What must the next page preserve?

A live list may accept additions and removals. A settlement file may owe the same membership, values, order and bytes after a restart. Separate the delivered position, the last SQL sort key and the version of the data.

- One SELECT can stream through a driver. Check actual buffering, resource lifetime, cancellation and how the client recognizes success. HTTP headers can arrive before a later exception. Inspect the complete response in its format. Native clients need successful stream completion. Overflow modes that break early, row caps or skipped shards can still truncate a successful response.
- A client cursor may buffer rows, hold a session or issue another query. Verify that API on the deployed version. A PostgreSQL portal, a page token and a durable checkpoint have different lifetimes. Avoid assuming a reconnect preserves any server state.
- Multiple queries need a [visibility contract](../../clickhouse-ingest/references/transactions.md). For a fixed report freeze an immutable complete prefix per input, dimensions and rule versions, or materialize a sealed output. Retain them through the restart window. Key lists alone lose old values.

With IDs 10,20,30,40, deliver 10,20 and insert 15,25. OFFSET 2 repeats 20. Seeking past 20 gives 25,30. Only the original cut gives 30,40. Under revisions, first bound the delivery journal, check conflicts and [choose winners](versions.md), then filter and page. Use a total key including tenant and a unique tie breaker, stable precision, direction and NULL policy. For ascending non-null keys the next predicate can be `(day, tenant, id) > (last_day, last_tenant, last_id)` with the identical ORDER BY.

Bind progress to the export, scope, cut, ordering and serialization. Lose the reply after a page is stored. Confirm the page identity and content at the destination before advancing or replaying. Check permission on resume. Compare a resumed file with an uninterrupted reconstruction including duplicate keys, missing ranges and final totals. If the original cut expired, declare what can still be reproduced before offering a new export.
