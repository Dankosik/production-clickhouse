# Match evidence to a cause

Locate the request, fan-out, retries, pool wait, server interval, download and render. Compare stages on matched requests. Subtracting two p95s does not isolate a component. Capture parameters and query_id without sensitive values. Confirm log retention, sampling, flush delay and host coverage. For an authorized diagnostic read use a tight time range and a bound ID.

```sql
SELECT hostName(), type, query_id, initial_query_id, is_initial_query,
       query_duration_ms, read_rows, read_bytes, result_bytes, memory_usage,
       ProfileEvents['SelectedMarks'] AS marks, exception_code
FROM system.query_log
WHERE event_date >= today() - 1 AND initial_query_id = {request:String}
  AND type IN ('QueryFinish','ExceptionBeforeStart','ExceptionWhileProcessing')
ORDER BY event_time_microseconds
```

This log is local. For a distributed request, find the initial call and its remote attempts across the authorized nodes. Initiator read counts can already include child work. Use child records separately for skew and network attribution. Peaks at different times do not add up to simultaneous cluster memory.

- Many marks selected? EXPLAIN indexes=1 shows predicted pruning. Check actual rows, bytes, partitions and columns. For recent versions check use_query_condition_cache and use_skip_indexes_on_data_read when interpreting plans. Record diagnostic overrides separately.
- High CPU or memory for modest reads? Inspect EXPLAIN PIPELINE, group cardinality, state width, join expansion, build-side bytes, sorting, spill and exception logs. Compare a bounded input before and after the suspect stage.
- Low CPU and long elapsed time? Correlate scheduler or pool waits, remote imbalance, object-store reads, transfer, result size and concurrent work. Check which interval actually overlaps the delay.
- Degradation after writes? Group active system.parts by host and partition. Inspect elapsed time and progress in system.merges. Compare creation and completed merges in system.part_log over time, including mutation queues and disk headroom. No current merges proves little about yesterday.

A plan alone cannot establish elapsed time. Name what result would falsify the proposed cause.
