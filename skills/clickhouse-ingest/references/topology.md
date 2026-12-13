# Which reader can see which facts?

Inspect the actual table definitions, routing epochs, replication settings and client endpoint. On self-managed Distributed, distinguish local queue acceptance from foreground delivery to shards. Inspect system.distribution_queue, failure history, internal_replication, fsync policy and partial shard success. A retry can meet a different set of available shards.

With ReplicatedMergeTree verify insert_quorum, timeouts, replica selection and consistency settings together. Check system.replicas and system.replication_queue for lag and unfinished work. A quorum write alone does not describe the next reader's route. Prove coverage separately from freshness. skip_unavailable_shards can silently omit data. Treat missing hosts, incomplete response streams, overflow modes and gaps in source positions as possible partial results.

For ClickHouse Cloud identify the service and engine first. SharedMergeTree uses shared storage and coordinated metadata. Check cross-compute visibility and the cost of stronger sequential reads. Do not prescribe self-managed Keeper paths, Distributed DDL or replication knobs blindly. Verify which nodes, logs and administrative actions the service exposes.

Publish the last verified complete frontier, its age, covered sources and omitted ranges. For a strict report withhold incomplete results or serve a labelled last good cut. Test a lagging replica and a missing shard at the consumer, observing what it displays and what triggers recovery. A one-node run cannot certify this.
