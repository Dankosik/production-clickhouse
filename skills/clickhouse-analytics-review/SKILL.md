---
name: clickhouse-analytics-review
description: Read-only review of a fixed ClickHouse design, SQL, benchmark or rollout. Test a claimed guarantee, find a counterexample or accept a sound proposal.
---

# What could change the verdict?

Fix the artifact revision, consumer promise and [evidence scope](../clickhouse-query/references/decision.md). For an independent assignment use a [fresh context](references/handoff.md). Predict the observable result from requirements before tracing the candidate.

Try a reachable failure at the disputed boundary. Would a different [arrival order](../clickhouse-ingest/SKILL.md), [compaction](../clickhouse-model/SKILL.md), [multiplicity](../clickhouse-query/SKILL.md), [refresh](../clickhouse-views/SKILL.md), [workload](../clickhouse-performance/SKILL.md) or [restart](../clickhouse-change/SKILL.md) overturn the claim? Check whether existing tests would catch it. Drop a suspicion if a verified invariant rules it out.

Start with the claim a reader could infer from a passing check. A missing row and a duplicate of equal value can preserve both the total and the count. Compare the affected identities and contributions when that distinction matters. Would a green check survive a missing source, an older cached generation or a repeated delivery replacing an equal amount? Verify the test still accepts a legitimate empty period or safe retry.

Lead with accept, change or unresolved. Anchor each material issue to a statement or step, reachable input, expected and actual or predicted outcome, and smallest useful remedy. Separate missing evidence from demonstrated defects. Preserve sound decisions. Keep changes outside a review-only assignment.
