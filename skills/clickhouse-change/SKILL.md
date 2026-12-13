---
name: clickhouse-change
description: ClickHouse schema and history changes. Evolve event formats, handle partial DDL, TTL or deletion, resume backfills, restore backups and reverse reader cutovers.
---

# Which history will survive the next interruption?

Use the [decision and evidence](../clickhouse-query/references/decision.md). Identify the old and new promises, authoritative inputs, replay horizon, writers, readers and dependencies still in service. Keep the last trusted path available while the replacement is unproven.

- Could a default, patch, mutation, deletion or TTL change past answers? [Stored data](references/storage.md)
- Can writes overlap history, a checkpoint go missing or a reader switch fail? [Restart and cutover](references/restart.md)
- Can an old payload or aggregate change meaning? [Replaying schema and policy versions](references/evolution.md)
- Are nodes on different definitions, or must a backup serve live reads? [Partial rollout and restore](references/restore.md)

For each material transition say what is visible, the observation permitting progress, the stop condition and the recovery action. Rehearse the dangerous interruption on populated disposable data. State the last reversible point and the period that cannot be reconstructed if evidence is gone.
