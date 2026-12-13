# Can old work finish without starving readers?

Define useful completion for live ingestion, each report class and recovery. Track end-to-end latency by tenant, complete-cut age, rejected or unfinished work, and oldest unresolved position. A global average can hide a single hot partition or a starved small tenant.

With backlog B, live arrival λ and useful capacity μ in like units per second under competing work, catch-up takes roughly B / (μ − λ) when μ exceeds λ and the excess reaches old work. A deadline D requires at least λ + B/D. For 720,000 units, 800/s arriving and 1,000/s available, catch-up takes an hour. A 45-minute window needs at least 1,067/s at whole-unit rates. Verify the tightest partition, burst demand, retry amplification, retention and disk headroom.

Compare delaying replay with a bounded lane, pacing admission, isolating heavy jobs, adding eligible capacity or extending retention. A permanently idle-priority queue can miss the recovery deadline. Name which callers can wait, what can be refused before acceptance and when to step back. Check the actual version's scheduling resources, quotas, per-query limits and whether merges or mutations compete outside them. In Cloud verify compute routing and shared background work before assuming isolation.

Use matched report cuts, arrival schedules and data. Record scheduled versus actual start, client wait, query log duration, overlapping server intervals and final coverage. Compare normal, impaired and recovering service. Sustained throughput needs a representative arrival model and bounded backlog over time. One short batch or a closed loop can hide saturation.

Check the right queue. Compare broker lag and unconfirmed effects, Distributed send backlog, replication tasks, active parts, completed merges and pending mutations. Limit new work at the first exhausted boundary. Resume in steps once deadlines, error rate and age of outstanding work recover. A quiet queue alone cannot establish [completeness](../../clickhouse-views/references/publication.md).
