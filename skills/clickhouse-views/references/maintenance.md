# Follow the trigger

Use a direct query as a reference only after checking it against independently expected facts. A correct read with acceptable cost may be the entire solution.

An incremental materialized view runs on inserted blocks of its triggering source. Re-evaluating the whole source is a different computation. Later merges, mutations, partition drops and right-side changes have no automatic compensating trigger. A target can be incomplete after errors. Check destination column names, types, grouping versus sorting keys, delivery settings and existing rows at creation.

Before using one, split and reorder the same input. Can independently transformed blocks be combined into the required answer? For already unique additive deltas, explicit sums may work. For a version stream, [orders.sql](../../clickhouse-query/references/orders.sql) shows why summing every image fails. FINAL on the source cannot retract a stored contribution. Consider merging argMaxState of a full tuple by immutable entity, then reducing winners to the final day. This keeps per-key cost and needs a conflict rule. A replay-safe stream of signed differences requires the authoritative prior image.

A refreshable view can recompute over changing inputs. Budget for duration plus scheduling delay, queueing and failed runs. Verify replacement behavior on the target version. APPEND needs a snapshot identity and a way to select one complete snapshot. Inspect system.view_refreshes, last successful publication and the actual source frontiers it covered. Atomic replacement alone cannot align independent sources.

## What survived the error?

Trace each branch from the initial query and triggering table to its physical target. If available, use system.query_views_log to locate exceptions, then inspect the persisted facts. Ignoring errors can hide the signal. An error can also arrive after some effects succeeded. In a lab a −30 posting violated a constraint on the target. The source already held 70 while the target still held 100. Blind source replay risks applying −30 again. Under paused writes we corrected the target rule, copied only the proven missing position and checked the next insert. Check downstream triggers before writing directly into a target.

For initial population, check the exact build, source and insert route. On 26.3, POPULATE can miss concurrent arrivals and cannot be combined with TO. Newer local atomic population support does not by itself cover other replicas or distributed writers. Use a [closed boundary](../../clickhouse-change/references/restart.md) where coverage is uncertain.

When a report drifts, compare the target with source-derived contributions at the same frontier by period and entity where preserved. If the target lost identity, replay a bounded slice separately. Stop incorrect publication, preserve inputs, fix future computation and rebuild affected groups including those that became empty. Verify both the next arrival and old periods before switching.
