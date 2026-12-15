---
name: clickhouse-views
description: ClickHouse materialization and scheduled reports. Choose read-time SQL, insert triggers or refreshable views. Repair missing periods and stale rollups.
---

# What will update yesterday's number?

Use the [decision and evidence](../clickhouse-query/references/decision.md). Fix the correct [read-time answer](../clickhouse-query/SKILL.md) at a known cutoff. Trace one new fact and one correction through the stored result. Name the trigger for each. If the read query and a stored rollup agree today, what would keep both correct after a late correction? Make the rebuild obligation visible to whoever changes the rule.

- Could a corrected fact, retry, merge or refresh change the result? [Maintenance choices](references/maintenance.md)
- Does a label or price depend on when it was valid? [Dimension time](references/dimensions.md)
- Is a feed quiet, a scheduled job missing or an old worker publishing late? [Publication and completeness](references/publication.md)

Compare freshness, read savings, insert cost, retained inputs and time to rebuild. Keep a direct query when it meets the budget. For a divergence show the first wrong contribution, how to prevent the next one and how to [repair the existing target](../clickhouse-change/SKILL.md).
