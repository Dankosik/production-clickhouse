# Which data can this server safely serve?

Separate the allowed loss of acknowledged history from time to restore service. Identify the last complete cut across source logs, tables, targets, definitions and publication records. An available replica can repeat a deletion. A successful backup status does not establish a readable recovery point.

## Mixed definitions

List expected nodes, shard routes and table identities. After ON CLUSTER timeout inspect system.distributed_ddl_queue per host, exceptions and remaining work. Compare actual definitions, defaults, engines, dependencies and capabilities on every path. A finished task may carry an error. A retry can meet a partially changed schema. Before repeating, identify which steps already took effect and whether old clients still work.

During a move trace one key on both routes, including delayed writes and retries. Do not assume a move across tables or shards commits as one operation. Check both copies, ownership and the [whole result](../../clickhouse-query/references/distributed.md) before retiring either path. If some hosts lag, keep incomplete readers out of publication.

## Restore rehearsal

- Establish scope. Inventory raw partitions, incremental backup bases, explicit MV targets, external dictionaries, UDFs, configuration, policy versions and retained upstream positions. A view definition alone cannot recreate past target rows. Check refreshable target inclusion and APPEND behavior on this release. For managed services verify provider retention, restore granularity, new service identity and available controls.
- Restore to an authorized isolated destination. Prevent schedulers, consumers, deliveries and TTL from changing recovered evidence during validation. Inspect backup and restore errors and actual coverage. Measure time to a usable result including replay. Leave the prior reader available where possible.
- Compare schema and key-level history on the same cut. Check daily results, tombstones, states and old clients. Establish whether restoring source rows triggers any target work. Choose either restored targets plus the missing suffix or a controlled rebuild. Replaying everything into an existing target can count history twice.
- Test the next write, its retry and a late correction through the intended reader. Check stale owners cannot resume, verify permissions with the intended consumer and switch only after [reconciliation](restart.md). If the log has expired, disclose the gap and the last defensible cut. Never restore past an authorized erasure.
