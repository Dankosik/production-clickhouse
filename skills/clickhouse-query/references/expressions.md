# What survives an expression?

Pick examples that force different answers. Compare value, type, cardinality and error on the actual server with the real input format. Use toTypeName on intermediate expressions when conversions are implicit.

| Decision | Distinguishing input |
|---|---|
| Parse or reject | For '0', 'bad', '7', toUInt32OrZero counts two zeroes. A nullable parse lets you count one genuine zero and one failure. Preserve raw value, source position and failure reason if repair is owed. Track rejects before aggregates skip NULL. |
| Narrow or round | Probe negative, maximum, first out-of-range and fractional inputs. Check accurateCastOrNull against domain bounds. Do not generalize OrNull behavior across conversions or versions. Test Decimal from text, scale and rounding per line versus per total. |
| Missing or explicit | For raw JSON {}, {"v":null} and {"v":0}, JSONExtractInt can give three zeroes. Check valid JSON first, then JSONHas and JSONType. Typed ingestion may already have collapsed distinctions. Inspect defaults and NULL handling separately for files and INSERT SELECT. |
| Conditional or temporal | Check common branch types, error paths and short-circuit settings. Test zero denominators, end-exclusive local dates and ambiguous hours. Repeated evaluation of a CTE or volatile expression may change cost or value. |

Prefer a built-in or local expression for one calculation. A SQL UDF can name a reusable expression such as `CREATE FUNCTION cents_v1 AS (raw) -> accurateCastOrNull(raw, 'Int64')`. Verify deployment on every executor, output type, null behavior and the first call from each consumer. Preserve old semantics for [replay](../../clickhouse-change/references/evolution.md).

A view can own a relational result. An [insert-triggered view](../../clickhouse-views/references/maintenance.md) runs on blocks. A SQL UDF supplies an expression, with no procedure transaction or durable scheduling contract. If a request involves CALL, row triggers, external effects or a job, identify where that capability actually exists. Put a multi-step business effect with the owner that can commit, deduplicate and recover it. Account for executable UDF availability, timeouts and portability before introducing external computation.
