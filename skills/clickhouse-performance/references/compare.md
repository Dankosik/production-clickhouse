# Compare one decision at a time

Fix the expected output, latency and resource budgets, frequency mix and freshness before running. Match data cutoff, skew, physical part state, engine version, topology, threads, concurrency, settings and cache regime. Verify every group, type, multiplicity and any order or error promise. Exclude preparation from timed reads and account for it separately.

Warm both variants equally or define a reproducible cold regime. Alternate order, retain individual observations and report spread and sample size. Pair end-to-end delay with query log duration, marks, logical rows and bytes, CPU, peak memory, spill and network. Check rare heavy tenants and global reads as well as the attractive slice. Check exceptions and partial answers.

Price inserts, target fan-out, compression, active storage, merge bytes and duration, historical materialization and peak temporary space. An artificial forced merge in a lab says little about steady state. For throughput run the actual mixed arrival pattern with competing ingestion and track tail latency, errors, backlog and recovery. A fast single query cannot establish capacity. If budgets hold, stop. A proposed [layout](../../clickhouse-model/references/layout.md) must pay for its rollout.
